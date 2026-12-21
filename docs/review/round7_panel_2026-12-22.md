# Seventh simulated panel (22 December 2026)

Five simulated reviewers (one model family; correlated errors possible) read `paper/draft.md` (v0.7, after rounds 1–6) with instructions not to re-raise points the current text already addresses.

## Decision: Minor Revision

| Reviewer | Recommendation | Weighted score |
|---|---|---|
| Editor-in-Chief | Minor | 72.4 |
| R1 Methodology | Minor | 71.8 |
| R2 Domain | Minor | 69.4 |
| R3 Perspective | Minor | 72.9 |
| Devil's Advocate | no CRITICAL; 3 MAJOR, 6 MINOR | — |

All tables checked (2, 3, 6, 7, 8, 9) match the CSVs. The QAP bound, the enumeration counts, the continuation shares, the cost-B scenario ranges and break-evens, the MCMC sampler, and the bootstrap were all found correct.

## Substantive findings verified by Claude

| Finding | Reviewer | Verification |
|---|---|---|
| **Raw C is not raw on filled cells.** The 369 sparse cells are filled by a frequency-neutral model, which favours QWERTY+6 because 28% of its mass falls there. If sparse cells are filled consistently with their English pair counts, QWERTY+6 is behind PÜŞUD and QWERTY-Az on every corpus: books 209.32 / 200.88 / 204.15 ms with each cell's own count, 198.95 / 194.40 / 197.54 ms with counts floored at n_min. | R1 W1 | `revision_checks.c_count_fill` → `results/cost_c_countfill.csv` |
| **The load decomposition is asymmetric.** "Loads account for about half" compares PÜŞUD's floor with QWERTY-Az's actual rate. Comparing like with like: random-placement medians are 17.62 vs 7.49 (+10.1 points, more than the whole 6.74-point excess). PÜŞUD is 3.2 points better than its median, while QWERTY-Az sits at its median (44.57% of matched layouts are worse). | R1 W2, R2 W1, DA m1 | arithmetic on `matched_loads.csv` |
| **"About 1%" holds only for books.** Against the best six-swap layout, the cost-A loss is 5.2% on comments and 2.5% on Wikipedia, and cost B is 1.18 / 0.49 ms worse. | EIC W3, DA M3 | `kswap_best6.csv`, `gap_closed_all.csv` |
| **QWERTY+3 is as robust as QWERTY+6, or more.** Under cost B with a 5 ms alternation benefit, QWERTY+3 is within 0.24 ms of QWERTY+6 on books and Wikipedia and 0.59 ms better on comments. With 0 ms, QWERTY+3 is better on every corpus. Under raw C it is better on every corpus. | DA M1 | `cost_b_scenarios_layouts.csv`, `candidates.csv` |
| **The headline cost-B gain assumes the transcribed alternation benefit.** QWERTY-Az → QWERTY+6 is 170.44 → 153.82 ms as transcribed, but 184.94 → 174.81 ms with a 5 ms benefit (books). | DA M2 | `cost_b_scenarios_layouts.csv` |
| **Same-hand rolls are halved.** Inward bigram rolls fall from 20.12% to 10.76% on books, and no cost model prices this. | R2 W2 | `layout_metrics_extra.csv` |
| **Same-hand +6 tie** is at an alternation benefit of 9.3–11.9 ms, not "about 9 ms". | EIC, R1 | `cost_b_scenarios.csv` |

## Other points

- **Editor-in-Chief.** Fit argument from occupational keyboard use and finger load; cost-B scenarios as a table; split the Introduction; transferable methods paragraph; highlights.
- **R3 Perspective.**
  - Keycap assumption: QWERTY-Az legends vs US legends.
  - Stakeholder groups: novices, touch typists, visual-search typists, multilingual typists.
  - Saving over QWERTY-Az under every model.
  - Shortcut slips (Ctrl+F, Ctrl+H, …).
  - "Relearning burden" vs proxies in the title and Discussion.
  - Scope note on North Azerbaijani.
- **R2 Domain.**
  - Load on the stretch keys (*ə* on the ' key).
  - Link burden proxies to QWERTY-similarity metrics.
  - Word-boundary limitation.
  - "Conclude" → "argue" for Bi & Zhai.
  - Source of the 30–60 ms typewriting figure.
  - Noyes and Osgood: read them or drop them.
- **R1 Methodology.**
  - Tolerance and search-effort sensitivity of the 11.15% figure.
  - k-swap ILS hit counts and "at least 95.4%" wording.
  - Corpus-only label on the paired CI in Table 7.

## Author decision needed

Given the QWERTY+3 finding and the count-consistent raw C, should the paper keep QWERTY+6 as the main candidate, with QWERTY+3 reported as an equally or more robust option, or make QWERTY+3 the main candidate?

## Status (22 December 2026)

The author kept QWERTY+6 as the main candidate and asked for QWERTY+3 to be presented as an at least equally robust, more conservative option. All verified findings and the other points were applied (`revision_checks.py`: `cost_c_countfill.csv`, `cost_b_scenarios_layouts.csv`, `matched_tolerance.csv`, stretch keys in `ergonomics.csv`). The new tolerance check showed that the 11% lowest rate is fragile (2.00% within ±2 points), so highlight 4 and the abstract now use the median of matched random layouts. Not changed: the title (the author's choice), Noyes (1983) and Osgood (1949), which are kept and disclosed as cited for their main points. Number checker: 743 checks, all passing.
