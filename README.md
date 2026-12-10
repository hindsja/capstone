Codex (GPT-6) assisted with implementation, source checks, tests, the manual
generative-AI example and writing.

The submitting analyst owns the analysis and the decision. Education, not
investment advice.

# NVIDIA downside and the ETF pilot

**Financial action: pilot only in a 5–10% simulated sleeve, with 0% live capital.**
**System decision: revise before relying on it for decisions.** The historical
ETF candidate passes its original mandate. An isolated NVIDIA stress reduces
the sleeve by about 0.13%, within the illustrative 0.25% limit. The portfolio
uses a September 30, 2026 cutoff and the analysis was assembled December 7, 2026.
See the [saved output](outputs/decision-output.md) and [memo](docs/decision-memo.md).

## Launch

Open a terminal in the folder containing this README. Use **Python 3.10+**.

```text
python app.py
```

Open **http://127.0.0.1:8768**. The dashboard loads a reviewed AI example and
the base case automatically. Change the active scenario driver or sleeve
loss limit and select **Recalculate**. Open **AI evidence review** to inspect
or replace the finding. **Download scenario JSON** saves the current inputs,
evidence and output. **Reset** restores the starting case. Ctrl+C stops the app.

If `python` is unavailable on Windows, try `py -3 app.py`. In the original
course workspace, this also works from `capstone/`.

```powershell
..\stemkits\runtime\python\cpython-3.12.13-windows-x86_64-none\python.exe app.py
```

If port 8768 is busy, start with `python app.py --port 8769` and open the
printed address. The frozen example, recalculation and manual review run
offline with the Python standard library.

## Run a new AI evidence review

1. For Purdue API access, copy `.env.example` to `.env` locally and supply the
   key and exact model ID from GenAI Studio. Restart the app, open the review
   panel and click **Ask Purdue GenAI Studio**. [Purdue RCAC API guide](https://docs.rcac.purdue.edu/services/genai/api/)
2. For the manual route, copy the panel’s exact prompt, run it manually, and
   paste its raw JSON and the model name into the panel. The example includes
   the [exact prompt](outputs/manual-ai-prompt.txt) and [saved response](data/saved_ai_review.json).
3. Select **Check source and driver**. Check the linked filing for context and
   record why you accept or qualify the finding. Select **Apply reviewed
   finding**. This chooses the DCF driver that feeds the sleeve stress.

## Reproduce

```text
python -m unittest discover -s tests -v
python app.py --export
python app.py --prompt
```

`--export` regenerates the base output in `outputs/`. For the independently
locked run, use the [validation workflow](docs/validation-and-ai-use.md#locked-changed-input-record).

| Location | Role |
| --- | --- |
| `app.py`, `static/index.html` | Loopback web app, controls and JSON output |
| `engine.py`, `data/portfolio-config.json` | Reused Project 2 mandate, macro timing, candidate weights and estimates |
| `project1_model.py`, `lab11_nvda.py` | Reused Project 1 operating model, cash flows and valuation |
| `ai_review.py` | `call_purdue()` sends the fixed public-source prompt, `validate_proposal()` checks the response, and `validate_review()` records the review |
| `integration.py` | Applies the reviewed driver, computes portfolio stress and returns the two decisions |
| `data/`, `docs/`, `outputs/` | Frozen inputs, provenance, written records and executed evidence |

The stress uses the percentage change between two DCF cases. It holds all
other securities fixed and applies only to direct NVIDIA holdings. The
fund reports have different holdings dates and were reviewed retrospectively.
The original expected-return and volatility estimates belong to the unstressed
ETF optimization. Source details and failure tests are in the
[validation record](docs/validation-and-ai-use.md).
