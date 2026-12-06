# Second simulated five-reviewer panel: Major Revision (6 December 2026)

The decision letter was simulated (five reviewers of the same model family; shared errors are possible) on `paper/ijie/manuscript.pdf` v0.7. The table below lists every requested change and what was done. All new numbers come from `revision_checks.py` (outputs in `results/`) or from the corrected `reviewer_checks.py`, and are checked by `tests/check_paper_numbers.py` (683 checks, all passing).

## Required for re-review

| # | Request | Done |
|---|---|---|
| 1 | Cost C: drop learning-time readings; present raw and adjusted C as scenarios | "Practice-adjusted" renamed **frequency-standardised C**. Raw C = timings of English QWERTY typists; standardised C = English key-pair frequency held at its median. Removed: "first weeks after a switch", "after long use", "equal practice", "describes long-term use", and raw C as a burden measure. Methods, results, discussion, limitations, conclusions and abstract updated. Table 8 columns renamed. |
| 2 | Disclose the selection rule and stage; compare +2, +3, +6, same-hand +6 and the Pareto candidate in one table | New **Selection history** paragraph in the methods (see the author check below). New **Table 6** (`results/candidates.csv`): swaps, letters moved, relocated %, SFB, costs A, B, raw C, standardised C, and the stage at which each candidate was defined. |
| 3 | Fix the optimality bounds, label best-found layouts, limit the cost-B verdict to tested scenarios | QAP gap now best found / bound − 1: **12.08%** (A) and **3.47%** (B), previously 10.8% and 3.4% with the wrong denominator (`reviewer_checks.qap_bounds`). "Optimal" is renamed **Best found** in all tables and figures. The cost-B break-even is described as a uniform-shift scenario, and a new sensitivity analysis uses the typist groups of Dhakal et al. (2018) (`results/cost_b_scenarios.csv`). |

## Other points

| Reviewer | Point | Done |
|---|---|---|
| Editor | "Most Azerbaijani typists" | Replaced by "primary keyboard of the Azerbaijani input profile in Windows (Microsoft, 2024)"; the Microsoft Learn page was checked (az-Latn-AZ: Azerbaijani Latin keyboard, 042C:0000042C). |
| Editor | 25 letters shared with US QWERTY; W carries ü | Computed (`results/us_qwerty.csv`) and stated in *Conflict with English QWERTY*. |
| Editor | Keep "six swaps, 12 letters, 52% of keystrokes" in the abstract | Kept. |
| Methodology | Role of comments/Wikipedia in the choice of k = 6 | Selection history: swaps on books only; k = 6 fixed early, when books and an earlier copy of the comments had been analysed; Wikipedia, costs B and C, best k-swap, Pareto front and same-hand variant came later. |
| Domain | Dhakal et al. (2018) typist groups | Full text checked: alternation 5–20 ms faster for fast, trained and untrained typists, 20–28 ms slower for slow typists. Scenarios: QWERTY+6 ahead by 0.75–5.49 ms for typists with an alternation benefit; **PÜŞUD ahead by 1.99–6.48 ms** for the slow-typist penalty. Stated in results, discussion, conclusions and abstract. |
| Domain | The 85.6% vowel–consonant share needs layouts with similar finger and row loads | New analysis (`results/pusud_matched.csv`): 4,000 random layouts within ±1 pp of PÜŞUD's 8 finger and 3 row loads have a median SFB of 17.60% (95% range 15.42–19.88%). PÜŞUD's 14.42% is lower than 99.62% of them. The lowest SFB found under the constraint is 11.15%. Their vowel–consonant share is 89.43% (84.16–93.70%). **The story changed:** PÜŞUD's high SFB follows from its index-finger loads, not from the base-model rule. Contribution 3, the PÜŞUD section, highlight 4, conclusions and abstract were rewritten. |
| Application | Main study question = joint effect of finger and hand changes | The user-study paragraph now states the joint effect as the primary question and the covariate model as a sensitivity analysis. |
| Devil's advocate | Choice of QWERTY+6 depends on the measure of change | The "Why we keep QWERTY+6" bullet was rewritten as "The choice depends on the measure of change" and no longer argues from standardised C as "long-term use". |
| Devil's advocate | Show +2 separately; compare continuations of +3 | QWERTY+2 is in Table 6 and has its own bullet. Exhaustive continuations of QWERTY+3 that keep its six letters (4,909,125 layouts, `results/continuations.csv`): under A the best continuation moves the same six letters as QWERTY+6 (1.4347 vs 1.4446; QWERTY+6 attains 96.2% of its gain); under B the best moves other letters (150.99 vs 153.82 ms; 58.0%). |

## Author check

- **Selection history.** The text says that k = 6 was fixed when the book corpus and an earlier copy of the comment corpus had been analysed, and that the comment results may have informed the choice. This comes from the project notes of 3 November 2026: "Nəticə 2 korpusda təsdiqlənib. Layout-lar yalnız kitab korpusunda qurulub, şərh korpusu test kimi istifadə olunub." If the author chose six swaps before looking at the comments, the sentence can be strengthened.
