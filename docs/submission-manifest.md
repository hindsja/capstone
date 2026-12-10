# Capstone submission manifest

Draft for the local package. Repository links use paths that resolve inside
the published GitHub repository. For Brightspace, use the assigned repository’s
absolute GitHub URLs and check access from an account without owner privileges.

| Item | Location | Evidence or status |
| --- | --- | --- |
| Repository | [Repository root](../) | Publish the capstone folder as the repository root or link to its directory at the frozen commit. |
| Optional deployment | [Local launch instructions](../README.md#launch) | Local Python app. |
| Visible executed output | [Decision output](../outputs/decision-output.md) · [Full results](../outputs/results.json) | Includes date, decision, material inputs and output. |
| Decision memo | [decision-memo.md](decision-memo.md) | Attach the same Markdown file in Brightspace. |
| Validation and AI use | [validation-and-ai-use.md](validation-and-ai-use.md) | Attach the same Markdown file in Brightspace. |
| Locked Changed-Input Record | [Record section](validation-and-ai-use.md#locked-changed-input-record) | Awaiting student-authored prediction, pre-run GitHub commit and executed comparison. |
| Video 1 | YouTube link pending | How the system was built with AI, up to 6:00. Add title, duration, evidence timestamps and access confirmation. |
| Transcript 1 | Pending | Attach or link the transcript covering Video 1. |
| Video 2 | YouTube link pending | Technical overview, up to 10:00. Add title, duration, evidence timestamps and access confirmation. |
| Transcript 2 | Pending | Attach or link the transcript covering Video 2. |
| Video 3 | YouTube link pending | Committee presentation opening with the live app, up to 8:00. Add title, duration, evidence timestamps and access confirmation. |
| Transcript 3 | Pending | Attach or link the transcript covering Video 3. |
| Launch-post draft | [launch-post.md](launch-post.md) | Attach the same Markdown file in Brightspace. |
| Load-bearing AI component | [ai_review.py](../ai_review.py) | `call_purdue()` sends the request, `validate_proposal()` and `validate_review()` guard the output. [Prompt](../outputs/manual-ai-prompt.txt) · [Manual record](../data/saved_ai_review.json) |

Frozen files include the README, source, environment example, inputs, tests,
outputs and written records. For the final submission, confirm the
instructional team’s access, video visibility and transcripts, and the
Brightspace receipt. [Student checklist](https://raw.githubusercontent.com/CinderZhang/FIN43900-Fall2026/main/projects/major-project-student-checklist.md) · [Week 16 checks](https://raw.githubusercontent.com/CinderZhang/FIN43900-Fall2026/main/lessons/week-16/capstone-submission-week.md)
