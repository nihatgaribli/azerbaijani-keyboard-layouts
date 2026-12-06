# Final pre-submission panel (6 December 2026)

Five simulated reviewers (one model family; shared errors are possible) read `paper/draft.md` v0.7 after the Major Revision. They wrote independently and checked numbers against `results/`.

## Decision: Minor Revision

| Reviewer | Recommendation | Weighted score |
|---|---|---|
| Editor-in-Chief | Minor Revision | 71.5 |
| R1 Methodology | Minor Revision | 70.1 |
| R2 Domain (keyboard ergonomics) | Minor Revision | 69.7 |
| R3 Perspective (human factors, adoption, policy) | Minor Revision | 73.0 |
| Devil's Advocate | no CRITICAL issue; 6 MAJOR, 6 MINOR | — |

All tables that were checked (2, 3, 6, 7, 8, 9) match the CSVs. The QAP bound, the enumeration counts (17,954,456 and 4,909,125), the paired bootstrap and the MCMC acceptance rule were found correct.

## Claims verified by Claude against code and results

| Claim | Reviewer | Verified |
|---|---|---|
| *a* (10.074%) is more frequent than *ə* (9.931%) on books; "the most frequent letter, *ə*" is wrong | R2 | yes (`load_stats`) |
| QWERTY+6 has five vowels on the right index finger (e, i, u, ü, ə) plus f, not three | R2 | yes (`kbd_eval.finger`) |
| Cost-B break-even, as alternation − same-hand: books +4.0 ms, comments −1.5 ms, Wikipedia +9.4 ms; the abstract's "unless hand alternation is slower than one-hand typing" is wrong for comments | R1, DA, EIC | yes (`cost_b_alternation.csv`) |
| With a 5 ms alternation benefit, same-hand +6 beats QWERTY+6 under cost B on every corpus (by 0.97–1.57 ms); with a 20 ms benefit QWERTY+6 is ahead (1.86–2.41 ms); same-hand +6 beats PÜŞUD in all scenarios | DA M3 | yes (recomputed) |
| Raw C with n_min = 500: QWERTY-Az beats QWERTY+6 on comments (1.92 ms) and Wikipedia (0.47 ms); not reported | DA M5 | yes (`cost_c_extra.csv`) |
| "Loads, not placement" overstated: the load floor (11.15%) explains about 3.5 of PÜŞUD's 6.74-point excess over QWERTY-Az; placement explains the other ~3.3 | R1 W1, R2 W3, DA M6, EIC | yes (arithmetic on `pusud_matched.csv`) |

## Revision roadmap

### A. Must fix (factual or claim–evidence mismatch)
1. *ə* → "*a* and *ə*, the two most frequent letters" (Layouts).
2. Right-index vowels: five, carrying most of that finger's load (trigram bullet).
3. Cost-B condition: give the per-corpus break-even, i.e. "unless the alternation benefit falls below about 2 ms (comments) to alternation being 4–9 ms slower (books, Wikipedia)". Applies to the abstract, Discussion and Conclusions.
4. "Loads, not placement" → "the loads set a floor of about 11%; PÜŞUD lies 3.3 points above that floor, about half of its excess over QWERTY-Az." Rewrite highlight 4, contribution 3 and Conclusions. Add the same matched-load null for QWERTY-Az and QWERTY+6 loads as a control (R1, DA).
5. Same-hand +6 under the alternation scenarios (DA M3): report it; the ranking of QWERTY+6 and same-hand +6 under cost B depends on the alternation benefit.
6. Report the n_min = 500 reversal against QWERTY-Az (DA M5).
7. Highlight 2 and the Discussion bullet "Captures most of the benefit": add the cost-B condition and raw C's 9.1–34.0%; label gap-closed under C as "relative to the A/B optima".
8. Independence section: the model-free statistics are components of cost A (DA M1).
9. Say plainly that no criterion selects k = 6; QWERTY+3 is better than QWERTY+6 under raw C on every corpus (DA M4).
10. Language: "less than halves" → "more than halves"; "and a lower SFB" → "and has a lower SFB"; "main adjusted version" → "frequency-standardised C".
11. Conclusions: the generalisation to other language communities becomes a hypothesis.

### B. Recommended (strengthens IJIE fit)
12. Ergonomic paragraph: little-finger load 29.14% → 11.37%, maximum single-finger load per layout, the right index finger at 26.7%; cite finger-independence literature only after verification.
13. National-letters-only layouts (R3): the 7! = 5,040 permutations of ə, ı, ö, ü, ğ, ç, ş over their own keys, with no English letter moved, as the lowest-burden option in Table 6.
14. MCMC diagnostics (chains from different starts, per-chain medians) and multi-start ILS for the constrained minimum (R1).
15. Shortcut keys (Ctrl+A on the physical K key) and deployment scenarios (shared PCs, phones, Russian or English typing) (R3).
16. Remove project-history sentences ("Before duplicates were removed…", "The original annealing result was not optimal…") (EIC).
17. Literature: Colemak/Tarmak/Minimak-type staged QWERTY derivatives as grey literature (verify first); a primary source for Turkish F; check Noyes (1983) and Osgood (1949) or drop them (EIC, R2).
18. `submission_notes.md`: abstract is 247 words, not 236.

## Status (6 December 2026)

All items 1–18 were carried out (`revision_checks.py`: `matched_loads.csv`, `ergonomics.csv`, extended `cost_b_scenarios.csv`, national-letters row in `candidates.csv`). Exceptions: no finger-strength or strain reference was added, because Häger-Ross & Schieber (2000) shows the little finger is among the more independent digits and does not support a weakness claim, so the load paragraph stays descriptive. Tarmak and Minimak could not be verified and are not cited; Colemak is (colemak.com). Noyes (1983) and Osgood (1949) are kept, cited for their well-known main points as stated in the reference note. Number checker: 707 checks, all passing.
