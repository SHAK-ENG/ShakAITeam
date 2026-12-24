# Scorecards for every task type (0–2 per item)

Video and design use `scorecard.md` (20 points). Everything else uses the matching card below. The front desk
(Draft) or the reviewer (Balanced/Polished) scores the work, and the score goes into `tasks.csv` `score`, scaled
to /20, where it is compared across jobs. Quality bar after scaling: Draft ≥14, Balanced ≥16, Polished ≥18.

## Code (feature, bug-fix)
| # | Check | 2 = |
|---|---|---|
| 1 | Acceptance criteria met | all, verified by running |
| 2 | Tests | new/updated tests fail before, succeed after |
| 3 | Minimal diff | no unrelated changes |
| 4 | Follows codebase patterns | matches neighbouring code |
| 5 | Root cause / design stated | one clear line |
| 6 | No regressions | affected suite and type check green |
| 7 | Security & data | no private values in code, inputs validated |
| 8 | Efficiency | no re-exploration of known knowledge; usage ≤ the type's median |

## Research
| 1 Question answered directly | 2 Primary sources cited | 3 Claims match sources | 4 Recency checked | 5 Unknowns stated | 6 Decision-useful summary | 7 Within the search budget |

## Writing (docs, campaign copy, landing copy)
| 1 Audience fit | 2 Clear hierarchy | 3 Provable claims only | 4 Brand voice | 5 Concise | 6 Commands/links verified | 7 CTA clear |

## Plan / product
| 1 Outcome-focused | 2 Owners and dates | 3 Dependencies & critical path | 4 Risks with mitigations | 5 Scope cuts explicit | 6 Measurable success criteria |
