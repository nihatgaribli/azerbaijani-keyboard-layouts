# OSF Preregistration — QWERTY+6 learning study

*Organised by the sections of the OSF Preregistration template. Submit before any data collection.*

## Study information

**Title.** Do six letter swaps reduce same-finger typing cost? A within-subject learning study of an Azerbaijani QWERTY revision.

**Authors.** Nihat Garibli (Baku State University).

**Description.** A corpus-based simulation proposes QWERTY+6, which differs from the Azerbaijani QWERTY layout by six letter-pair swaps (f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i). In the simulation, the share of within-word bigrams typed with the same finger falls from 7.68% to 4.17%. We test whether bigrams whose same-finger status changes are typed correspondingly faster or slower once the new layout has been practised.

**Hypotheses.**

- **H1 (primary, directional).** For bigrams that are same-finger in QWERTY-Az but not in QWERTY+6 (class A, 62 types), the inter-key interval relative to class M decreases from session 0 (QWERTY-Az) to session 5 (QWERTY+6). Class M contains bigrams that include at least one moved letter but whose same-finger status does not change. Scope of the claim: class-A bigrams also gain hand alternation (0% → 90.18% on books, class M 50.51% → 77.49%; `results/class_alternation.csv`). In a simulated null without any same-finger cost but with the alternation effects of practice-adjusted 136M Keystrokes times, the primary test rejected in 77.7–92.3% of replications (`results/study_design_checks.csv`). H1 therefore tests the joint effect of the six swaps on class-A bigrams (loss of same-finger strokes and gain in hand alternation) and is not interpreted as evidence for the same-finger term alone; the covariate model (Sensitivity iii) is reported for that question.
- **H1b (primary, directional).** For bigrams that become same-finger in QWERTY+6 (class B, 60 types), the inter-key interval relative to class M increases. H1b is tested in the same analysis as H1, with the same sequential threshold, but only if H1 is supported (fixed-sequence gatekeeping).
- **H2 (secondary).** Words-per-minute increases across sessions 1–5, and total error rate decreases.
- **H3 (exploratory).** QWERTY-Az typing speed in session 6 differs from session 0 (interference). No directional prediction; we report an estimate with its 95% CI.

## Design plan

**Study type.** Experiment, within-subject, no randomisation of condition order. Learning a new layout cannot be counterbalanced against an over-learned one.

**Blinding.** Participants are not told which bigrams are of interest.

**Study design.** Seven sessions, each separated by 1–3 days:

| Session | Layout | Content |
|---|---|---|
| 0 | QWERTY-Az | 3 warm-up sentences, the baseline test (set 0), then the baseline block (25 sentences, see below) |
| 1–5 | QWERTY+6 | 15 min practice, then the test (sets 1–5) |
| 6 | QWERTY-Az | 3 warm-up sentences, then the test (set 6) |

**Baseline block (session 0).** After the baseline test, participants type a fixed block of 25 sentences on QWERTY-Az in two parts (13 and 12 sentences), each preceded by an enforced 60-s break. The sentences and their order are fixed in `docs/stimuli/baseline_block.csv` (`make_baseline_block.py`). They are not used in any test set or in the practice pool and share no word of four or more letters with the session-5 sentences. They were chosen so that the class-A and class-M bigram types in session 0 (set 0 plus block) match those in session 5 (set 5 plus the first 25 practice sentences): the summed Jensen–Shannon divergence is 0.1951 bits for set 0 alone and 0.0522 bits with the block (median for random blocks: 0.1527). The two parts are balanced in composition. Session 0 is limited to 45 minutes; its actual duration is measured in the pilot.

Each test consists of 15 sentences. The labels of the 12 changed keys are covered with stickers in sessions 1–5.

