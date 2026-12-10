"""Apply NVIDIA's modeled valuation shock to each ETF sleeve's direct exposure."""
from datetime import date
from math import isfinite

import ai_review
import engine
import project1_model

ROOT = engine.ROOT
BASE_CONFIG = ROOT / "config.json"
EXPOSURE_FILE = ROOT / "data/nvda_exposure.json"
REVIEW_FILE = ROOT / "data/saved_ai_review.json"


def bounded_number(value, name, high):
    if type(value) not in (int, float) or not 0 <= value <= high or not isfinite(value):
        raise ValueError(f"{name} must be finite and between 0 and {high}.")
    return value


def validate_settings(config):
    fields = {"growth_cut_pp", "margin_cut_pp", "loss_limit_pct",
              "exposure_overrides_pct", "use_saved_review"}
    if not isinstance(config, dict) or set(config) != fields:
        raise ValueError("Capstone settings must match config.json.")
    bounded_number(config["growth_cut_pp"], "Growth cut in percentage points", 20)
    bounded_number(config["margin_cut_pp"], "Gross margin cut in percentage points", 20)
    bounded_number(config["loss_limit_pct"], "Sleeve loss limit in percent", 100)
    overrides = config["exposure_overrides_pct"]
    if not isinstance(overrides, dict) or not set(overrides) <= set(engine.TICKERS):
        raise ValueError("Exposure overrides must use the dashboard fund tickers.")
    for ticker, value in overrides.items():
        bounded_number(value, f"{ticker} modeled NVIDIA weight in percent", 100)
    if type(config["use_saved_review"]) is not bool:
        raise ValueError("Use saved review must be true or false.")


def valuation_case(driver, config):
    base = project1_model.run()
    inputs = project1_model.default_inputs()
    settings = {
        "gross_margin": "margin_cut_pp",
        "data_center_growth": "growth_cut_pp",
    }
    cut_pp = config[settings[driver]]
    if driver == "gross_margin":
        inputs[driver] -= cut_pp / 100
    else:
        inputs[driver] = {year: rate - cut_pp / 100 for year, rate in inputs[driver].items()}
    stressed = project1_model.run(inputs)
    base_value = base["valuation"]["value_per_share"]
    stress_value = stressed["valuation"]["value_per_share"]
    if not 0 <= stress_value <= base_value or base_value <= 0:
        raise ValueError("The USD/share stress is outside the supported equity-value range.")
    return {
        "issuer": "NVDA", "currency": "USD", "unit": "per diluted share",
        "financial_base": inputs["information_period"],
        "driver": driver, "cut_pp": cut_pp,
        "base_driver": base["inputs"][driver], "stressed_driver": inputs[driver],
        "base_usd_per_share": base_value, "stress_usd_per_share": stress_value,
        "issuer_return": stress_value / base_value - 1,
    }


def portfolio_stress(weights, research, overrides, portfolio_cutoff, issuer_return):
    """Sum direct exposure for positive portfolio weights, refusing missing values."""
    rows, unavailable = [], []
    cutoff = date.fromisoformat(portfolio_cutoff)
    for ticker, sleeve_weight in weights.items():
        if sleeve_weight <= engine.EPS:
            continue
        row = research["funds"].get(ticker)
        if ticker in overrides:
            row = {"fraction": overrides[ticker] / 100, "holdings_date": None,
                   "basis": "User modeling assumption", "source": None}
        if row is None:
            unavailable.append(ticker)
            continue
        if row["holdings_date"] and date.fromisoformat(row["holdings_date"]) > cutoff:
            unavailable.append(ticker)
            continue
        if "fraction" in row:
            fraction = bounded_number(row["fraction"], f"{ticker} exposure fraction", 1)
        else:
            assets = row["fund_net_assets_usd"]
            if type(assets) not in (int, float) or not isfinite(assets) or assets <= 0:
                raise ValueError(f"{ticker} fund net assets must be positive USD.")
            fraction = bounded_number(row["position_usd"], f"{ticker} holding value USD", assets) / assets
        rows.append({
            "ticker": ticker, "sleeve_weight": sleeve_weight, "fund_nvda_fraction": fraction,
            "sleeve_nvda_fraction": sleeve_weight * fraction,
            "holdings_date": row["holdings_date"], "basis": row["basis"], "source": row["source"],
        })
    total = None if unavailable else sum(row["sleeve_nvda_fraction"] for row in rows)
    return {"exposure": total, "effect": None if total is None else total * issuer_return,
            "rows": rows, "missing": unavailable}


def analyze(config=None, portfolio_config=None, review=None):
    if config is None:
        config = ai_review.read_json(BASE_CONFIG)
    validate_settings(config)
    portfolio = engine.analyze(engine.load_config() if portfolio_config is None else portfolio_config)
    research = ai_review.read_json(EXPOSURE_FILE)
    cutoff = portfolio["config"]["decision_date"]
    if date.fromisoformat(research["evaluation_date"]) < date.fromisoformat(cutoff):
        raise ValueError("The analysis date cannot precede the portfolio cutoff.")

    if review is None and config["use_saved_review"] and REVIEW_FILE.is_file():
        review = ai_review.read_json(REVIEW_FILE)
    if review is not None:
        review = ai_review.validate_review(review, cutoff)
    case = None if review is None else valuation_case(review["proposal"]["driver"], config)
    selected = portfolio["portfolios"][2]
    stress = benchmark_stress = None
    if case is not None:
        def stress_for(portfolio_case):
            return portfolio_stress(portfolio_case["weights"], research,
                                    config["exposure_overrides_pct"], cutoff, case["issuer_return"])

        benchmark_stress = stress_for(portfolio["portfolios"][1])
        if selected is not None:
            stress = stress_for(selected)
    limit = config["loss_limit_pct"] / 100
    if selected is None:
        action, reason = "REJECT", "Project 2 produced no allocation that meets the portfolio mandate."
    elif case is None:
        action, reason = "DEFER", "Apply a source-checked AI risk finding and record an analyst review."
    elif stress["missing"]:
        action = "DEFER"
        reason = "Direct NVIDIA exposure is unavailable at the cutoff for " + ", ".join(stress["missing"]) + "."
    elif -stress["effect"] > limit + engine.EPS:
        action, reason = "DEFER", "The ETF proposal passes the original mandate but exceeds the NVIDIA downside budget."
    else:
        action, reason = "PILOT", "The allocation passes both screens. Proceed only in a 5–10% simulated sleeve."
    system_reason = ("Restrict to educational shadow use. Before relying on the system, align holdings disclosure "
                     "dates, refresh valuation evidence, test joint market shocks, and audit prospective results.")
    reversal = ("Pause if a required source is missing, no candidate meets the original mandate, or modeled "
                "NVIDIA loss exceeds the limit. Reconsider after correcting the failing input and rerunning both screens.")
    return {
        "config": config, "evaluation_date": research["evaluation_date"], "portfolio": portfolio,
        "case": case, "stress": stress, "benchmark_stress": benchmark_stress, "loss_limit": limit,
        "review": review, "action": action, "action_reason": reason, "system_decision": "REVISE",
        "system_reason": system_reason, "reversal": reversal, "live_allocation": 0,
    }
