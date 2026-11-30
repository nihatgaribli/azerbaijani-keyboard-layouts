# Simulated peer review — "Six Swaps Beat a National Standard"

- **Manuscript:** `paper/latex/main.tex` (IEEE conference version, 5 pages); the long version `paper/draft.md` was used for context.
- **Date:** 3 November 2026.
- **Mode:** full (5 perspectives). This is a simulation: all five reports were written by one model, so their errors are correlated. Use it as a pre-submission checklist, not as a prediction of the real outcome.
- **Rule:** the reviewers did not edit the manuscript. Every factual claim in these reports was checked against `results/` before it was written down. Checks run for this review are listed in the Appendix.

---

## Phase 0 — Field analysis and reviewer configuration

| Item | Assessment |
|---|---|
| Primary field | Human–computer interaction: text entry, keyboard layout optimisation |
| Secondary fields | Combinatorial optimisation (QAP), corpus linguistics (Azerbaijani), ergonomics |
| Paradigm | Quantitative and computational: corpus statistics plus model-based simulation; no human data yet |
| Target venue | IEEE AICT (conference, 5–6 pages); later PLOS ONE or IJAIT once a user study exists |
| Maturity | Complete draft with unusually strong reproducibility; outstanding `[TODO]` items in author block, adoption evidence, and repository URL |

| Seat | Configured identity |
|---|---|
| **EIC** | Programme chair of an applied ICT conference (AICT track on HCI and language technology). Weighs regional relevance, clarity, and whether the claims match a simulation-only study. |
| **R1 — Methodology** | Researcher in combinatorial optimisation and computational keyboard design (QAP, SA/ILS, cost-model validity). |
| **R2 — Domain** | Text-entry researcher (HCI), familiar with the CHI/TOCHI layout-optimisation literature and with keyboard adoption studies. |
| **R3 — Perspective** | Sociolinguist and language-policy researcher working on Turkic languages and on how national IT standards are adopted. |
| **DA — Devil's Advocate** | Challenges the central claim that a "minimal-change" layout is the realistic route to adoption. |

---

## Phase 1 — Reviewer reports

### EIC report

**Summary.** The paper compares the two Windows layouts for Azerbaijani on three corpora. It shows that PÜŞUD's single-letter design overloads the index fingers and doubles the same-finger bigram rate. It proposes QWERTY+6, six pair swaps of the familiar layout, which beats PÜŞUD under two cost models, 27 weight settings, and three registers.

**Fit.** The fit to AICT is good. The topic is regional, concrete, and has a policy angle (a national standard nobody uses).

**Strengths**
1. Clear, falsifiable diagnosis: the index-finger load (30.4% + 27.9%) explains the same-finger rate (14.48%).
2. Robustness is unusually broad for a conference paper: held-out corpora, a second, empirically measured cost model, a sensitivity grid, bootstrap CIs, and an exact check of the greedy procedure.
3. Reproducibility is exemplary: pinned data, fixed seeds, one command, and an automatic number checker.

**Weaknesses**
1. **The title and contribution 2 overclaim relative to a simulation-only study.**
   - "Beat" and "dominates" are model statements, and the abstract never says *in simulation*.
   - Contribution 2 says QWERTY+6 "dominates PÜŞUD", but Table II shows PÜŞUD is better on home-row share (59.59 vs 58.76) and little-finger load (5.75 vs 11.25). It is not dominance in the Pareto sense.
   - *Fix:* write "outperforms PÜŞUD on both cost models" and add "in simulation" or "a corpus-based evaluation" to the claims.
2. **"Little used" and "has not displaced QWERTY-Az" are asserted without evidence.** These sentences carry the motivation. Cite a usage figure, a survey, or the 2013 press coverage explicitly, or soften the wording.
3. **Several TODOs remain:** affiliation, e-mail, and repository URL.

**Recommendation for AICT:** minor revision.

