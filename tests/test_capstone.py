import json
import threading
import unittest
from copy import deepcopy
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import ai_review
import app
import engine
import integration
import project1_model


class IntegratedDecisionTests(unittest.TestCase):
    def setUp(self):
        self.config = ai_review.read_json(integration.BASE_CONFIG)
        self.review = ai_review.read_json(integration.REVIEW_FILE)
        self.research = ai_review.read_json(integration.EXPOSURE_FILE)

    def test_inherited_financial_base_and_independent_overlay(self):
        report = integration.analyze()
        candidate = report["portfolio"]["portfolios"][2]
        self.assertEqual(candidate["weights"], dict(zip(engine.TICKERS, (0, 0, .35, .05, .60))))
        self.assertAlmostEqual(candidate["net_return"], .065696, places=6)
        self.assertAlmostEqual(candidate["volatility"], .048995, places=6)
        self.assertAlmostEqual(report["case"]["base_usd_per_share"],
                               project1_model.run()["valuation"]["value_per_share"])
        expected_weight = .35 * .084 + .05 * 173_057_741 / 27_593_595_957
        self.assertAlmostEqual(report["stress"]["exposure"], expected_weight)
        self.assertAlmostEqual(report["stress"]["effect"], expected_weight * report["case"]["issuer_return"])
        self.assertEqual((report["action"], report["system_decision"], report["live_allocation"]),
                         ("PILOT", "REVISE", 0))

    def test_cross_component_contradiction_blocks_original_pass(self):
        report = integration.analyze(dict(self.config, margin_cut_pp=20))
        self.assertEqual(report["portfolio"]["decision"], "PILOT")
        self.assertGreater(-report["stress"]["effect"], report["loss_limit"])
        self.assertEqual(report["action"], "DEFER")

    def test_missing_held_fund_exposure_is_unavailable_not_zero(self):
        modified = deepcopy(self.research)
        del modified["funds"]["FNDX"]
        original_read = ai_review.read_json
        with patch.object(ai_review, "read_json",
                          side_effect=lambda path: modified if path == integration.EXPOSURE_FILE else original_read(path)):
            report = integration.analyze()
        self.assertEqual(report["stress"]["missing"], ["FNDX"])
        self.assertIsNone(report["stress"]["effect"])
        self.assertEqual(report["action"], "DEFER")

    def test_future_observation_is_unavailable_and_override_is_labeled(self):
        modified = deepcopy(self.research)
        modified["funds"]["VOO"]["holdings_date"] = "2026-10-01"
        unavailable = integration.portfolio_stress({"VOO": 1}, modified, {}, "2026-09-30", -.10)
        self.assertEqual(unavailable["missing"], ["VOO"])
        assumed = integration.portfolio_stress({"VOO": 1}, modified, {"VOO": 10}, "2026-09-30", -.10)
        self.assertAlmostEqual(assumed["effect"], -.01)
        self.assertEqual(assumed["rows"][0]["basis"], "User modeling assumption")

    def test_review_is_required_before_risk_can_pass_through(self):
        report = integration.analyze(dict(self.config, use_saved_review=False))
        self.assertEqual(report["portfolio"]["decision"], "PILOT")
        self.assertIsNone(report["case"])
        self.assertEqual(report["action"], "DEFER")

    def test_valid_review_selects_a_different_financial_driver(self):
        example = {"driver": "data_center_growth", "source_id": "NVDA-Q2FY27-EXPORTS",
                   "quote": "we have been unable to sell all the products for which we have licenses",
                   "rationale": "Restricted market access can reduce sales into the affected end markets."}
        report = integration.analyze(self.config, review=dict(self.review, raw_output=json.dumps(example)))
        self.assertEqual(report["case"]["driver"], "data_center_growth")
        self.assertEqual(report["case"]["cut_pp"], self.config["growth_cut_pp"])
        self.assertLess(report["case"]["stress_usd_per_share"], report["case"]["base_usd_per_share"])

    def test_proposal_guard_rejects_wrong_quote_driver_and_future_source(self):
        proposal = json.loads(self.review["raw_output"])
        cases = [
            (dict(proposal, quote="A synthetic sentence not present in the filing."), "2026-09-30", "quotation"),
            (dict(proposal, driver="data_center_growth"), "2026-09-30", "model driver"),
            (proposal, "2026-01-31", "unavailable"),
        ]
        for value, cutoff, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                ai_review.validate_proposal(json.dumps(value), cutoff)

    def test_infeasible_portfolio_takes_precedence(self):
        portfolio = dict(engine.load_config(), max_weight=.10)
        report = integration.analyze(self.config, portfolio)
        self.assertEqual(report["action"], "REJECT")
        self.assertIsNone(report["stress"])

    def test_no_key_returns_setup_message(self):
        with patch.object(ai_review, "settings", return_value=("", "")), self.assertRaisesRegex(ValueError, "manual"):
            ai_review.call_purdue()


class LocalAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = ai_review.read_json(integration.BASE_CONFIG)
        cls.portfolio_config = engine.load_config()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.handler_for(config, cls.portfolio_config))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def get_json(self, endpoint):
        with urlopen(self.url + endpoint, timeout=10) as response:
            return json.load(response)

    def post(self, endpoint, data):
        request = Request(self.url + endpoint, data=json.dumps(data).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=10) as response:
            return json.load(response)

    def test_readme_entrypoints_and_recalculation(self):
        with urlopen(self.url, timeout=10) as response:
            self.assertIn(b"NVIDIA downside and the ETF pilot", response.read())
        base = self.get_json("/api/results")
        self.assertEqual(base["action"], "PILOT")
        config = dict(base["config"], use_saved_review=False)
        cleared = self.post("/api/analyze", {"config": config, "portfolio": self.portfolio_config, "review": None})
        self.assertEqual(cleared["action"], "DEFER")
        review = ai_review.read_json(integration.REVIEW_FILE)
        proposal = self.post("/api/ai/validate", {"raw_output": review["raw_output"]})
        self.assertEqual(proposal["driver"], "gross_margin")
        applied = self.post("/api/analyze", {"config": config, "portfolio": self.portfolio_config, "review": review})
        self.assertEqual(applied["action"], "PILOT")
        self.assertEqual(self.get_json("/api/prompt")["prompt"], ai_review.make_prompt())

    def test_invalid_response_produces_client_error(self):
        with self.assertRaises(HTTPError) as exception:
            self.post("/api/ai/validate", {"raw_output": "{}"})
        self.assertEqual(exception.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
