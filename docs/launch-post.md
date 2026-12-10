Codex (GPT-6) assisted with implementation, source review, validation and
drafting this post. The demonstration also uses a manually reviewed Codex
response to select a valuation stress.

The submitting analyst owns the analysis and the decision. Education, not
investment advice.

# When NVIDIA downside changes an ETF committee decision

An investment committee can own a company without ever buying its stock
directly. A broad equity ETF can carry a meaningful allocation to one issuer,
and a portfolio can own that issuer through several funds at once. That can
leave a gap between two familiar pieces of finance work. A corporate valuation
can explain where an issuer is vulnerable, and a portfolio model can recommend
a mix of funds. The committee still needs to know whether the vulnerability
is large enough to change its action.

This project connects those pieces in a local Python dashboard. It reuses a
NVIDIA discounted cash flow model and an ETF portfolio application built
earlier in the course. The portfolio engine starts with a specific hypothetical
investor and screens thousands of candidate allocations. The valuation engine
recomputes cash flow and value when an operating assumption changes. The
bridge between them measures the sleeve’s direct exposure to NVIDIA and
applies the percentage change from the valuation scenario.

### Start with the business evidence

The financial statement question was how inventory pressure can affect
margin. NVIDIA describes charging inventory provisions to cost of sales.
The AI review compares that passage with a separate disclosure on export
restrictions and nominates a model driver. In the saved run it chose gross
margin. The application checks the source identifier, the exact quoted text,
the publication date and the driver supported by that excerpt. A review note
is required before the finding starts a new calculation. [NVIDIA FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm)

The distinction matters. The filing supports a mechanism and describes a
historical net margin impact that includes sales of inventory previously
written down. Projecting that historical number as an additional recurring
expense would go beyond the evidence. The dashboard therefore applies a
separately specified 2.5-percentage-point margin sensitivity. The change flows
through the statements and valuation; the financial engine retains control
of the arithmetic. The exact prompt, model response and review rationale are
available in the repository. [AI and validation record](validation-and-ai-use.md)

### Translate the stress into a committee action

The original mandate screen selects a sleeve with **35% VOO, 5% FNDX and
60% BIL**. Estimated net annual return is **6.57%**, and annualized volatility is
**4.90%**. NVIDIA’s modeled base and downside values are **$66.22 and $63.39**
per diluted share. The percentage difference is the issuer shock applied to
the sleeve. Using the direct NVIDIA positions in the fund disclosures, the
candidate has approximately **2.97%** NVIDIA exposure. A **4.27%** decline in
that exposure implies a modeled loss of about **0.13%** of the sleeve.
The 60% VOO / 40% BIL reference mix loses about **0.22%** under the same shock.
[Executed output](../outputs/decision-output.md)

The simulated pilot passes the illustrative **0.25%** sleeve loss limit. The
recommendation is a **5–10% simulated sleeve and 0% live capital**. That decision
depends on evidence remaining available and the portfolio continuing to pass
both screens. Under a more severe test, the ETF optimizer still passes its
original mandate while the NVIDIA exposure loses more than the added budget
permits. The committee action then changes to defer. When a held fund’s
exposure is missing, the app leaves the stress unquantified and pauses the
pilot decision. Both behavior changes are visible in the validation tests.

There is a second recommendation about the tool itself. **Revise it before
using it to make decisions.** The ETF estimates use retrospective adjusted
prices, and the funds’ holdings snapshots come from different dates. The
corporate model uses a historical opening balance sheet and a fixed diluted
share proxy. The exposure calculation isolates NVIDIA and holds other assets
fixed, so it leaves out possible moves in competitors, customers, and the
broader technology market. A committee evaluating a real allocation would
need synchronized holdings, fresher corporate inputs, and broader scenario
tests grounded in prospective monitoring.

### What the dashboard makes inspectable

The screen shows the original mandate result and the new action side by side.
A reviewer can see which source supports the active stress, adjust its size,
and export the resulting scenario with the evidence attached. The saved output
keeps the calculation legible even for a reader who never starts the server.
The expense of a weaker assumption becomes visible as a change in the
decision, and an absent input shows up as a reason to stop and investigate.

The application runs from one Python command and includes its base case.
Readers can reproduce the numbers, challenge a portfolio assumption, or
inspect the source review from the dashboard. The practical question it leaves
with any committee is where to set the loss budget for one issuer and what
evidence would justify acting if that limit were crossed.
[README and source map](../README.md)
