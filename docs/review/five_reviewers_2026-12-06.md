# Simulated five-reviewer panel — draft v0.4 (2026-12-06)

Five independent reviewer agents (read-only, no shared context): Editor-in-Chief (IJHCI), methodology/statistics, domain (keyboard layouts, Turkic typing), cross-disciplinary (human factors, motor learning, adoption, ethics), Devil's Advocate. Claims that the reviewers derived themselves were re-checked by code before being listed here (section "Verified").

## Decisions

| Reviewer | Recommendation | Scores (1–10) |
|---|---|---|
| EIC (IJHCI) | Reject in current form, encourage resubmission with user-study data; best fit now: PLOS ONE (ideally Registered Report) or a condensed IJIE version | originality 5, rigour 7, significance 4, clarity 5, IJHCI fit 3 |
| Methodology | Major revision | design 6, statistics 6, reproducibility 9, transparency 9 |
| Domain | Major revision | literature 5, novelty 5, domain accuracy 6, contribution 6 |
| Cross-disciplinary | Major revision | practical relevance 6, HF validity 5, adoption realism 3, ethics 6 |
| Devil's Advocate | Core claim survives "with heavy qualification"; major revision | — |

Editorial synthesis: **major revision** (for IJHCI: reject-and-resubmit after the user study). No reviewer found a number that does not match the CSVs (methodology reviewer checked 10 groups of numbers, all matched).

## Verified (recomputed 2026-12-06)

1. Cost A without bigram penalties (SFB = SH = RJ = 0) favours PÜŞUD on all corpora: books 1.1759 vs 1.2142 (QWERTY+6); comments 1.2702 vs 1.3069; Wikipedia 1.1668 vs 1.2108. With SH = RJ = 0, QWERTY+6 wins only above an SFB penalty of 0.371 / 0.359 / 0.466; the 27-setting grid starts at 1.
2. Share of the best six-swap gain attained by greedy (cost A): books 98.2%, comments 90.7%, Wikipedia 95.8% (the paper reports only books).
3. Gap to the optimum closed by QWERTY+6 under raw cost C: books 35.2%, comments 8.9%, Wikipedia 26.5% (practice-adjusted C: 92.1 / 93.0 / 93.3%).
4. Raw C depends on the sparse-cell threshold n_min (books, QWERTY+6 / PÜŞUD / QWERTY-Az): n_min 50: 184.89 / 183.45 / 191.1; 100: 184.92 / 182.80 / 190.53; 500: 179.83 / 187.85 / 181.66. The paper does not report this.
5. Book corpus: 22,082 exact duplicate lines (11.4% of lines, 7.7% of characters); Wikipedia 503, comments 11. Not disclosed.
6. Primary study contrast (books, bigram mass): class A alternates hands 0% (S0) → 90.3% (S5); class M 50.3% → 77.0%; class B 94.6% → 0%; both letters moved: A 27.2%, M 28.6%, B 63.9%. H1 is therefore confounded with hand alternation, H1b with double unfamiliarity.
7. Finger load (books): right index PÜŞUD 27.87%, QWERTY+6 26.77% (index total 58.3% vs 49.2%). All nine vowels are on the right hand in QWERTY+6; e, ə, i, u, ü share the right index.

## Consensus issues (raised by ≥3 reviewers)