**Stimuli.** We use seven disjoint sets of 15 lower-case sentences without punctuation, drawn from Azerbaijani Wikipedia with a fixed seed (2026). Before selection, sentences are screened automatically: sentences with proper names (a capitalised word after the first), with a word that occurs fewer than 3 times in the book corpus, with sensitive topics (a fixed list of word stems on death, war, religion, and similar), or with Turkish words are removed. This leaves 2,313 of 22,916 sentences that pass the length filter. The author also reads every sentence before data collection. Each set is selected among 2,000 random candidates to match the bigram distribution of the book corpus (Jensen–Shannon divergence 0.116–0.131 bits). The sets also match the same-finger rate of each layout: 7.57–8.21% for QWERTY-Az and 4.05–4.31% for QWERTY+6. Each set contains 37–49 class-A and 13–18 class-B bigram tokens. Files: `docs/stimuli/`.

**Software.** `study/typing_test.html` (version 1.1), a single offline HTML file. It logs every key-down with `performance.now()` resolution of 0.1 ms, recording both `key` and `code`, in all phases (warm-up, practice, test and baseline block). In session 0 it enforces the two 60-s breaks before the parts of the baseline block. It also detects when a participant types on the wrong layout.

## Sampling plan

**Existing data.** None at the time of registration.

**Data collection procedure.** Participants are students of Baku State University, recruited by announcement. Inclusion criteria:

- age ≥ 18;
- touch typing, observed by the experimenter in session 0;
- baseline speed ≥ 25 WPM in session 0;
- no hand, wrist, or shoulder pain or injury in the past 6 months;
- no prior use of PÜŞUD, Dvorak, Colemak, or other alternative layouts.

**Sample size.** Two-stage group-sequential design. The interim analysis is run when 25 participants have valid sessions 0 and 5, and the final analysis at 40. The two-sided α of .05 is spent with the Lan–DeMets O'Brien–Fleming-type function α(t) = 2 − 2Φ(z₀.₉₇₅/√t); with information fraction 25/40 the nominal two-sided p thresholds are 0.0132 (interim) and 0.0450 (final). The study stops at the interim analysis only for efficacy (H1 coefficient negative and p below the threshold); there is no futility stop. If recruitment ends with more than 25 but fewer than 40 participants, the final analysis uses the participants reached: the interim threshold actually used is kept, and the final threshold is solved so that the overall two-sided α is .05, given the correlation √(25/n) between the interim and final test statistics (`analyze_study.seq_p_bound`; for example 0.0486 for n = 30). If 25 or fewer valid participants are reached, a single analysis at α = .05 is run. Participants already enrolled when the interim analysis is run complete all sessions; if the study stops at the interim analysis, the confirmatory decision is based on the first 25 valid participants, and the data of the others are reported separately. We will report how many candidates were contacted, how many touch type, and how many reach 25 WPM in session 0.

**Sample size rationale.** The primary analysis is a linear mixed model with crossed random effects for participants and bigrams (see Analysis plan). Practice-adjusted inter-key times from 136M Keystrokes predict a change of −0.1012 in the median class-A/class-M log-ratio between sessions 0 and 5 (noise-free, sets 0 and 5); in simulations of the full protocol this corresponds to a mean coefficient of −0.163 in the primary model. We treat this as the expected effect. The smallest effect of interest is a coefficient of −0.05 (log units): class-A bigrams becoming 10.9 ms faster relative to class M (median class-A interval 222.9 ms), about 0.31 of the simulated prediction on the same scale. It is chosen as a mechanism criterion, not as a practically relevant speed gain (`results/min_effect_basis.csv`, `results/sesoi_calibration.csv`). Operating characteristics of the sequential design were simulated with the effect scaled so that the mean coefficient equals −0.05 (`results/power_sequential.csv`, 1,000 replications per scenario and 2,000 under the null): power 0.779–0.816 with expected n 35.1–35.6; at fixed n = 25 and n = 40 (α = .05) the power would be 0.609–0.643 and 0.797–0.829; at the predicted effect the study stops at the interim analysis in 0.978–0.985 of replications; under the null the overall two-sided rejection rate is 0.047. Power at the smallest effect of interest is therefore close to 0.80, and slightly below it when sensitivity varies between participants (τ_γ = 0.5). Earlier designs are reported for transparency: a participant-level t-test on the median log-ratio (test sentences only) had power 0.35–0.37 at n = 25 for a median change of −0.05 and would have needed about 71 participants for 0.80 power (`results/power_min_effect.csv`); with an assumed d_z = 0.6, a paired t-test had power 0.82 at n = 25 (`power_analysis.py`). A pilot (5–8 participants, sessions 0–2) precedes the main study. It is not used to choose n, and its effect size is not used at all. It checks the protocol and measures the duration of session 0, the screening ratio (candidates contacted / touch typists / ≥ 25 WPM in session 0), the variance components of the primary model and the share of words lost to errors. These quantities are used only to re-run the simulation of the 25/40 design before the main study; if its power at the smallest effect of interest falls clearly below 0.80, the preregistration is updated before any main-study data are collected. Pilot participants are not included in the main study.

