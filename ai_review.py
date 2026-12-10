"""Purdue GenAI Studio and a source-checked, human-reviewed manual route."""
import json
import os
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent
ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"
DRIVERS = {
    "gross_margin": "Gross margin",
    "data_center_growth": "Data Center revenue growth",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def evidence():
    return read_json(ROOT / "data/filing_excerpts.json")


def make_prompt():
    extracts = [
        {key: item[key] for key in ("id", "locator", "excerpt", "context")}
        for item in evidence()
    ]
    return (
        "You are preparing a historical NVIDIA downside review for an educational ETF committee. "
        "Compare the supplied filing excerpts. Identify the better-supported downside mechanism "
        "to model, and explain how it could affect one tracked DCF driver. Separate observed "
        "history from a hypothetical stress. Do not supply or recommend any numeric shock, "
        "valuation, probability, allocation or investment action. Use one exact quoted substring "
        "from the excerpt, not its context summary. Return one JSON object, no markdown, with "
        "exactly these string fields: driver (gross_margin or data_center_growth), source_id, "
        "quote, rationale. Keep rationale to two plain sentences.\n\n"
        + json.dumps(extracts, ensure_ascii=False, indent=2)
    )


def validate_proposal(raw_output, cutoff):
    """Reject unknown evidence, changed quotations and mismatched driver claims."""
    if not isinstance(raw_output, str) or len(raw_output) > 6000:
        raise ValueError("AI output must be JSON text of at most 6,000 characters.")
    try:
        proposal = json.loads(raw_output)
    except json.JSONDecodeError as error:
        raise ValueError("Paste a single JSON object with no Markdown fences.") from error
    fields = {"driver", "source_id", "quote", "rationale"}
    if not isinstance(proposal, dict) or set(proposal) != fields:
        raise ValueError("AI output must contain driver, source_id, quote and rationale only.")
    if any(not isinstance(value, str) or not value.strip() for value in proposal.values()):
        raise ValueError("All four AI fields must be nonempty text.")
    item = next((item for item in evidence() if item["id"] == proposal["source_id"]), None)
    if item is None or date.fromisoformat(item["available_on"]) > date.fromisoformat(cutoff):
        raise ValueError("AI cited an unknown source or a filing unavailable by the portfolio cutoff.")
    if proposal["driver"] != item["supported_driver"]:
        raise ValueError("The cited passage does not support the proposed model driver.")
    if len(proposal["quote"]) < 20 or proposal["quote"] not in item["excerpt"]:
        raise ValueError("The AI quotation does not match the frozen excerpt.")
    if len(proposal["rationale"]) > 550:
        raise ValueError("The AI rationale must be at most 550 characters.")
    return dict(proposal, source=item["source"], locator=item["locator"],
                context=item["context"], available_on=item["available_on"])


def validate_review(review, cutoff):
    fields = {"route", "model", "raw_output", "review_note"}
    if not isinstance(review, dict) or set(review) != fields:
        raise ValueError("A review needs its route, model, raw output and reviewer note.")
    if review["route"] not in ("purdue_api", "manual"):
        raise ValueError("Unknown AI access route.")
    model, note = review["model"], review["review_note"]
    if not isinstance(model, str) or not 1 <= len(model.strip()) <= 120:
        raise ValueError("Name the AI model used.")
    if not isinstance(note, str) or not 12 <= len(note.strip()) <= 1000:
        raise ValueError("Write how you checked or qualified the AI output, in 12–1,000 characters.")
    return dict(review, proposal=validate_proposal(review["raw_output"], cutoff))


def settings():
    keys = ("PURDUE_GENAI_API_KEY", "PURDUE_GENAI_MODEL")
    values = {}
    dotenv = ROOT / ".env"
    if dotenv.is_file():
        for line in dotenv.read_text(encoding="utf-8-sig").splitlines():
            key, separator, value = line.partition("=")
            if separator and key.strip() in keys:
                values[key.strip()] = value.strip().strip("\"'")
    return tuple(os.getenv(key) or values.get(key, "") for key in keys)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def call_purdue():
    """Send only the fixed public-source prompt to the official Purdue endpoint."""
    key, model = settings()
    if not key or not model:
        raise ValueError("Configure PURDUE_GENAI_API_KEY and PURDUE_GENAI_MODEL or use the manual route.")
    payload = {"model": model, "messages": [{"role": "user", "content": make_prompt()}],
               "stream": False}
    request = Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            data = json.loads(response.read(100_000))
        raw = data["choices"][0]["message"]["content"]
        if not isinstance(raw, str):
            raise TypeError("Expected text response")
        return {"route": "purdue_api", "model": data.get("model") or model, "raw_output": raw}
    except HTTPError as error:
        raise RuntimeError(f"Purdue returned HTTP {error.code}. Review the setup or use the manual route.") from error
    except (URLError, TimeoutError, ValueError, TypeError, KeyError, IndexError) as error:
        raise RuntimeError("Purdue did not return usable text. Use the manual route if the problem persists.") from error