1. **Circularity and shifting decision rule.** Swaps chosen with cost A, headline numbers in cost A; the best-6 (A) and the cost-A front layout beat QWERTY+6 on held-out data under A and B; QWERTY+6 is kept by arguments chosen after the results (practice-adjusted C, nesting, 17 keys). Fix: one decision rule stated in advance and applied to every competitor; lead with model-free statistics and B.
2. **Cost C is weak/post hoc.** Practice adjustment added after seeing results, fully parametric, key-level English practice not removed, uncertainty not propagated, n_min sensitivity unreported. Fix: label exploratory, n_min table, observed-cells-only variant, stop using it as tie-breaker.
3. **Cost B rests on derived alternation cells.** QWERTY+6's advantage is mostly the shift to alternation, and those cells were derived from Salthouse, not measured. Fix: structured sensitivity (offset of the alternating block, break-even value).
4. **"Relearning burden" and "minimal change" overclaim.** Burden is proxied; 52% of keystrokes relocate, 31% change hand; not on the relocated-share Pareto front. Fix: reframe title/claims, or justify the swap count as burden measure.
5. **The planned study tests mechanism, not adoption.** No PÜŞUD arm, no end-to-end speed outcome, 75 min training; H1/H1b confounded (Verified 6); no multiplicity control for two primary hypotheses. Fix: covariates or matched M subset, realistic null simulation, gatekeeping H1 → H1b, intrusion-error analysis, retention/switching block; or narrow the claims.
6. **"Index-finger overload" diagnosis of PÜŞUD is one-sided.** QWERTY+6's right index is nearly as loaded (Verified 7). Fix: per-finger table for all layouts; the cause is vowel–consonant co-location on the same finger.
7. **Missing Turkic mechanism.** QWERTY+6 rediscovers Dvorak / Turkish F vowels-on-one-hand; vowel harmony explains the SFS rise. Fix: state it, top SFS trigrams, link to Turkish F.
8. **Positioning and literature.** Missing: Bi & Zhai 2016 (IJQwerty), Dunlop & Levine 2012 (speed–familiarity Pareto), Karrenbauer & Oulasvirta 2014 (exact QAP/IP), Feit et al. 2016 (how we type), Liebowitz & Margolis 1990, Noyes 1983, Tok et al. 2019 (Turkish F vs E learning), Osgood 1949, Turkish F (Yener 1955), Tarmak/Minimak; Feit et al. 2021 and Bi et al. 2010 mis-characterised; Dhakal et al. 2018 and Klein 2026 must be read in full.
9. **Interference with English (US QWERTY).** 10 of the 12 moved letters are shared with English; every language switch becomes a near-identical but different map. Fix: discuss; "conflict with US QWERTY" metric; measure in the study.
10. **Presentation.** 11 result subsections, ~300 numbers, §5 reads like a preregistration, no Discussion section. Fix: restructure into main results / burden / robustness (one summary table), shrink §5, add a Discussion (adoption, standardisation, touch-typing prevalence).

## Other important single-reviewer points

- k-swap ILS for k ≥ 9 reached its best in only 1–4/16 runs, so "greedy attains at least 95.4%" is logically backwards (best-found is an upper bound); add a QAP lower bound (methodology, domain).
- "Optimal" label conflicts with "best-known"; SA random starts never reached the best layout (EIC, methodology).
- Missing metrics: home-position share (8 keys, excluding G/H), lateral-stretch bigrams, distance-weighted SFB, inward/outward rolls, word-boundary effects (domain).
- PÜŞUD description: T is a unigram model; K₂/K₃ definition is ambiguous; cite primary 2002/2005 papers and Abbasov & Gasimov 1998; affiliations in 2009 (domain).
- Ethics: keystroke timing is a behavioural biometric, so "anonymous" is inaccurate; neutral wording in the information sheet (demand characteristics); experimenter is the layout's author; peer recruitment; compensation and attrition (cross-disciplinary).
- Power simulation: MC error at 400 replications (±0.02), no bigram-slope variance or serial correlation in the DGP, t(n−1) validated only under that DGP (methodology).
- Corpus duplicates (Verified 5): deduplicate and rerun.

## Prioritised revision roadmap

**A. Analyses (pipeline can run them)**
1. Deduplicate the book corpus; rerun everything.
2. Cost A: margin decomposition, extend SFB grid to 0–0.5, report break-even (Verified 1); re-derive greedy +6 at grid points.
3. Cost B: alternation-block offset sensitivity and break-even.
4. Cost C: n_min table; observed-cells-only adjusted C; key-level practice term; bootstrap over cells/participants.
5. Held-out greedy/best shares and one tie threshold (Verified 2); gap-closed under all models (Verified 3).
6. New metrics: per-finger table, home-position share, LSB, distance-weighted SFB, rolls, top SFS trigrams, conflict with US QWERTY.
7. QAP lower bound (Gilmore–Lawler) for the optima.
8. User-study design: covariates or matched M subset; realistic null (layout changes, unfamiliarity ∝ moved letters, no SFB effect); gatekeeping H1 → H1b; intrusion-error analysis; ≥ 2,000 replications.

**B. Writing**
9. Fix one decision rule; lead with model-free + B; cost A as in-sample; C exploratory.
10. Reframe title/claims (simulation + mechanism; "candidate whose adoption costs are untested").
11. Restructure §4 (main results / burden / robustness table), shrink §5, add Discussion.
12. Literature and accurate characterisation (list above); read Dhakal 2018 and Klein 2026.
13. Turkic mechanism (vowels on one hand, vowel harmony).
14. Ethics documents: biometric data, neutral wording, peer recruitment, attrition.

**C. Strategic (author)**
15. Venue: IJHCI needs the user study; now PLOS ONE (Registered Report) or condensed IJIE.
