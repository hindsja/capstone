# Validation and AI use

## Evidence, units and timing

| Input | Value, timing and evidence |
| --- | --- |
| ETF inputs | USD month-end adjusted-close snapshots for 2021-09 through 2026-09. The 36 monthly returns feed an annualized arithmetic mean and sample covariance. The vintage unemployment rule uses only releases available by the portfolio cutoff. Adjusted prices were collected retrospectively. [Provenance](../data/provenance.json) · [ALFRED UNRATE](https://alfred.stlouisfed.org/series?seid=UNRATE) |
| Corporate base | NVIDIA FY2026 ending January 25, 2026, with five annual FY2027–FY2031 forecast periods. Financial statements use USD millions and shares in millions. The bridge uses a fixed 24,514 million-share proxy and values each case in USD per diluted share. [NVIDIA 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) · [Inherited model notes](../data/project1-model-notes.md) |
| Direct fund exposure | VOO 8.4% as of 2026-09-30. FNDX $173,057,741 divided by $27,593,595,957 of net assets, or about 0.6272%, as of 2026-08-31. BIL and EWY use zero direct equity exposure to NVIDIA based on their respective mandates. QQQM has no frozen weight. The fund disclosures are retrospective inputs for the December review. [Vanguard](https://workplace.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F0968.pdf) · [Schwab filed holdings and net assets](https://www.sec.gov/Archives/edgar/data/1454889/000119312526443514/d190276dncsrs.htm) · [Fund evidence](../data/nvda_exposure.json) |
| New capstone assumptions | The starting loss limit is **0.25% of the simulated ETF sleeve** for one issuer shock. The margin and Data Center growth sensitivities are illustrative adjustments of 2.5 and 5 percentage points, respectively. These are scenario and budget assumptions, not historically fitted parameters. [Configuration](../config.json) |

The underlying course work was retained. Project 1 supplies the linked
financial statements, cash-flow reconciliation, enterprise-to-equity bridge
and valuation code. Project 2 supplies the frozen ETF and unemployment data,
mandate and allocation engine. This also carries forward the repaired Project 2
rules that check fund weights in ticker order and reject infeasible allocations.
The capstone adds the source-checked scenario driver, fund exposure bridge,
separate downside limit, user interface and scenario export. [Portfolio source](https://github.com/hindsja/project2) · [Valuation engine](../project1_model.py) · [Integration](../integration.py)

## Calculation and checks

1. The retained ETF mandate selects the least-volatile feasible candidate on a
   5-percentage-point grid. The capstone then checks that proposal against the
   new risk budget.
2. The validated AI finding chooses a valuation driver. Deterministic Python
   applies the configured change and calculates
   `stress value per share / base value per share - 1`.
3. For each held fund, multiply its sleeve weight by its direct NVIDIA weight.
   Sum the exposures, then multiply by the issuer shock. The independent base
   reconciliation uses `0.35 × 0.084 + 0.05 × 173057741 / 27593595957`,
   producing **2.9714%** exposure. Multiplying by the **−4.2724%** shock yields
   a **−0.1269%** sleeve impact.

| Check | Observed evidence |
| --- | --- |
| Reuse reconciliation | ETF weights are 35% VOO / 5% FNDX / 60% BIL, with 6.5696% estimated net return, 4.8995% annualized volatility and 25% turnover. NVIDIA base valuation matches the reused engine. |
| Contradiction across components | In an automated severe margin stress, the unchanged ETF mandate still returned **PILOT**. The new stress exceeded the sleeve loss budget and the integrated action became **DEFER**. The integration does not silently replace the candidate with another mix. |
| Failure of a required interface input | Removing FNDX from the exposure data preserved the Project 2 candidate but made the combined exposure and impact unavailable. The app returned **DEFER**. The tests also exercise a holding observation after the portfolio cutoff. |
| AI result guard | Altered quote, wrong driver for the cited passage, and evidence published after the cutoff were rejected. Clearing the reviewed evidence changed the app to **DEFER** and suppressed the linked stress. |
| Cold run | From a clean directory, the Python CLI served the dashboard and API and generated the Markdown output with site-packages disabled. The automated suite passed 11 tests, including local HTTP and full manual-review round trip. Chrome confirmed the base view, recalculation and the return to base. The browser check caught an omitted optional review field on recalculation. Sending explicit JSON null fixed it. [Verification log](../outputs/verification.txt) |

The portfolio checks use adjusted monthly returns and an experimental
unemployment rule. The scenario test has no period-matched market return,
probability or covariance feedback. It applies only to direct NVIDIA common
equity exposure. An August fund weight and a September fund weight do not
establish synchronized exposure. Holdings reporting lag, indirect fund
derivatives, customer and peer spillovers, market shocks, future valuation
updates and live execution costs are material limitations. [Executed output](../outputs/decision-output.md) · [Test code](../tests/test_capstone.py)

## Generative AI use and effective challenge

**Material use on December 7, 2026.** Codex (GPT-6) assisted with design, coding,
source checks, validation and writing. The saved manual Codex demonstration
compares public descriptions of inventory provisions and export restrictions.
It identifies the more direct valuation channel and explains the distinction
between the historical provision and a prospective stress. The app uses its
driver only after checking the evidence and recording review. The prompt,
pasted JSON and development-review note are preserved. No Purdue API token
or model was available in the build environment. The example ran by the
manual route and the API implementation was checked for the no-credential
path. [Exact prompt](../outputs/manual-ai-prompt.txt) · [Raw output and review](../data/saved_ai_review.json) · [Purdue API guide](https://docs.rcac.purdue.edu/services/genai/api/)

**Challenge and disposition.** The proposal characterized gross margin as
the more direct modeling channel. The development review checked Item 7
and accepted the cost-of-sales link, but limited the inference to mechanism
and scenario selection. The reported 2.6-point FY2026 effect is a net historical
amount, including sales of inventory previously written down. Carrying it as
a new repeating charge would overstate what the filing establishes and could
count the same issue twice. The 2.5-point capstone sensitivity is a separate
assumption, and no additional inventory provision is deducted. Separately,
an intentionally modified response that attached the inventory excerpt to
the revenue-growth driver was rejected in the guard test. [NVIDIA 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) · [Source and driver validation](../ai_review.py)

**Control.** The API or manual output can nominate one driver and cite one
frozen passage. Python requires exact fields, checks the quote, checks
publication timing and enforces the allowed driver for the source. The analyst
checks the financial meaning and enters a review note before applying it.
Financial amounts, percentages, thresholds and decisions are generated by
the deterministic code. The stored example records a development check by
Codex. A submitting analyst’s independent review should be documented when
performed.

## Locked Changed-Input Record

**Student-authored evidence pending.** The automated checks above are separate
evidence. This section is reserved for the independently authored prediction,
pre-run GitHub commit and observed result.

With AI closed, choose an unrun changed input. In this section record the
timestamp, input name, exact old and new values with units, expected direction
of the corporate result and sleeve result, expected decision effect and
financial rationale. Save the changed settings as `changed-config.json`
and commit and push your prediction and settings **before** running the
changed case. Preserve the immutable commit URL. Leave the saved AI finding
fixed so the two runs make no new generative calls.

```text
python app.py --snapshot locked-before
python app.py --config changed-config.json --snapshot locked-after
```

Append links to both executed outputs, the actual magnitudes and decision,
and an explanation of any disagreement. Preserve the original prediction and
pre-run commit. The stored JSON contains the effective input configuration.