**Stopping rule.** One interim analysis at 25 valid participants (see Sample size); otherwise data collection stops at 40 valid participants or on [date], whichever comes first. At the interim analysis, any result other than support for H1 means that data collection continues to the final analysis. Participants already enrolled when the 40th valid participant is reached complete all sessions; the final analysis uses the first 40 valid participants, and the data of the others are reported separately.

## Variables

**Measured variables.**

- **WPM** = (|T| − 1) / S × 60 / 5, where S is the time from the first to the last character key-down in the sentence.
- **Total error rate** = (MSD + IF) / (C + MSD + IF), with C = max(|P|, |T|) − MSD (Soukoreff & MacKenzie, 2003). IF is approximated by the number of Backspace presses.
- **Inter-key interval (IKI)** of within-word bigrams. Only words typed without Backspace and identical to the presented word are used, and 0 < IKI ≤ 2000 ms. IKIs are taken from the test sentences of every session (the primary and secondary tests use sessions 0 and 5; the other sessions are descriptive) and, for the primary analysis, also from the baseline block of session 0 and the first 25 practice sentences of session 5. The practice order is fixed and identical for all participants (`make_typing_test.py`), and at 20 WPM 26 sentences are reached in 15 minutes; a participant who types fewer contributes the practice sentences reached.
- **Subjective comfort and fatigue:** 7-point Likert ratings after each session; in session 6, an overall rating of the layout.
- **Bigram classes.** A and B as defined in `results/bigram_classes.csv`. M: contains a moved letter (a e f h i j k m n y ü ə) and is neither A nor B. S: all other bigrams.

**Indices.** For each participant and session, r_c = log(median IKI_c / median IKI_M), for c ∈ {A, B}, computed from test sentences. Δ_A = r_A(S5) − r_A(S0) and Δ_B = r_B(S5) − r_B(S0) are secondary indices.

## Analysis plan

**Statistical models.**

- **H1 (primary):** linear mixed model, fitted by REML (`lmm.py`), on log(IKI) of class-A and class-M tokens: log(IKI) ~ c × s + (1 + c + s + c:s || participant) + (1 + s || bigram), with c = +½ (A) / −½ (M) and s = +½ (session 5) / −½ (session 0); uncorrelated random effects. The test statistic is the Wald ratio of the c × s coefficient, referred to a *t* distribution with n − 1 degrees of freedom, two-sided, against the nominal threshold of the sequential design (0.0132 at the interim analysis, 0.0450 at the final analysis; see Sample size). The by-bigram random slope for session lets the result generalise over bigrams rather than to the specific stimulus sentences. In simulations with an unchanged layout (true effect zero) and α = .05, this test rejected at 0.028–0.052; a normal reference distribution rejected at up to 0.068, and the participant-level median test at 0.045–0.268, depending on the stimulus sets (`results/power_h1_models.csv`). `lmm.py` agrees with statsmodels MixedLM (`tests/test_lmm.py`).
- **H1b (primary, gatekept):** the same model on class-B and class-M tokens; the c × s coefficient is expected to be positive. It is tested confirmatorily only if H1 is supported, at the analysis at which the study stops and against the same threshold. This fixed-sequence procedure keeps the familywise error rate of H1 and H1b at the level of the sequential design. If H1 is not supported, the H1b estimate is reported descriptively.
- **Sensitivity (reported, not used for inference):** H1 (i) without part 2 of the baseline block, (ii) with test sentences only, and (iii) with two token-level covariates: whether the bigram is typed with two hands under the layout of its session, and the number of moved letters in the bigram multiplied by session. Covariate (iii) addresses the main alternative explanation: class-A bigrams also gain much more hand alternation than class-M bigrams (`analyze_study.py`, "H1 həssaslıq: kovariatlar").
- **Fatigue check (session 0):** the same model with part instead of session (block part 2 versus part 1, and block versus test); a class × part coefficient different from 0 is reported as a possible fatigue effect. The primary analysis is not changed by this check.
- **Secondary:** one-sample *t*-tests of Δ_A and Δ_B against 0, at α = .05 without correction; they are reported descriptively and do not enter the classification of H1.
- **H2:** per-participant least-squares slope of WPM (and of total error rate) over sessions 1–5, followed by a one-sample *t*-test against 0.
- **H3:** paired difference WPM(S6) − WPM(S0) with its 95% CI; no directional prediction, hypothesis test or equivalence bound.
- **Descriptive:** per-participant median IKI of classes A, B, M and S in each session (`participant_session.csv`).

