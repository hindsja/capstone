Codex (GPT-6) assisted with synthesis of the executed results, source checks
and drafting.

The submitting analyst owns the analysis and the decision. Education, not
investment advice.

# Committee decision | NVIDIA downside and the ETF pilot

**Action. Proceed with a 5–10% simulated sleeve and allocate 0% of live
capital.** The Project 2 mandate screen selects **35% VOO, 5% FNDX and
60% BIL** within the simulated sleeve. Its estimated net annual return is
**6.57%**, annualized volatility is **4.90%**, and one-way turnover is
**25.00%**. The additional NVIDIA stress estimates a **0.127% sleeve loss**,
below the illustrative **0.25%** loss budget. The research portfolio uses
a September 30, 2026 cutoff and was reviewed retrospectively on December 7,
2026. [Executed output](../outputs/decision-output.md)

**System decision. Revise before decision use.** Permit use for the simulated
pilot and audit only. Before relying on the system, update NVIDIA’s valuation
inputs and share-count bridge, align ETF holdings dates and establish when
those observations were available, and test coupled NVIDIA, technology and
market shocks. Require a clean run and new data checks before reconsidering
the system. [Validation and AI use](validation-and-ai-use.md)

## What drives the decision

The reviewed filing evidence links inventory write-downs to cost of sales.
Holding the other operating assumptions fixed, the stress cuts the inherited
72.5% gross-margin assumption to 70.0%. The DCF moves from **$66.22 to
$63.39 per diluted share**, a **4.27%** change relative to the model base.
The candidate sleeve’s estimated **2.97%** direct NVIDIA exposure comes
mainly through VOO. Applying the same shock to the 60% VOO / 40% BIL reference
sleeve gives a **0.215%** loss. The difference measures direct exposure under a
single-company shock. [NVIDIA 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) · [Fund inputs](../data/nvda_exposure.json) · [Executed values](../outputs/results.json)

## Conditions and reversal triggers

- **Pause the pilot** if modeled NVIDIA sleeve loss exceeds **0.25%**, the
  AI finding loses source support, or a held fund’s NVIDIA exposure cannot be
  supported. Reconsider after correcting the input and rerunning both screens.
- **Reject a new simulated allocation** if missing portfolio data or changed
  inputs leave no feasible portfolio under the mandate. The screen preserves
  the inherited limits and does not automatically relax them.
- **Keep prospective monitoring in simulation.** Track monthly data quality,
  measured exposures and drift. At the annual review, compare net performance
  and realized volatility with the benchmark and the original mandate.

This system cannot establish the likelihood of the NVIDIA shock, the
portfolio’s total tail loss, current NVIDIA fair value or prospective ETF
performance. The holdings are retrospective, the DCF uses historical inputs,
and the stress excludes spillovers and derivative exposure.