**Scores (0–100):** originality 68 · rigour 78 · evidence 72 · coherence 80 · writing 82 · literature 55 · significance 66.

---

### R1 — Methodology

**Summary of the method.** Cost model A is a hand-set effort model. Cost model B is the İşeri–Ekşioğlu measured digraph matrix. Optima are found by SA with 2-opt and checked by ILS. Greedy pair swaps define QWERTY+k, and the best k-swap layouts are found by exhaustive search for k ≤ 3 and by ILS above that.

**Strengths**
- The QAP formulation is correct and the search is verified independently: 14/16 ILS starts reach the cost-A optimum, and 16/16 reach the cost-B optimum.
- The k-swap analysis is a genuine methodological addition. It is exact for k ≤ 3, and the ILS is validated against the exhaustive result.
- The transcription check of the İşeri matrix is careful.

**Major issues**
1. **The CIs measure the wrong uncertainty.** All within-corpus intervals are tiny: ±0.01–0.07 points for SFB. With millions of bigrams, "every paired difference excludes zero" is close to automatic and tells the reader little. The uncertainty that matters is model uncertainty, especially in cost B, which rests on seven typists.
   - *Fix A:* state plainly that the CIs cover corpus sampling only.
   - *Fix B (stronger):* propagate cost-B uncertainty. Perturb each cell of T by its reported between-participant SD, if the paper gives it, or by a fixed ±x%, re-evaluate the four layouts, and report how often the ranking holds.
2. **The sensitivity analysis varies the penalties but not the base effort b(p).** The values b ∈ [0, 4.2] are hand-set and drive the home-row and little-finger trade-off, which is exactly where PÜŞUD and QWERTY+6 differ.
   - *Fix:* add a perturbation of b (e.g. ±25% random noise, 100 draws) or an alternative published base-effort table, and report the ranking stability.
3. **"The two cost models agree" rests on three points:** the two optima and QWERTY+6.
   - *Fix:* sample random layouts, or all k ≤ 2 swap layouts, and report the rank correlation between C_A and C_B. This is cheap and turns an anecdote into evidence.
4. **Practical effect size is missing.** A difference of 7.85 ms per keystroke is about 5% of 161.7 ms. Give the relative difference, and do not convert it to WPM without saying that this is a model inference.

**Minor issues**
- "Seven participants and all 241 same-hand key pairs": state that the alternating-hand cells are *derived* in the same sentence. It is stated, but only later.
- Within-word bigrams only: say how much timing is lost by ignoring letter→space→letter transitions, or cite why thumb–space independence is acceptable.
- Table IV's cost-B columns are greedy under B, not QWERTY+6. The caption says so, but readers will still misread the table. Consider splitting it or moving the cost-B part to the text.

**Scores:** rigour 74 · evidence 70 · reproducibility 95.

---

### R2 — Domain (text entry and layout optimisation)

**Strengths.** The paper places PÜŞUD in its history. The bigram-class analysis (62 SFB types removed, 60 created) is the kind of mechanism-level evidence the field asks for.

**Major issues**
1. **Missing directly relevant prior work.**
   - **Feit et al., "AZERTY amélioré: computational design on a national scale"** (*Communications of the ACM*, 2021, DOI 10.1145/3382035). This is the closest precedent: a national keyboard standard designed computationally, with explicit attention to familiarity and adoption. The paper must cite it and position itself against it: their design kept the familiar letter layout and changed only the special characters, whereas here the letters move.
   - **Bi, Smith & Zhai, "Quasi-QWERTY soft keyboard optimization"** (*CHI 2010*, DOI 10.1145/1753326.1753367). This is the canonical "optimise while staying close to QWERTY" study; the minimal-change idea is theirs in a soft-keyboard setting.
   - **Carpalx** (Krzywinski) is invoked ("in the spirit of Carpalx") but not cited.