All analyses above are implemented in `analyze_study.py` (`--stage aralıq` for the interim analysis, `--stage yekun` for the final one). The script was validated on simulated data (`tests/test_analyze_study.py`). With a simulated same-finger effect of 35%, it detects H1 and H1b. Under the null, the mean estimate across 10 simulated datasets does not differ from 0.

**Inference criteria.**

- **H1** is supported if the c × s coefficient is negative and p is below the O'Brien–Fleming threshold of the analysis at which the study stops.
- **H1b** is supported if H1 is supported and the c × s coefficient (B versus M) is positive with p below the same threshold, at the same analysis.
- **Interpretation of H1, fixed in advance** (`analyze_study.classify`):
  1. *Supported:* as above. If the 95% CI lies entirely below −0.05, the effect is at least the smallest effect of interest; if the CI includes −0.05, the effect is present but its size relative to −0.05 is uncertain; if the CI lies entirely between −0.05 and 0, the effect is present but smaller than the smallest effect of interest. If the study stops at the interim analysis, the estimate may be biased away from zero and the unadjusted CI may undercover, so the statement "at least the smallest effect of interest" is then made with caution.
  2. *Inconclusive:* all cases that are neither 1 nor 3, that is, not supported and the lower limit of the 90% CI at or below −0.05 (typically the CI includes both 0 and −0.05). This is not evidence of no effect.
  3. *No effect of interest:* not supported, and the lower limit of the 90% CI is above −0.05 (one-sided equivalence test at α = .05). A significant effect in the opposite direction falls here and is reported separately.
  Under the null, the simulated design ends in category 3 in 0.977 of replications; at the smallest effect of interest it is inconclusive in 0.174–0.197. At the interim analysis, a result other than category 1 means that data collection continues. Reported CIs are unadjusted for the sequential design, which we note.
- **H2** uses α = .05 for each test.

**Data exclusion.**

- A session is excluded if the layout-mismatch rate exceeds 5%, meaning the participant typed on the wrong layout.
- A sentence is excluded from WPM means if its WPM falls outside 5–250.
- A participant is excluded from H1/H1b if session 0 or session 5 is missing or excluded.
- All exclusions are reported.

**Missing data.** Participants with partial sessions are included in the analyses for which their data are sufficient: H1/H1b require valid sessions 0 and 5, H2 requires at least 3 valid sessions among sessions 1–5, and H3 requires valid sessions 0 and 6. Missing values are not imputed.

**Exploratory analyses.**

- Spearman correlation, per participant, between median bigram IKI in session 5 and the İşeri and Ekşioğlu (2015) digraph costs.
- Comparison with class S, which is confounded with the unfamiliarity of moved letters.
- **Intrusion errors:** in test sentences, an error in which the key pressed is the target letter's position in the other layout (QWERTY-Az in sessions 1–5, QWERTY+6 in session 6), per 1,000 target keystrokes on moved letters, by session; session 0 gives the chance rate of such keys. Counted only where the typed prefix matches the presented text (`analyze_study.intrusions`, `intrusions.csv`).
- Subjective comfort and fatigue ratings across sessions (descriptive).
