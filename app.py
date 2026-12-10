"""Run the capstone on loopback or save an auditable result."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import ai_review
import engine
import integration

ROOT = engine.ROOT


def handler_for(default_settings, portfolio_settings):
    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, content_type="application/json; charset=utf-8"):
            if not isinstance(body, bytes):
                body = json.dumps(body, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlsplit(self.path).path
            try:
                if path == "/api/health":
                    self.send(200, {"status": "ok"})
                elif path == "/api/results":
                    self.send(200, integration.analyze(default_settings, portfolio_settings))
                elif path == "/api/prompt":
                    self.send(200, {"prompt": ai_review.make_prompt(), "sources": ai_review.evidence(),
                                    "api_configured": all(ai_review.settings())})
                elif path in ("/", "/index.html"):
                    self.send(200, (ROOT / "static/index.html").read_bytes(), "text/html; charset=utf-8")
                elif path == "/favicon.ico":
                    self.send(204, b"", "image/x-icon")
                else:
                    self.send(404, {"error": "Not found."})
            except (OSError, ValueError, TypeError, KeyError):
                self.send(503, {"error": "Check the frozen input files and configuration, then restart the app."})

        def do_POST(self):
            path = urlsplit(self.path).path
            if path not in {"/api/analyze", "/api/ai/validate", "/api/ai/purdue"}:
                self.send(404, {"error": "Not found."})
                return
            try:
                if self.headers.get_content_type() != "application/json":
                    raise ValueError("Use a JSON request.")
                if self.headers.get("Origin") not in (None, f"http://{self.headers.get('Host')}"):
                    raise ValueError("Open the local app before sending requests.")
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 20000:
                    raise ValueError("Requests must be between 1 and 20,000 bytes.")
                payload = json.loads(self.rfile.read(size))
                if not isinstance(payload, dict):
                    raise ValueError("Send a JSON object.")
                if path == "/api/analyze":
                    if set(payload) != {"config", "review", "portfolio"}:
                        raise ValueError("Send capstone settings, portfolio settings and an optional review.")
                    data = integration.analyze(payload["config"], payload["portfolio"], payload["review"])
                elif path == "/api/ai/validate":
                    data = ai_review.validate_proposal(payload.get("raw_output"), portfolio_settings["decision_date"])
                else:
                    data = ai_review.call_purdue()
                self.send(200, data)
            except (ValueError, TypeError, KeyError) as error:
                self.send(400, {"error": str(error)})
            except RuntimeError as error:
                self.send(502, {"error": str(error)})
            except OSError:
                self.send(503, {"error": "Restore the frozen data files and try again."})

        def log_message(self, format, *args):
            pass

    return Handler


def visible_output(report):
    def pct(value):
        return "Unavailable" if value is None else f"{value:.4%}"

    portfolio = report["portfolio"]
    selected = portfolio["portfolios"][2]
    case, stress, baseline = report["case"], report["stress"], report["benchmark_stress"]
    lines = [
        "# NVIDIA downside and the ETF pilot", "",
        f"Analysis date **{report['evaluation_date']}**. Portfolio cutoff **{portfolio['config']['decision_date']}**.", "",
        f"- Financial action **{report['action']}**. {report['action_reason']}",
        f"- System decision **{report['system_decision']}**. {report['system_reason']}",
        "- Live allocation **0%**.",
        f"- Reversal conditions. {report['reversal']}", "",
        "## Project 2 result", "", f"Original mandate verdict **{portfolio['decision']}**.",
    ]
    if selected:
        weights = " / ".join(f"{pct(weight)} {t}" for t, weight in selected["weights"].items() if weight)
        lines += [f"- Sleeve weights {weights}.", f"- Estimated net annual return {pct(selected['net_return'])}.",
                  f"- Annualized volatility {pct(selected['volatility'])}.",
                  f"- One-way turnover {pct(selected['turnover'])}."]
    lines += ["", "## NVIDIA stress", "", f"Sleeve loss limit **{pct(report['loss_limit'])}**."]
    if case:
        driver = ai_review.DRIVERS[case["driver"]]
        lines += [
            f"- Driver **{driver}** reduced by {case['cut_pp']:g} percentage points.",
            f"- Modeled base **${case['base_usd_per_share']:.2f}** and stress **${case['stress_usd_per_share']:.2f}** per diluted share.",
            f"- NVIDIA scenario change {pct(case['issuer_return'])}.",
            f"- Candidate direct NVIDIA exposure {pct(stress['exposure'] if stress else None)}.",
            f"- Candidate sleeve impact {pct(stress['effect'] if stress else None)}.",
            f"- 60/40 reference sleeve impact {pct(baseline['effect'])}.",
            f"- Evidence route **{report['review']['route']}**. {report['review']['proposal']['source_id']}.",
        ]
        if stress and stress["missing"]:
            lines += [f"- Missing exposure evidence for {', '.join(stress['missing'])}."]
    else:
        lines += ["A reviewed AI risk finding is required to run the integrated stress."]
    lines += ["", "The model applies an isolated NVIDIA shock to direct holdings. Fund disclosures have "
              "different observation dates. Results omit spillovers, indirect ETF derivatives and price feedback.", ""]
    return "\n".join(lines)


def save_output(report, label=None):
    folder = ROOT / "outputs"
    if label:
        folder = folder / "snapshots" / label
        folder.mkdir(parents=True, exist_ok=False)
    else:
        folder.mkdir(exist_ok=True)
    report["recorded_at_utc"] = datetime.now(timezone.utc).isoformat()
    files = [*engine.fingerprint(), "config.json", "data/nvda_exposure.json",
             "data/filing_excerpts.json", "integration.py", "project1_model.py", "lab11_nvda.py",
             "ai_review.py", "app.py", "static/index.html"]
    if integration.REVIEW_FILE.is_file():
        files.append("data/saved_ai_review.json")
    report["repository_input_sha256"] = {
        item: hashlib.sha256((ROOT / item).read_bytes()).hexdigest() for item in files
    }
    (folder / "results.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    (folder / "decision-output.md").write_text(visible_output(report), encoding="utf-8")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Run the NVIDIA downside and ETF pilot dashboard.")
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument("--config", type=Path, default=integration.BASE_CONFIG)
    parser.add_argument("--portfolio-config", type=Path, default=engine.PORTFOLIO_CONFIG)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--export", action="store_true", help="Regenerate the visible base output.")
    command.add_argument("--snapshot", help="Save a new run under an unused label.")
    command.add_argument("--prompt", action="store_true", help="Print the exact manual AI prompt.")
    args = parser.parse_args()
    if args.prompt:
        print(ai_review.make_prompt())
        return
    if args.snapshot and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", args.snapshot):
        parser.error("Snapshot labels allow 1–64 letters, digits, underscores or hyphens.")
    try:
        settings = ai_review.read_json(args.config)
        integration.validate_settings(settings)
        portfolio_settings = engine.load_config(args.portfolio_config)
        if args.export or args.snapshot:
            report = integration.analyze(settings, portfolio_settings)
            output = save_output(report, args.snapshot)
            print(f"Saved {output / 'decision-output.md'}")
            return
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(settings, portfolio_settings)) as server:
            print(f"Open http://127.0.0.1:{server.server_port}  |  Ctrl+C stops the server.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    except FileExistsError:
        parser.error("That snapshot already exists. Choose a new label to preserve prior evidence.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