2. **The adoption argument is not anchored in the adoption literature.** The paper's central practical claim is that a familiar layout with a few changes will be adopted where a full redesign was not. Cite the evidence on learning and switching costs, and state the expected relearning burden. Nivasch & Azaria (2023) is already cited and could be used for this.
3. **The "de facto" status of QWERTY-Az is assumed.** Many Azerbaijani users type on US-English or Turkish Q layouts and omit special letters. The comments corpus hints at this: the ə share is 7.56%, against 9.89% in books. Acknowledge this and, if possible, cite a source.

**Minor issues**
- Fig. 2, the SFB figure: the caption "(barely visible)" is informal. Say "CIs are narrower than the markers".
- Spell out "ANSI row-stagger" and state the finger assignment for the punctuation keys that hold national letters.

**Scores:** literature 50 · contribution 68.

---

### R3 — Perspective (language policy, sociolinguistics)

**Strengths.** The paper is one of very few to evaluate an official keyboard standard of a post-Soviet Turkic language quantitatively. The policy implication — evaluate bigrams, not just letters, before standardising — is useful for other countries.

**Issues**
1. **The corpora are not independent of the current layout.** Informal writers substitute *e* or *a* for *ə*, as the paper itself notes. Part of the reason is that ə sits on an awkward key in QWERTY-Az. The comments corpus is therefore partly a *product* of the current layout, and a layout that makes ə easier could shift the text distribution itself. This is not a flaw, but it deserves one sentence in the limitations: register differences may reflect keyboard habits, not only language.
2. **Mobile typing.** Most everyday Azerbaijani text is probably typed on phones. The paper scopes this out, which is correct, but should say who still types on physical keyboards (offices, education, government) so that the significance is not overstated.
3. **Standardisation pathway.** If the authors want policy relevance, add one paragraph on what adoption of QWERTY+6 would require: an OS vendor, the AzStand procedure, keycap printing, and educational use. Leave the details for the journal version if space is short.
4. **Stakeholders.** The authors of PÜŞUD are a stakeholder. The text treats them fairly; keep the tone that way. The "Q. Əfəndiyev = G. Afandiyev" TODO should be resolved before any public version.

**Scores:** significance 70 · broader impact 72.

---

### Devil's Advocate report

**Strongest counter-argument (≈250 words).**
The paper's practical claim is that "minimal-change revisions of QWERTY may be a more realistic path than complete redesigns". The evidence for *realistic* is the number six. But the six swaps relocate twelve letters — a, e, f, h, i, j, k, m, n, y, ü, ə — and these letters account for **52.1% of all keystrokes** in the book corpus (`results/key_load.csv`). They include the three most frequent letters: a (10.0%), ə (9.9%) and i (9.5%). In motor-learning terms, a typist must remap half of everything they type. The change is smaller than PÜŞUD's (95.9% of keystrokes), but it is not small.

Worse, near-identical layouts may be the *hardest* to keep apart. A user of QWERTY+6 will still meet QWERTY-Az on every shared computer. Two layouts that agree on 20 keys and disagree on 12 high-frequency keys invite proactive interference: the old motor programme fires on exactly the keys that changed. A completely different layout, such as PÜŞUD, may be *easier* to keep separate. The paper never models this cost. Its "staged transition" argument (QWERTY+3 → QWERTY+6) assumes that interference is cheap, but staging doubles the number of times the typist must relearn.

Until a user study measures relearning time and interference, the conclusion should be framed as "lower simulated cost, with a smaller relocation set", not as a more realistic adoption path.

**Issue list**

| Severity | Dimension | Location | Issue |
|---|---|---|---|
| **CRITICAL** | Factual accuracy | §IV-C, "Robustness of the swap choice"; draft §4.3; CLAUDE.md finding 10 | "QWERTY+6 is the only six-swap layout we found that beats PÜŞUD under both cost models in all corpora" is **false** given the paper's own §IV-F. The best six-swap layouts for cost A *and* for cost B both beat PÜŞUD under both models in all three corpora (`results/kswap_best6.csv`). The sentence predates the k-swap analysis and was not updated. Only the *greedy-under-B* layout loses to PÜŞUD. |
| MAJOR | Framing | Title, abstract, conclusion | "Minimal change" is defined by swap count, not by relearning burden. Report the keystroke share of moved letters (QWERTY+6 52.1%, PÜŞUD 95.9%) and let readers judge. |
| MAJOR | Overgeneralisation | Contribution 2 | "Dominates" (see the EIC report): PÜŞUD wins on home row and little finger. |
| MAJOR | Unverified causal claim | Abstract ("because the original design optimised single-letter frequencies only"); §I | The causal attribution rests on Abbasov et al. (2009). Make sure the authors have read that paper and that it indeed uses only unigram frequencies. If not, soften to "consistent with a design based on single-letter frequencies". |
| MINOR | Selection | §IV-B | Greedy selection used cost A, and cost A is then one of the two evaluation criteria. This is mitigated by cost B and the held-out corpora, but say it explicitly. |
| MINOR | Little-finger load | Discussion | QWERTY+6 doubles the little-finger share relative to PÜŞUD (11.25 vs 5.75). Mention this in the discussion, not only in the uncertainty paragraph, since little-finger strain is an ergonomic concern. |

**Ignored alternatives.**
- A layout that keeps QWERTY-Az letters fixed and only moves ə to a better key. Fewer moved keystrokes; is any of the gain kept?
- Staged adoption ordered by *least interference* rather than by greedy cost gain.

**Missing stakeholders.** Typists who share computers, such as offices and schools, where interference matters most.

**Observations (not defects).** The internal consistency machinery (the number checker and the fresh-run reproduction) is stronger than in most published work. The critical issue above is a *logic* claim, which a numeric checker cannot catch.

---

## Phase 2 — Editorial decision

**Decision for IEEE AICT: Minor revision.** The DA's CRITICAL item blocks acceptance as is, but it is a one-sentence fix.
**Decision for a journal (PLOS ONE or IJAIT) without user data: Major revision.** The adoption claim needs evidence or must be reframed.

**Consensus (raised by ≥ 3 seats)**
- Claims must be framed as simulation results (EIC, R1, DA).
- The adoption and "realistic path" argument is under-supported (R2, R3, DA).
- The robustness evidence and reproducibility are strengths (all five).

**Disagreement**
- R1 wants cost-B uncertainty propagation now; the EIC considers it optional for AICT. **Arbitration:** do the cheap version for AICT, a ±x% perturbation of T with the ranking frequency reported, and the full version for the journal.

### Revision roadmap (priority order)

| # | Priority | Action | Source | Effort |
|---|---|---|---|---|
| 1 | **Must** | Correct the "only six-swap layout" sentence in main.tex §IV-C, draft §4.3, and CLAUDE.md finding 10. QWERTY+6 is the only one of the *greedy* layouts that beats PÜŞUD under both models; the best six-swap layouts do too. Add a logical check for this to `check_paper_numbers.py`. | DA | 15 min |
| 2 | **Must** | Replace "dominates" in contribution 2; add "in simulation" or "corpus-based" to the abstract and conclusion. Consider a title such as "Six Swaps Outperform a National Standard in Simulation: …". | EIC, DA | 15 min |
| 3 | **Must** | Cite Feit et al. (2021, AZERTY amélioré), Bi, Smith & Zhai (2010, Quasi-QWERTY) and Carpalx; position the minimal-change idea against them. | R2 | 30 min |
| 4 | **Must** | Report the keystroke share of moved letters (52.1% vs 95.9%) and add a short interference and relearning limitation. | DA | 15 min (number from code) |
| 5 | **Must** | Resolve `[TODO]`s: affiliation, e-mail, repository URL, and evidence for "little used". | EIC | author |
| 6 | Should | Cost-B robustness: perturb T and report ranking stability. Cost-A robustness: perturb b(p) likewise. | R1 | 1–2 h |
| 7 | Should | Rank correlation between C_A and C_B over random or k ≤ 2 layouts. | R1 | 30 min |
| 8 | Should | State that bootstrap CIs cover corpus sampling only; give relative effect size (≈5%). | R1 | 10 min |
| 9 | Should | Verify that Abbasov et al. (2009) uses only unigram frequencies; otherwise soften the causal wording. | DA | author |
| 10 | Could | One sentence each on: register differences possibly shaped by the current layout; who still types on physical keyboards; standardisation pathway. | R3 | 20 min |
| 11 | Could | Fig. 2 caption wording; ANSI and punctuation-key finger assignment; Table IV cost-B note. | R1, R2 | 10 min |

---

## Appendix — checks run for this review

| Claim used in a report | Check | Result |
|---|---|---|
| Best six-swap layouts beat PÜŞUD under both models in all corpora | `results/kswap_best6.csv`, A and B columns, all 3 corpora | True for best-6 (A) and best-6 (B) |
| Moved letters' keystroke share | `results/key_load.csv`, QWERTY-Az shares of the 12 moved letters, books | 52.1% (QWERTY+6); 95.87% (PÜŞUD, 30 letters) |
| Most frequent letters | same file | a 10.04%, ə 9.89%, i 9.54% |
| Carpalx citation missing | grep of `references.bib`, `draft.md` | no entry |
| Feit et al. 2021 exists | Crossref | *Communications of the ACM*, DOI 10.1145/3382035 |
| Bi, Smith & Zhai 2010 exists | Crossref | *Proc. CHI 2010*, DOI 10.1145/1753326.1753367 |
| Relative effect ≈ 5% | 7.85 / 161.67 (`measured_cost.csv`) | 4.9% |

---

## Status after the first revision (3 November 2026)

| # | Status | What was done |
|---|---|---|
| 1 | Done | The "only six-swap layout" sentence was corrected in main.tex, draft.md, and CLAUDE.md. `check_paper_numbers.py` now checks the underlying fact and fails if the wrong wording returns. |
| 2 | Partly done | "Dominates" was replaced and "in simulation" was added to the abstract, contributions, discussion, and conclusion. **The title is the author's decision.** |
| 3 | Done | Feit et al. (2021), Bi, Smith & Zhai (2010), and Carpalx were cited, with a positioning sentence. Metadata comes from Crossref and the Carpalx site; the full texts were not read, so the descriptions are kept general. |
| 4 | Done | The moved-letter keystroke share is reported: 52.10 / 51.41 / 52.24%, and 95.87% for PÜŞUD (`robustness.py` → `moved_letters.csv`). An interference limitation was added. |
| 5 | Author | `[TODO]`s remain. |
| 6 | Done | Perturbation of both models (`robustness.csv`). Cost B: at σ = 0.10 the ranking holds in every draw; at σ = 0.20 QWERTY+6 < PÜŞUD in 97.7–99.4% of draws. Cost A: at σ = 0.5 the ranking holds in every draw; at σ = 1.0, 99.9–100%. |
| 7 | Done | Agreement is only **moderate** (Spearman ρ = 0.55–0.69), and the text was softened accordingly. This finding came out of the review. |
| 8 | Done | The CI scope is stated; the relative effect is 4.4–5.0%. |
| 9 | Author | Check Abbasov et al. (2009). |
| 10 | Done | Sentences on keyboard habits shaping register, on phone typing, and on the little-finger trade-off were added. The standardisation pathway was left for the journal version. |
| 11 | Done | Fig. 2 caption fixed; the selection note (swaps chosen with cost A) added. |

LaTeX now runs to 6 pages; only the last 5 reference lines spill over. Check the AICT page limit.
