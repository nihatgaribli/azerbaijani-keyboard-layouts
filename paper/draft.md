# A few letter swaps for the Azerbaijani keyboard: A corpus-based simulation of gains, relearning burden, and comparison with the national standard

**Short title:** A few letter swaps for the Azerbaijani keyboard

**Nihat Garibli**^1,\*^

^1^ Baku State University, Baku, Azerbaijan

\* Corresponding author: qaribli.nihat.nemat@bsu.edu.az (ORCID 0009-0003-4755-6356)

*Draft v0.8 (target: International Journal of Industrial Ergonomics), 22 December 2026. All numbers are produced by the scripts in the project repository (`run_all.py`); see Software and reproducibility.*

---

## Abstract

QWERTY-Az, the default Azerbaijani keyboard in Windows, places only 44% of keystrokes on the home row; the little fingers type 29% of letters, and 7.7% of within-word bigrams are typed with the same finger. We ask, in simulation, how much a few letter swaps improve it, compared with the national standard PÜŞUD. We use three corpora (books, 8.2 M letters; social-media and e-commerce comments, 3.9 M; Wikipedia, 10.0 M) and three cost models: an effort model (A), hybrid digraph times from seven typists (B), and inter-key times of 77,323 English typists (C). Three greedy swaps chosen on books already give a lower modelled cost than PÜŞUD under costs A and B, without reducing same-finger bigrams. Six swaps (QWERTY+6) move 12 letters carrying 52% of keystrokes (PÜŞUD: 96%), cut same-finger bigrams to 4.2% and little-finger load to 11%, but raise same-finger skipgrams from 8.7% to 15.3%. QWERTY+6 has a lower cost than PÜŞUD under cost A for all 27 weight settings, and under cost B only if hand alternation saves at least about 2 ms per bigram; if it saves 5 ms or less, the last three swaps add little. Under cost C, QWERTY+6 is ahead only after an exploratory standardisation of English bigram frequency; with English timings and frequency-consistent filling of sparse cells, PÜŞUD is ahead. PÜŞUD's finger loads, 58% on the index fingers, make high same-finger rates typical: random layouts with the same loads have a median of 17.6%, PÜŞUD 14.4%. Relearning and interference costs have not been measured.

**Keywords:** keyboard layout, Azerbaijani, minimal change, same-finger bigrams, digraph cost, simulation

## Highlights

- Six letter swaps cut same-finger bigrams on QWERTY-Az from 7.7% to 4.2%.
- Lower modelled cost than PÜŞUD; under cost B only if hand alternation saves ≥2 ms.
- The national standard PÜŞUD nearly doubles same-finger bigrams, to 14.4%.
- Random layouts with PÜŞUD's finger loads have a median of 17.6% same-finger bigrams.
- The 12 moved letters carry 52% of keystrokes; relearning costs are unmeasured.

---

## Introduction

Keyboard layout optimisation has a long history. It ranges from Dvorak's criteria (Dvorak et al., 1936) to metaheuristic searches such as ant colonies, genetic algorithms, and simulated annealing (Eggers et al., 2003; Wagner et al., 2003; Deshwal & Deb, 2006; Malas et al., 2008; Onsorodi & Korhan, 2020). Optimised layouts are rarely adopted, however, because users and institutions have already invested heavily in QWERTY (David, 1985; Feit et al., 2021); whether this persistence is a market failure or a reasonable outcome is disputed (Liebowitz & Margolis, 1990), and the debate over QWERTY and its alternatives is decades old (Noyes, 1983).

Some work therefore respects existing habits. Bi, Smith and Zhai (2010) optimised a soft keyboard while keeping letters close to their QWERTY positions. Bi and Zhai (2016) bounded the optimisation of a gesture-typing keyboard by its distance from QWERTY and obtained IJQwerty, which differs from QWERTY in a single pair of keys: it was as fast as QWERTY on first use and improved expert gesture typing, and the authors argue that a learnable layout must closely resemble QWERTY. Dunlop and Levine (2012) optimised touchscreen layouts on a Pareto front of speed, spell-correction ambiguity and similarity to QWERTY; in their test, speed fell to 64% of QWERTY on first use and recovered to 85% within four short sessions. Feit et al. (2021) used computational optimisation to design the new French standard keyboard, which leaves the unaccented letters and the digits in their AZERTY positions and reorganises accented characters and symbols. Nivasch and Azaria (2023) combined genetic search with a neural evaluation function and studied, with 300 participants, how users of different experience levels adapt to new layouts. Klein (2026) optimised layouts for comfort using human typing preferences and language-dependent n-grams. Yılmaz and Çiçek (2016) showed that a few rearrangements of the Turkish Q keyboard raise the home-row share from 43.9% to 60.6%. Among enthusiast layouts for physical keyboards, Colemak moves 17 keys of QWERTY, only two of them between the hands, and keeps common shortcuts in place (Coleman, 2006). The peer-reviewed minimal-change studies concern soft keyboards, gesture typing or the Turkish Q layout.

We follow this minimal-change line for Azerbaijani, a language close to Turkish. For physical touch typing in Azerbaijani, and unlike Yılmaz and Çiçek, we estimate the relearning burden of each change with proxy measures and map the trade-off between burden and gain, we compare the greedy swaps with the best layouts reachable with the same number of swaps, and we compare the result with an existing national standard under three cost models.

In the Republic of Azerbaijan, Azerbaijani is written in a 32-letter Latin alphabet that includes ə, ı, ö, ü, ğ, ç, ş (South Azerbaijani, spoken in Iran, is written in the Perso-Arabic script and is outside our scope), and two layouts ship with Windows:

- **QWERTY-Az** ("Azerbaijani Latin", KBDAZEL) is a QWERTY layout. It adds the national letters at the punctuation positions and on W. It is the primary keyboard of the Azerbaijani input profile in Windows (Microsoft, 2024).
- **PÜŞUD** ("Azerbaijani (Standard)", KBDAZST) is a complete redesign developed by scientists of the Institute of Cybernetics of the Azerbaijan National Academy of Sciences. It was adopted as a standard by a decision of the collegium of the Ministry of Communications and Information Technologies in 2010 (Milli.az, 2013). It is listed in the national standards catalogue as AZS 495-2010, "language-dependent keyboard layout of letters of the alphabet of Azerbaijan" (AzStand, 2023). Its scientific basis is a probabilistic-statistical method that uses single-letter, letter-pair and letter-triple frequencies and measured finger speeds (Abbasov et al., 2009; Hajiyev & Afandiyev, 2009). The layout shipped with Windows 8.1 in October 2013 (Milli.az, 2013; Oxu.az, 2013). Switching to it was never mandatory, and QWERTY-Az remained available alongside it (Milli.az, 2013). We are not aware of usage statistics. Press coverage at its release doubted that users would switch (Milli.az, 2013), and we know of no evidence that it has displaced QWERTY-Az.

PÜŞUD is therefore the natural reference for any revision: it shows what a complete, carefully designed redesign achieves. This paper asks four questions:

1. How much can a small number of changes to the default layout improve it?
2. How many keystrokes do these changes relocate, and how efficient are they for that amount of change?
3. How do minimal-change layouts compare with the national standard PÜŞUD?
4. Are the answers robust to the text register, the cost model and its weights, and sampling noise?

The contributions are as follows:

1. **A minimal-change layout.** In simulation, QWERTY+6 closes most of the gap between QWERTY-Az and an optimised layout under costs A and B, and the greedy swaps are close to the best six-swap layout found; its first three swaps form a more conservative candidate (see *Six swaps*, *How good is the greedy sequence?* and *Relearning burden*).
2. **A map of the burden–gain trade-off.** We measure how far relocated letters move and whether they change hand, compute a Pareto front of cost against relocated keystrokes, and derive a same-hand alternative (see *Relearning burden*).
3. **A comparison with the national standard.** PÜŞUD's same-finger bigram rate is about twice that of QWERTY-Az. Random layouts with its finger and row loads, which put 58% of keystrokes on the index fingers, have a median rate of 17.62%, against 7.49% with the loads of QWERTY-Az; within its loads PÜŞUD places letters better than chance, and small changes to the loads would allow far lower rates (see *Comparison with the national standard*).
4. **A robustness analysis** over three corpora with train/test separation, three cost models, trigram statistics, 27 penalty-weight settings, perturbations of the cost models, bootstrap confidence intervals, and cross-checked best-known optima (see *Trigram statistics* and *Robustness*).
5. **Open materials.** We release the code, data processing, keyboard files for Windows, Linux, and macOS, and draft materials for a planned user study.

## Materials and methods

### The layouts

Fig 1 (`fig_key_heatmap`) shows the four main layouts compared in this paper on the 32 letter positions of an ANSI keyboard: 12 top-row, 11 home-row, and 9 bottom-row keys. The same-hand alternative is given in Appendix B.

```text
QWERTY-Az                  PÜŞUD
q ü e r t y u i o p ö ğ    p ü ş u d b m y o h x j
 a s d f g h j k l ı ə      g ı s a r n ə l i c ğ
  z x c v b n m ç ş          ç f v t k e q z ö

QWERTY+6 (candidate)       Best found (cost A)
q m y r t e u h o p ö ğ    g v ü e ö x k s y c ç f
 k s d n g i ə a l ı j      t i a ə ı m n r l d z
  z x c v b f ü ç ş          p ğ o u j q b ş h
```

**QWERTY-Az.** The national letters occupy keys that QWERTY reserves for punctuation, at the right edge of the keyboard. Two of the three most frequent letters sit under the little fingers: *a*, the most frequent, under the left one and *ə* under the right one.

**PÜŞUD.** PÜŞUD places the most frequent letters (a, ə, i, r, n, l) on the home row, as its design intended. However, it assigns a, r, d, u, t, k to the left index finger and ə, n, m, b, e, q to the right index finger. Frequent Azerbaijani bigrams such as *ar*, *da*, *ən*, *mə* are therefore typed with one finger.

**PÜŞUD's design.** According to Q. Əfəndiyev of the Institute of Cybernetics, one of its creators, the layout grew out of a 2002 base model and a 2005 proposal. Its design took into account "the regularities of the Azerbaijani language, the frequency of letters and the activity of the fingers" and placed frequent letters in the centre of the keyboard (Milli.az, 2013). Abbasov et al. (2009) describe the method. They estimated single-letter, letter-pair and letter-triple frequencies from texts of about 400,000 letters and built a base model in which "the consonant letters are always settled around vowel letters". They then grouped the letters into 14 clusters with similar frequency distributions (Kolmogorov–Smirnov test) and obtained about 500 variants by exchanging letters at cluster borders. Each variant was evaluated by simulated typing of a 120,000-letter text against two objectives: a typing time *T* = Σ *v_i m_i* based on measured finger speeds, and the number *K*₂ + *K*₃ of two and three consecutive presses with the same finger. The design therefore did consider same-finger sequences, but only as a criterion for choosing among variants of the base model. The published layout (Fig 1 of their paper) has the same letter positions as the Windows layout. The original design also splits the space bar into three parts, with the outer parts typing the frequent suffixes *lər* and *lar*; Windows does not implement these keys. The authors reported a gain of about 14.5% in typing time over QWERTY. The name PÜŞUD comes from the first five keys of the top letter row, in the same way as QWERTY. Q. Əfəndiyev is the G. Afandiyev of Abbasov et al. (2009) and of Hajiyev & Afandiyev (2009), where his name is given as Gorkhmaz Javanshir ogly Afandiyev. To our knowledge, no independent evaluation of PÜŞUD on a large corpus has been published.

### Corpora

Table 1 lists the three corpora.

**Table 1.** Corpora. Letters and within-word bigrams are counted after deduplication and preparation (see below). The swaps and their number are chosen on books; comments and Wikipedia are held out (see the selection history in *Optimisation, minimal-change layouts and the Pareto front*).

| Corpus | Source | Licence | Units | Letters | Within-word bigrams |
|---|---|---|---|---|---|
| Books | Zeynalov (2021), spell-checker corpus, 47 books in 6 domains | GPL-3.0 | 172,286 sentences | 8,224,363 | 6,894,837 |
| Comments | Aykaç (2025), sentiment-labelled social-media and e-commerce comments | MIT | 55,662 comments | 3,894,408 | 3,232,280 |
| Wikipedia | Wikimedia Foundation (2023), Azerbaijani Wikipedia, 2023-11-01 dump | CC BY-SA 4.0 | 3,357 articles | 10,000,730 | 8,484,458 |

**Provenance.** Every download is pinned to a fixed commit or revision and verified by its SHA-256 hash (`data_prep.py`). The comment corpus is read directly from the original spreadsheet (Aykaç, 2025); the data set was prepared as part of the sentiment-analysis research reported by Aykaç et al. (2026).

**Duplicates.** Each corpus keeps only the first occurrence of an exactly repeated unit (book sentence, comment, or Wikipedia line). In the book corpus, 22,082 of 194,368 lines (11.4%; 7.7% of characters) were repeats, mostly download watermarks, author names and running page headers; the comments lost 11 lines and Wikipedia 413. All results use the deduplicated corpora. The user-study stimuli were selected earlier from the original files and are unchanged (see *Next step: a user study*).

**Preparation.** Text is lower-cased with Azerbaijani case rules (I → ı, İ → i) and restricted to the 32 letters of the alphabet. Unigrams, bigrams and trigrams are counted **within words** only, because the space bar is pressed with the thumb.

**Wikipedia sample.** We drew articles of at least 1,000 characters, excluding disambiguation pages, in random order (seed 42) until 10 M letters were reached. Reference sections and lines shorter than 40 characters were removed.

**The `ə` share by register.** It differs between registers: 9.93% in books, 8.96% in Wikipedia, and 7.56% in comments. Azerbaijani social-media text often lacks diacritics or uses ASCII approximations (Aykaç et al., 2026), for example *e* for *ə*.

**Train/test separation.** All design decisions (the swaps and the optimised layouts) use the book corpus only. Comments and Wikipedia are held-out test corpora.

### Model-independent statistics

We report the share of keystrokes on each row, on the left hand, and on the little fingers. Over within-word bigrams, we report:

- the **same-finger bigram rate (SFB)**: two different letters typed consecutively by the same finger;
- the **hand-alternation rate**;
- the **row-jump rate**: same-hand top↔bottom movement.

Over within-word trigrams *abc*, we report the statistics common in the layout-design community: the **same-finger skipgram rate (SFS)**, where *a* ≠ *c* are typed by the same finger; **two-key rolls**, where two consecutive letters are typed by one hand with different fingers and the third by the other hand; **trigram alternation**; **one-hand rolls**, where all three letters are typed by one hand with a monotone finger sequence; and **redirects**, where the finger sequence of a one-hand trigram changes direction (`trigram_metrics.py`).

Fingers follow standard touch-typing assignment: columns 4–5 are the left index finger, columns 6–7 the right index finger, and columns 10–12 the right little finger.

**Relearning burden.** Relative to QWERTY-Az, we report the share of keystrokes on relocated letters and split it by the new position: same finger, same hand but another finger, or the other hand. We also report the mean displacement of relocated keystrokes, in key widths on a staggered ANSI keyboard (`learning_burden.py`).

### Cost model A: simplified effort model

In the spirit of Carpalx (Krzywinski, 2005), the cost of layout *L* is

  C_A(L) = Σ_c u_c · b(p_c) + Σ_{c,d} f_{cd} · π(p_c, p_d),

The terms are:

- *u_c* and *f_{cd}* are the unigram and bigram relative frequencies;
- *b(p)* is a per-key base effort: home-row index and middle fingers = 0, top-row little finger up to 4.2 (Appendix A);
- *π* is zero for bigrams typed with different hands. For same-hand bigrams it equals 0.3, plus 3.0 if the two keys use the same finger, plus 1.5 for a top↔bottom row jump.

These weights are not calibrated empirically. We therefore test their influence under *Sensitivity to penalty weights and model uncertainty* and compare it with costs based on typing data under *Cost model B* in the Results and *Cost model C* in the Results.

### Cost model B: hybrid digraph costs

İşeri and Ekşioğlu (2015) measured digraph-tapping rates of seven participants, who pressed each key with its touch-typing finger, for all 241 same-hand key pairs of a 32-key layout. Only these same-hand pairs were measured. They converted the rates to inter-key times and derived the alternating-hand costs from Salthouse (1984). Their key numbering coincides with our 32 positions.

We transcribed their Table 6 (32 × 32 ms) and define

  C_B(L) = Σ_{c,d} f_{cd} · T[p_c, p_d],

which is the mean inter-key time in ms. This is the same quantity as their "penalty score": Turkish Q 170 ms, F 149 ms, and their optimised I-layout 141 ms. Cost B is therefore hybrid: its same-hand cells are measured, but its alternating-hand cells are derived, so it is a model informed by measurements rather than a measurement of typing.

**Transcription checks.**

- The alternating-hand block is additive by construction. An additive fit leaves residuals ≤ 0.58 ms.
- 211 of the 241 same-hand cells agree with the paper's own formula (30000 / tapping rate × 1.016) within 2 ms.
- Ten cells deviate by more than 5 ms. These discrepancies are present in the published tables. We therefore also report a variant B′ in which the same-hand cells are recomputed from their Table 3. All conclusions are identical under B′.

### Cost model C: inter-key times from a large typing dataset

Cost B rests on seven participants. As a third, much larger source we use the 136M Keystrokes dataset (Dhakal et al., 2018), which records every key press of about 168,000 people typing English sentences in an online test. We select the 77,323 participants who type QWERTY with nine or ten fingers on a desktop or laptop keyboard, and take every pair of consecutive key presses within a sentence that both fall on our 32 letter positions, dropping pairs whose second key is followed by a backspace. This gives 30,583,684 key pairs. The cost matrix T_C holds the median inter-key time of each ordered key pair, and C_C(L) is defined like C_B (`dhakal_cost.py`).

**Sparse cells.** English rarely uses some of the positions that carry Azerbaijani letters in QWERTY-Az ([, ], ;, ', comma, period). 369 of the 1,024 cells have fewer than 100 observations. We fill them with a log-linear model fitted to the well-observed cells, with an effect for each first key and each second key, and indicators for the same hand, the same finger, the same key, and same-hand row and column distance. Its median absolute error on the observed cells is 19.9 ms (Spearman ρ = 0.684). We report the share of each layout's bigram mass that falls on filled cells, and we repeat the analysis with four other filling rules: the median of the observed cells, the mean of cells with the same hand, finger and row-distance pattern, and linear predictions from cost A and from cost B. All five rules are frequency-neutral on the filled cells: they ignore that these key pairs are rare in English, where frequent pairs are typed faster (see below). As a further check we fill the sparse cells from the model with the English count term, evaluated at each cell's own count or, more cautiously, at no less than 100 (`results/cost_c_countfill.csv`).

**Frequency of key pairs in English.** In these data, key pairs that are frequent in English are typed faster. When the logarithm of each cell's count is added to the model above, a tenfold higher count multiplies the inter-key time by 0.824 (95% CI [0.809, 0.840]), with the key effects and the geometric covariates held fixed. Klein (2026) likewise found that frequent English letter pairs are typed faster, and controlled for frequency for this reason. Raw C therefore rewards layouts that place frequent Azerbaijani bigrams on key pairs that are frequent in English, such as QWERTY-Az. We therefore report two scenarios, neither of which is a measurement of Azerbaijani typists. **Raw C** uses the observed medians, that is, the timings of English QWERTY typists, including the speed-up they gain on key pairs that are frequent in English. **Frequency-standardised C** predicts every cell from the model with the count term fixed at the median count, so that no key pair is favoured by its frequency in English. The standardisation was added after we saw the raw results; we report both. Neither scenario tells how long relearning takes or how a layout performs after long use; that requires longitudinal data from Azerbaijani typists. As a model-free check, we split the observed cells into ten strata of English frequency, divide each cell's median by the median of its stratum, and average this ratio over the bigrams that fall on observed cells, without any filling.

### Optimisation, minimal-change layouts and the Pareto front

Both costs A and B are quadratic assignment problems over 32! permutations. Cost C is used for evaluation only; we do not optimise layouts for it.

**Upper bounds.** We use simulated annealing (SA) with random pair swaps and linear cooling, followed by 2-opt (pair-swap) local search:

- cost A: 16 runs × 5 M iterations;
- cost B: 8 runs × 1 M iterations.

Half of the runs start from QWERTY-Az and half from random permutations. We verify each result with an independent iterated local search (ILS) from 16 random starts: random 2–5 swaps followed by 2-opt, 3,000 iterations. Optimality cannot be proven, so we call the resulting layouts *best found* ("Best found" in tables and figures); "optimum" in the text is short for the best layout found (see *How good are the optima?*).

**The minimal-change layout.** Greedy search starts from QWERTY-Az and at each step applies the single pair swap that most reduces C_A. We call the layout after *k* swaps QWERTY+k.

**Selection history.** The swap sequence and the stopping point *k* = 6 were both fixed on the book corpus, with cost A and the model-free statistics, before the comment corpus was analysed. The stopping point did not follow a pre-specified rule. The comment and Wikipedia corpora, costs B and C, the best *k*-swap search, the Pareto front and the same-hand alternative were all added after QWERTY+6 had been fixed, and none of them was used to change it. Both held-out corpora are therefore independent of the selection. No criterion in this paper singles out six swaps: cost A keeps falling up to *k* = 12, cost B is lowest at *k* = 11, raw cost C favours QWERTY+3 over QWERTY+6 (Table 6), and per swap the same-finger rate falls most with the first two. Six is a compromise between gain and the number of changed keys. Table 6 compares QWERTY+6 with the other candidates.

**The same-hand alternative.** The same greedy search, restricted to swaps between two keys of the same hand in QWERTY-Az, so that no letter changes hands. We call the layout after six such swaps same-hand +6.

**Best k-swap layouts.** Greedy search need not find the best layout reachable with *k* swaps. We therefore search directly for the lowest-cost layout whose Cayley distance from QWERTY-Az (the minimum number of pair swaps needed to reach it) is at most *k*. A three-cycle such as (f o n) counts as two swaps. For *k* ≤ 3 we enumerate all such layouts exhaustively (17,954,456 permutations). For *k* = 1…12 we run ILS over lists of *k* swaps: 16 runs × 150 iterations, each perturbing two swaps and then improving by single-swap replacement; one run starts from the greedy list. On *k* ≤ 3 the ILS reaches the exhaustive optimum in 16 of 16 runs. Both cost models are searched on the book corpus.

**Pareto front.** Counting swaps is one measure of burden; the share *R*(*L*) of keystrokes on relocated letters is another. For 16 values of λ we minimise C(L) + λ·R(L) by ILS from three starts (QWERTY-Az, QWERTY+6 and the optimum of the same cost), for cost A and for cost B on books (`pareto.py`). The non-dominated points among all layouts found, the greedy and same-hand sequences, PÜŞUD and the optima form the front.

### Independence of the evaluation

The swaps were selected with cost A, which is also one of our evaluation criteria, so an evaluation under cost A alone would be circular. The held-out corpora test generalisation across registers, not across cost models. The model-free statistics are not independent either: same-finger bigrams, hand alternation and row use are the terms of cost A. The independent checks are therefore cost B and cost C, and under both the advantage of QWERTY+6 depends on how much hand alternation saves (see *Cost model B* in the Results and *Cost model C* in the Results). Cost B rests on seven typists in Turkey and cost C on English typists, so neither is a direct measurement of Azerbaijani typing; only the planned user study can provide one (see *Next step: a user study*).

### Uncertainty

We estimate 95% percentile bootstrap confidence intervals (2,000 resamples, seed 42) by resampling text units: sentences, comments, or articles. All layouts are evaluated on the same resample, so differences between layouts are paired. This corpus bootstrap is separate from the resampling used for cost C, in which the observed cells of the cost matrix are resampled 500 times and the filling model is refitted (see *Cost model C* in the Results); those intervals describe the uncertainty of the fitted model, not of the corpora or of typists.

### Software and reproducibility

**Code.** All analyses are written in Python 3.14.5 with NumPy 2.4.4, SciPy 1.17.1, Matplotlib 3.10.9, openpyxl 3.1.5 and PyArrow 24.0.0; statsmodels 0.15.0 is used only to validate the mixed-model code of the user-study analysis (`results/software_versions.csv`). The code, all result files and the small reference files (the Windows and xkb layout definitions) are available at https://github.com/nihatgaribli/azerbaijani-keyboard-layouts and archived at Zenodo (version 0.8; https://doi.org/10.5281/zenodo.24887170 resolves to the latest version). `python run_all.py --prep` downloads the source data, verifies their SHA-256 hashes and, once the two tables behind cost B have been entered (see *Data* below), regenerates every number and figure in this paper; without these tables it skips the scripts that need them and keeps their archived output files; on a 16-core machine the full run takes about 5 h, most of it in simulations for the planned user study, which are not part of this paper's results. All random seeds are fixed. A script compares every number reported in the text and tables with the output files (`tests/check_paper_numbers.py`).

**Data.** The corpora are derived from third-party datasets (licences GPL-3.0, MIT and CC BY-SA 4.0). They are not stored in the repository; `data_prep.py` rebuilds them from the pinned sources, and the result is identical byte for byte. The digraph costs of cost B are transcribed from Tables 3 and 6 of İşeri and Ekşioğlu (2015) and are not redistributed; readers with access to that paper can enter them in the documented format, and the code checks the entered values against a SHA-256 digest of our transcription. The 136M Keystrokes data are free for non-commercial research with attribution (Dhakal et al., 2018); we do not redistribute them, and `data_prep.py` downloads them and verifies their hash.

**Statistical conventions.** Confidence intervals are 95% percentile bootstrap intervals (2,000 resamples; see *Uncertainty*). No hypothesis tests are reported for the corpus comparisons; differences are described by their size and their bootstrap intervals.

### Use of AI tools

The author used Claude (Anthropic), an AI assistant, to help write and debug the analysis code, to edit the text, and to obtain critical feedback on drafts. The research questions, the study design and the interpretation of the results are the author's, and the author checked the code and the text and takes full responsibility for the content. Every number in the paper is produced by the released code and checked automatically against its output files.

## Results

### Main results

#### Where QWERTY-Az loses

Table 2 compares the four main layouts on the book corpus.

**Table 2.** Book corpus (training). Lower is better for SFB, row jumps, and cost. Best found is the best layout found for cost A; for the best layout under cost B see Table 7.

| Metric | QWERTY-Az | PÜŞUD | QWERTY+6 | Best found |
|---|---|---|---|---|
| Home row % | 43.80 | 59.68 | 58.88 | 68.02 |
| Top row % | 35.10 | 25.64 | 28.91 | 18.99 |
| Bottom row % | 21.10 | 14.68 | 12.21 | 12.99 |
| Left hand % | 43.70 | 45.34 | 45.29 | 49.61 |
| Little fingers % | 29.14 | 5.81 | 11.37 | 13.92 |
| Same-finger bigrams % | 7.68 | **14.42** | 4.17 | 1.11 |
| Hand alternation % | 50.26 | 52.30 | 72.79 | 80.15 |
| Row jumps % | 9.39 | 3.32 | 1.66 | 0.55 |
| Cost A | 2.29 | 1.80 | 1.44 | 1.16 |
| Cost B (ms) | 170.4 | 161.6 | 153.8 | 146.8 |

Further metrics on books (`results/layout_metrics_extra.csv`) point the same way. The eight home positions of the fingers carry 31.76% of keystrokes in QWERTY-Az, 44.71% in PÜŞUD, 48.44% in QWERTY+6 and 58.61% in the best-found layout. Lateral stretch bigrams (an index finger on a centre column paired with the middle finger of the same hand, two or more columns apart) fall from 5.30% to 1.34% with QWERTY+6 (PÜŞUD 2.51%). Weighting each same-finger bigram by the distance the finger travels (percentage points × key widths) gives 10.62 for QWERTY-Az, 17.38 for PÜŞUD and 5.35 for QWERTY+6. PÜŞUD concentrates 26.76% of keystrokes on the two centre columns, which need a lateral index-finger movement, against 19.07% for QWERTY+6; typists prefer keys within the eight finger columns to such lateral stretches (Klein, 2026).

QWERTY-Az has a low home-row share, a high little-finger load, frequent row jumps, and alternates hands on only half of the bigrams. The optimised layout shows how much better a layout can be on all of these at once. The remaining sections ask how much of this difference a few swaps recover, at what relearning cost, and how the result compares with PÜŞUD.

#### Six swaps

Greedy search from QWERTY-Az selects, in order: f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i, g↔r, h↔o, f↔ö, g↔t, e↔j, b↔v. The sequence is the same whether the search uses the 600 most frequent bigrams (99.6% of the bigram mass) or all bigrams.

Fig 2 (`fig_kcurve`) shows cost and SFB as a function of *k* on all three corpora:

- **Three swaps beat PÜŞUD.** QWERTY+3 already has a lower cost A than PÜŞUD on books and Wikipedia; on comments, two swaps suffice. Under cost B, three swaps suffice on every corpus.
- **Six swaps close most of the gap.** QWERTY+6 closes 74.6% (books), 70.9% (comments), and 73.1% (Wikipedia) of the cost-A gap between QWERTY-Az and the cost-A optimum. Under cost B it closes 60.1%, 55.9%, and 60.2% of the gap between QWERTY-Az and the cost-B optimum.
- **Returns diminish gradually, without a sharp knee.** Twelve swaps close 89.0% (books; `results/kcurve.csv`).
- **Under cost B, more swaps can hurt.** Cost B is lowest at *k* = 11 on every corpus; the twelfth swap raises it again, and QWERTY+12 is worse than QWERTY+10 on every corpus.
- **SFB does not fall monotonically.** The third swap (j↔ə) moves *ə* to the right index finger. This temporarily raises SFB from 4.36% to 7.80%, while the cost still falls through better rows and alternation.

**Which bigrams change.** QWERTY+6 removes 62 same-finger bigram types, accounting for 5.72% of the text (most frequent: *ki, un, aq, qa, ik, nu*). It creates 60 new ones, accounting for 2.21% (*ha, ah, fə, fi*). The net reduction of 3.51 percentage points equals the drop in SFB from 7.68% to 4.17%.

**Vowels on one hand.** After the six swaps, all nine vowels (a, e, ə, ı, i, o, ö, u, ü) are typed by the right hand. This is the principle behind the Dvorak layout (Dvorak et al., 1936) and the Turkish F layout, as described by Yılmaz and Çiçek (2016), which place the vowels on the left hand. Because Azerbaijani words alternate consonants and vowels, the greedy search rediscovers it: hand alternation rises from 50.26% to 72.79% (books).

#### How good is the greedy sequence?

Table 3 compares the greedy layouts with the best *k*-swap layouts (see *Optimisation, minimal-change layouts and the Pareto front*; `results/kswap_optimal.csv`).

**Table 3.** Greedy versus best *k*-swap layouts on books. "Share" is the greedy gain over QWERTY-Az as a percentage of the best gain.

| *k* | Greedy C_A | Best C_A | Share | Greedy C_B (ms) | Best C_B (ms) | Share |
|---|---|---|---|---|---|---|
| 1 | 2.0284 | 2.0284 | 100.0% | 162.82 | 162.82 | 100.0% |
| 2 | 1.8275 | 1.8275 | 100.0% | 158.29 | 158.29 | 100.0% |
| 3 | 1.6933 | 1.6933 | 100.0% | 155.90 | 155.36 | 96.4% |
| 4 | 1.5963 | 1.5963 | 100.0% | 153.67 | 152.92 | 95.7% |
| 5 | 1.5184 | 1.5080 | 98.7% | 151.47 | 150.63 | 95.8% |
| 6 | 1.4446 | 1.4306 | 98.4% | 150.26 | 149.41 | 96.0% |
| 7 | 1.3918 | 1.3778 | 98.5% | 149.11 | 148.27 | 96.2% |
| 8 | 1.3507 | 1.3408 | 99.0% | 148.38 | 147.63 | 96.7% |
| 9 | 1.3261 | 1.3151 | 98.9% | 147.93 | 146.97 | 95.9% |
| 10 | 1.3079 | 1.2838 | 97.6% | 147.57 | 146.58 | 95.9% |
| 11 | 1.2940 | 1.2532 | 96.1% | 147.18 | 146.02 | 95.2% |
| 12 | 1.2802 | 1.2318 | 95.4% | 146.85 | 145.23 | 93.6% |

*Rows k ≤ 3 are exact optima; larger k are best found. The C_B columns compare greedy search under cost B with the best k-swap layout under cost B; they do not refer to QWERTY+6.*

- **Greedy is optimal for small k.** Under cost A, the greedy layouts are the exact optima for *k* ≤ 3, and no better four-swap layout was found (16 of 16 runs). In particular, QWERTY+3, which already beats PÜŞUD, cannot be improved with three swaps.
- **The loss at k = 6 is small.** The best six-swap layout found (f↔n, a↔k, e↔m, h↔ə, i↔j, y↔ü; 15 of 16 runs) has cost A 1.4306 against 1.4446 for QWERTY+6. Greedy thus attains 98.4% of the attainable six-swap gain. Across *k* = 1…12, the greedy share is at least 95.4% under cost A and 93.6% under cost B. For *k* ≥ 4 the best layouts are best found rather than proven optima, so these shares are upper bounds on the share of the true optimum's gain, and for *k* ≥ 10 the best layout was reached in only 1–4 of 16 runs (`results/kswap_optimal.csv`). On the held-out corpora, QWERTY+6 attains 90.7% (comments) and 95.8% (Wikipedia) of the cost-A gain of the best six-swap layout chosen on books (`results/gap_closed_all.csv`).
- **Same letters, different pairing.** The best six-swap layout moves exactly the same 12 letters as QWERTY+6, paired differently. On books its cost B is practically the same (153.86 ms against 153.82 ms for QWERTY+6), and it has a lower SFB (3.52% vs 4.17%), but more row jumps (1.79% vs 1.66%). On comments and Wikipedia its cost B is 0.5–1.2 ms lower (`results/kswap_best6.csv`).
- **The best layouts are not nested.** The best five-swap layout keeps j↔ə; the best six-swap layout drops it and adds h↔ə and i↔j. A typist moving from the best three-swap to the best six-swap layout would have to undo a swap already learned. Greedy layouts are nested by construction, so QWERTY+3 → QWERTY+6 is a staged transition in which every learned swap is kept.

We therefore keep QWERTY+6 as the main simulation candidate. Under cost A its loss against the best six-swap layout is about 1% on books but 5.2% (comments) and 2.5% (Wikipedia) on the held-out corpora; under cost B the two are tied on books, and the best six-swap layout is 0.49–1.18 ms better on the held-out corpora. QWERTY+6 allows a staged transition, whose benefit is untested (see *Relearning burden*).

#### Comparison with the national standard

**What PÜŞUD achieves.** PÜŞUD meets its design goal. It raises the home-row share from 44% to 60% and almost removes little-finger load (5.81%).

**What it costs.** It also nearly doubles the same-finger rate, to 14.42% against 7.68% for QWERTY-Az. The largest contributors are *ar* (1.82% of all bigrams), *ən* (1.42%), *da* (1.35%), *mə* (1.15%), *ra* (0.89%), and *rd* (0.70%).

**The cause.** Fig 3 (`fig_finger_load`) shows the mechanism. In PÜŞUD the left index finger types 30.2% of all letters and the right index finger 28.0%. In QWERTY-Az these shares are 15.5% and 18.0%. The load on one finger is not the whole explanation: in QWERTY+6 the right index finger types 26.7% of letters, nearly as much as in PÜŞUD, yet its same-finger rate is 4.17%. The two index fingers together, however, carry 49.0% of letters in QWERTY+6 against 58.2% in PÜŞUD. The comparison below separates the loads from the placement of individual letters.

**Loads or placement?** 85.6% of PÜŞUD's same-finger bigrams pair a vowel with a consonant (books; 87.4% on comments, 85.2% on Wikipedia), as frequent pairs such as *a* and *r* or *ə* and *n* share an index finger. To separate the loads from the placement of letters, we sampled random layouts whose loads on each of the eight fingers and three rows lie within ±1 percentage point of a given layout's, by a Markov chain over pair swaps (books; 4,000 samples from 8 chains, 4 started from the layout and 4 from the lowest-rate layout found; `results/matched_loads.csv`). With PÜŞUD's loads, the median same-finger rate is 17.62% (95% range 15.44–19.92%; chain medians 17.46–17.86%), and PÜŞUD's 14.42% is lower than 99.65% of them. With the loads of QWERTY-Az and QWERTY+6 the medians are 7.49% and 8.76%. Comparing like with like, PÜŞUD's loads raise the typical same-finger rate by about 10.1 points (17.62% against 7.49%), more than its whole excess over QWERTY-Az (14.42% against 7.68%). Its letter placement recovers part of this: PÜŞUD lies 3.2 points below the median for its loads, whereas QWERTY-Az lies at the median for its own (44.57% of its matched layouts have a higher rate). The vowel–consonant share of the random layouts with PÜŞUD's loads is 89.30% (84.20–93.67%), so PÜŞUD's 85.6% is typical. The lowest rates found by simulated annealing are best-found heuristic results, not proven lower bounds, and they depend on how closely the loads are matched (`results/matched_tolerance.csv`): 11.15% within ±1 point (3 of 8 runs) and 12.97% within ±0.5 points, but 2.00% within ±2 points, where the median is 15.14% and PÜŞUD is lower than 62.2% of the random layouts; under the loads of QWERTY-Az and QWERTY+6, layouts with 0.80% and 0.94% were found. PÜŞUD's loads therefore make a high same-finger rate typical but not inevitable. The vowel–consonant pattern reflects Azerbaijani text rather than the base-model rule. Such loads are what one would expect from placing frequent letters in the centre of the keyboard, as the designers intended.

**The reported gain.** With cost B we estimate PÜŞUD's gain over QWERTY-Az at 5.2% (161.6 against 170.4 ms), against the 14.5% that its designers reported over QWERTY. The two numbers are not directly comparable: Abbasov et al. (2009) do not specify which QWERTY variant they compared with, and they used their own finger-speed model and a 120,000-letter text, whereas we use the İşeri–Ekşioğlu costs and QWERTY-Az on our corpora.

**The *lər*/*lar* keys.** Windows omits the two suffix keys of the original design. We model them by typing every *lər* or *lar* inside a word with one thumb press, which removes these letters and the bigrams around them from the statistics (`pusud_original.py`). The keys cover 4.40% of letters on books. PÜŞUD's same-finger rate barely changes (14.42% → 14.20%). Its costs (1.832 and 162.0 ms) stay above those of QWERTY+6 without the keys (1.445 and 153.8 ms), and the same holds on all three corpora. Giving the keys to every layout leaves the ranking unchanged. This model does not credit the keystrokes saved by typing three letters with one press.

**Effect on cost.** Despite the same-finger penalty, PÜŞUD has a lower cost than QWERTY-Az under costs A and B. Its row and finger gains outweigh the penalty. QWERTY+6 obtains a similar home-row share (58.88%) without the penalty. PÜŞUD keeps two advantages over QWERTY+6: a slightly higher home-row share and about half the little-finger load (5.81% against 11.37%).

**Finger loads.** QWERTY+6 cuts the little-finger load of QWERTY-Az from 29.14% to 11.37% of keystrokes (books), but raises the load on its busiest finger, the right index finger, from 17.98% to 26.72%. PÜŞUD's busiest finger, the left index finger, carries 30.20%, and that of the same-hand alternative, the right middle finger, 21.82% (`results/ergonomics.csv`; similar on the other corpora). The keys at the right edge that require a stretch of the right little finger ([, ] and ') carry 11.35% of keystrokes in QWERTY-Az, almost all of it *ə*, against 1.45% in QWERTY+6 and 1.49% in PÜŞUD. These are shares of keystrokes, not measures of strain: our data do not show how such shifts of load affect fatigue or discomfort.

#### Trigram statistics

Table 4 reports the trigram statistics on books.

**Table 4.** Trigram statistics, books (% of within-word trigrams).

| Layout | SFS | SFS without SFB | Two-key rolls | Trigram alternation | One-hand rolls | Redirects |
|---|---|---|---|---|---|---|
| QWERTY-Az | 8.70 | 8.29 | 40.70 | 25.76 | 3.20 | 14.90 |
| PÜŞUD | 12.07 | 9.64 | 30.11 | 28.83 | 3.41 | 10.35 |
| QWERTY+6 | 15.29 | 15.13 | 32.16 | 51.30 | 0.94 | 5.36 |
| Same-hand +6 | 12.68 | 12.57 | 43.70 | 25.76 | 4.75 | 16.55 |
| Best found | 6.90 | 6.89 | 30.99 | 61.09 | 0.09 | 2.91 |

- **QWERTY+6 trades same-finger bigrams for skipgrams.** Its SFS rate (15.29%) is the highest of all layouts, against 8.70% for QWERTY-Az and 12.07% for PÜŞUD. The same pattern holds on comments and Wikipedia (`results/trigram_metrics.csv`). A skipgram leaves one keystroke of time for the finger to move, so in the layout-design community it is usually considered less costly than a same-finger bigram.
- **Measured skipgram time.** In the cost-C data we measured the interval from *a* to *c* in 21,248,220 key triples *a x c*. Same-finger skipgrams are not slower than others: their median is 286 ms, against 303 ms for other skipgrams, and with key effects and geometry held fixed the same-finger factor is 0.962 (0.979 with the frequency term). These are point estimates from English typing data, for which we did not estimate uncertainty; they show no time penalty for same-finger skipgrams, but a small penalty cannot be excluded, and effects on comfort or strain are not captured.
- **Why its skipgrams are cheap.** In QWERTY+6, 86.08% of same-finger skipgrams have their middle letter on the other hand (QWERTY-Az 52.68%, PÜŞUD 56.36%), so the finger can move while the other hand types. In the cost-C data, a middle key on the other hand speeds up any skipgram: with key effects and geometry held fixed, its factor is 0.928. The same-finger factor stays close to 1 once the middle hand is controlled: 0.968 with the middle hand as a covariate, 0.987 among skipgrams whose middle key is on the other hand, and 0.947 among those on the same hand. In these point estimates, the speed of QWERTY+6's skipgrams comes from the alternating middle letter, and the shared finger adds little or no time.
- **Where its skipgrams come from.** QWERTY+6 puts five vowels, *e*, *i*, *u*, *ü* and *ə*, and the consonant *f* on the right index finger. Azerbaijani vowel harmony makes front-vowel sequences such as *ə…i* and *i…ə* frequent in suffixes, so 45.57% of its same-finger skipgrams are vowel–consonant–vowel sequences (*əri, ilə, əsi, əli, əni, edi*), against 2.29% for QWERTY-Az and 11.12% for PÜŞUD; the right index finger carries 46.54% of them (`results/sfs_top_trigrams.csv`, `results/sfs_summary.csv`).
- **Fewer redirects.** QWERTY+6 cuts redirects from 14.90% to 5.36%, because more trigrams alternate hands (51.30% against 25.76%).
- **Fewer same-hand rolls.** QWERTY+6 roughly halves same-hand bigrams typed with neighbouring fingers in an inward or outward sequence: inward rolls fall from 20.12% to 10.76% and outward rolls from 20.94% to 11.29% (books; `results/layout_metrics_extra.csv`). None of our cost models values rolls separately: cost A charges every same-hand bigram the same penalty and cost B is symmetric, so this trade is priced only through the alternation benefit discussed under *Cost model B* in the Results.
- **A conservative scenario.** Ignoring this evidence, when cost A is extended by a skipgram penalty w · 3.0 per skipgram (counting skipgrams that are not also same-finger bigrams), QWERTY+6 stays below PÜŞUD for w = 0.25, 0.5 and 1.0 on every corpus; with w = 1, a skipgram costs as much as a same-finger bigram.

### Relearning burden

Twenty of the 32 letter keys keep their position in QWERTY+6. The 12 moved letters, however, include the three most frequent ones (*a*, *ə*, *i*) and account for 52.16% of keystrokes on books (51.34% on comments, 52.15% on Wikipedia; `results/moved_letters.csv`). For PÜŞUD the share is 95.88%. How far the letters move matters as well (Table 5).

**Table 5.** Relearning burden relative to QWERTY-Az and performance, books. Burden columns are percentages of all keystrokes; displacement is the mean over relocated keystrokes, in key widths.

| Layout | Relocated letters | Relocated % | Same finger % | Same hand % | Other hand % | Displacement | SFB % | Alternation % | Cost A | Cost B (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| QWERTY+6 | 12 | 52.16 | 0.00 | 20.63 | 31.53 | 4.24 | 4.17 | 72.79 | 1.4446 | 153.82 |
| Same-hand +6 | 12 | 49.99 | 19.20 | 30.79 | 0.00 | 1.93 | 3.50 | 50.26 | 1.5274 | 159.34 |
| PÜŞUD | 30 | 95.88 | 22.21 | 52.26 | 21.41 | 2.89 | 14.42 | 52.30 | 1.8009 | 161.56 |
| Best found | 31 | 93.82 | 11.48 | 28.56 | 53.79 | 4.19 | 1.11 | 80.15 | 1.1551 | 146.80 |

*"Same hand" means the same hand but another finger.*

- **QWERTY+6 moves letters far.** Four of its six swaps (f↔n, a↔k, m↔ü, e↔y) exchange letters between the hands, so 31.53% of keystrokes move to the other hand, with a mean displacement of 4.24 keys. Much of its gain comes from this: hand alternation rises from 50.26% to 72.79%.
- **Swaps are not the cheapest burden.** Fig 4 (`fig_tradeoff`) plots cost against the share of relocated keystrokes, with the Pareto front. Measured by that share, QWERTY+6 lies off the front: a layout optimised for the trade-off reaches cost A 1.3457 with 49.75% of keystrokes relocated, against 1.4446 for QWERTY+6, and cost B 147.58 ms with 45.80% relocated, against 153.82 ms. The front layouts achieve this by moving more letters (17 and 13) that are individually rarer. Which measure of burden matters more, the number of moved letters or the share of keystrokes they carry, cannot be decided in simulation; the planned user study tests only QWERTY+6, so answering it requires a study that compares layouts with different burden profiles. Under the swap count, QWERTY+6 is close to the best (see *How good is the greedy sequence?*).
- **Is the front comparison fair?** The front layouts were optimised on books for the cost they are plotted against, whereas QWERTY+6 was selected with cost A. We therefore evaluate both front points on all corpora and under every cost model (`results/pareto_eval.csv`). The cost-A front point reaches its layout with 15 swaps rather than six. It is also better than QWERTY+6 under cost B (1.2–2.3 ms) and raw cost C (4.9–6.6 ms) on every corpus, but slightly worse under frequency-standardised C (0.3–1.3 ms). The cost-B front point (13 letters, 12 swaps) is worse than QWERTY+6 under cost A and under frequency-standardised C on every corpus, and so is the greedy six-swap layout chosen with cost B under cost A: their advantage is specific to cost B.
- **The choice depends on the measure of change.** The cost-A front layout is better than QWERTY+6 under costs A and B and raw C on every corpus, and slightly worse only under frequency-standardised C. It relocates fewer keystrokes (49.75% against 52.16% on books) but needs 15 swaps and 17 moved letters instead of 6 and 12, which means more keys to relabel and to keep apart from QWERTY-Az, and it cannot be reached in nested stages. Neither layout is better on every measure of change. We keep QWERTY+6 as the main simulation candidate because it changes the fewest keys for its gain, and report the front layout as the alternative that a user study comparing burden profiles should include.
- **The same-hand alternative.** Restricting the greedy search to same-hand swaps gives j↔n, k↔ə, f↔r, a↔d, u↔ç, g↔t. No letter changes hands, the mean displacement is 1.93 keys, and 19.20% of keystrokes stay on the same finger. It has a lower same-finger rate than QWERTY+6 (3.50% against 4.17%) and a home-row share of 59.76%, but hand alternation cannot change (50.26%) and the little fingers keep 16.71% of the load. Under cost A and cost B as transcribed it gains less: same-hand +6 reaches cost A 1.5274 and cost B 159.34 ms, against 1.4446 and 153.82 ms for QWERTY+6. On the held-out corpora it has cost A 1.6102 (comments) and 1.5064 (Wikipedia), and cost B 160.43 and 159.12 ms.

**All candidates side by side.** Table 6 lists the candidates by the amount of change and under every cost model (books; `results/candidates.csv` gives all three corpora). Only QWERTY+6 and its prefixes QWERTY+2 and QWERTY+3 belong to the early selection (see the selection history in *Optimisation, minimal-change layouts and the Pareto front*); the other candidates were defined later.

**Table 6.** Candidate layouts on books: amount of change and performance under every cost model. Swaps are the Cayley distance from QWERTY-Az; relocated % is the share of keystrokes on letters that leave their QWERTY-Az key. Lower is better in every numeric column. National letters only: the best of the 5,040 arrangements of the seven national letters (ə, ı, ö, ü, ğ, ç, ş) on their own QWERTY-Az keys under cost A, with all 25 letters shared with English in place. Defined: early = part of the early selection (QWERTY+2 and QWERTY+3 are prefixes of QWERTY+6); later = defined after QWERTY+6 had been fixed.

| Layout | Swaps | Letters moved | Relocated % | SFB % | Cost A | Cost B (ms) | Raw C (ms) | Standardised C (ms) | Defined |
|---|---|---|---|---|---|---|---|---|---|
| QWERTY+2 | 2 | 4 | 20.39 | 4.36 | 1.8275 | 163.49 | 192.51 | 199.32 | early |
| QWERTY+3 | 3 | 6 | 30.36 | 7.80 | 1.6933 | 157.72 | 181.86 | 186.84 | early |
| QWERTY+6 | 6 | 12 | 52.16 | 4.17 | 1.4446 | 153.82 | 185.14 | 179.28 | early |
| Same-hand +6 | 6 | 12 | 49.99 | 3.50 | 1.5274 | 159.34 | 191.05 | 190.21 | later |
| Pareto front (cost A) | 15 | 17 | 49.75 | 1.50 | 1.3457 | 152.25 | 178.51 | 179.59 | later |
| National letters only | 4 | 5 | 18.21 | 6.84 | 2.1920 | 167.03 | 180.03 | 194.36 | later |
| PÜŞUD | 25 | 30 | 95.88 | 14.42 | 1.8009 | 161.56 | 182.90 | 187.58 | reference |

- **Two swaps give most of the same-finger reduction.** QWERTY+2 (f↔n, a↔k) moves 4 letters carrying 20.39% of keystrokes and lowers SFB from 7.68% to 4.36%, almost as far as QWERTY+6. It is, however, behind PÜŞUD under cost B and both versions of cost C on every corpus, and under cost A on books and Wikipedia. The same-finger rate alone would favour stopping at two swaps; the costs, which also count rows, fingers and alternation, do not.
- **The smallest change.** Rearranging only the national letters moves 5 letters carrying 18.21% of keystrokes and leaves every letter shared with English in place. It lowers cost A from 2.29 to 2.19 and cost B from 170.4 to 167.0 ms, and under raw C it is ahead of QWERTY+6 and PÜŞUD on every corpus, but it keeps 6.84% same-finger bigrams and is behind PÜŞUD under cost B and frequency-standardised C.
- **QWERTY+3 as a more conservative candidate.** QWERTY+3 moves 6 letters carrying 30.36% of keystrokes. On every corpus its modelled cost is lower than PÜŞUD's under costs A and B and both versions of cost C (Table 6), except under a frequency-consistent fill of raw C on books, but it does not reduce the same-finger rate (7.80% against 7.68% for QWERTY-Az): its gain comes from rows and hand alternation. Under cost B the last three swaps of QWERTY+6 pay off only if hand alternation is clearly faster than one-hand typing (Table 8): with a 5 ms benefit QWERTY+3 is within 0.59 ms of QWERTY+6 on every corpus, and with no benefit it is ahead on every corpus. Under raw C it is ahead of QWERTY+6 on every corpus. QWERTY+3 is therefore at least as robust a candidate as QWERTY+6; the last three swaps buy the reduction in same-finger bigrams, whose time value depends on the cost model.
- **A staged transition.** If adoption is staged through QWERTY+3, the second stage can leave the six letters of the first stage in place. The first stage would raise the same-finger rate slightly (7.80% against 7.68% for QWERTY-Az) while lowering costs A and B. We enumerated every continuation of QWERTY+3 with up to three further swaps among the other 26 letters (4,909,125 layouts; `results/continuations.csv`). Under cost A, the best three-swap continuation moves the same six letters as QWERTY+6 (e, h, i, m, y, ü), paired differently, and reaches 1.4347 against 1.4446; QWERTY+6 attains 96.2% of its gain over QWERTY+3. Under cost B, the best continuation moves other letters (e, i, l, ü, ş) and reaches 150.99 ms against 153.82 ms, so QWERTY+6 attains only 58.0% of the gain available under that cost.

PÜŞUD relocates almost all keystrokes and lies furthest from the front under both costs.

**Conflict with English QWERTY.** Many Azerbaijani typists also type English. The 25 letters that the Azerbaijani alphabet shares with English keep their US QWERTY positions on the base layer of QWERTY-Az; the remaining letter key, W, carries ü, because Azerbaijani has no w (`results/us_qwerty.csv`). The two layouts therefore share one motor map for these letters. QWERTY+6 moves 10 of them (a, e, f, h, i, j, k, m, n, y), which carry 40.31% of keystrokes on books; PÜŞUD moves 24 (78.17%) and the best-found layout 24 (74.20%) (`results/layout_metrics_extra.csv`). A bilingual typist would therefore have to keep two maps apart for these letters, a cost the simulation does not capture and the planned study does not measure.

### Robustness

#### Cost model B: hybrid digraph costs

Table 7 reports the mean inter-key time under cost B on all three corpora.

**Table 7.** Modelled mean inter-key time (ms) under the hybrid digraph costs of İşeri and Ekşioğlu (2015): same-hand cells measured, alternating-hand cells derived. The Best found (cost B) row is the best layout found for this cost on books.

| Layout | Books | Comments | Wikipedia |
|---|---|---|---|
| QWERTY-Az | 170.4 | 170.0 | 169.6 |
| PÜŞUD | 161.6 | 162.5 | 162.1 |
| QWERTY+6 | 153.8 | 155.4 | 154.0 |
| Best found (cost A) | 146.8 | 148.0 | 147.6 |
| Best found (cost B) | 142.8 | 143.9 | 143.7 |

**Ranking and effect size.** The ranking is identical in every corpus and under the B′ variant. In this model, QWERTY+6 is 7.1–8.1 ms faster per within-word bigram than PÜŞUD, i.e. 4.4–5.0% of PÜŞUD's modelled mean inter-key time. The paired 95% CIs are narrow (books: −7.75 ms [−7.78, −7.71]), but they cover corpus sampling only; model uncertainty is examined below and under *Sensitivity to penalty weights and model uncertainty*.

**Where the margin comes from.** In Table 6 of İşeri and Ekşioğlu (2015), only the same-hand cells were measured; the alternation cells were derived from Salthouse (1984). We split PÜŞUD − QWERTY+6 into the two cell types (`results/cost_b_alternation.csv`). On books, the measured same-hand cells contribute +37.5 ms and the derived alternation cells −29.8 ms, because QWERTY+6 has 20.5 percentage points more bigram mass on alternation cells. If every alternation cell is shifted by the same amount, the margin vanishes at a shift of 37.8 ms (books), 32.3 ms (comments) or 43.2 ms (Wikipedia), or when every alternation cell is scaled by 1.21–1.30. This break-even refers to that uniform-shift scenario only. The size of the alternation benefit is the weakest part of cost B: in the 136M Keystrokes data, bigrams typed with alternating hands were about 5–20 ms faster than one-hand bigrams for fast, trained and untrained typists, against 30–60 ms in typewriting studies, the kind of data from which the alternation cells were derived, and for slow typists alternation was 20–28 ms slower (Dhakal et al., 2018). We therefore shifted all alternation cells so that the mean alternation cell differs from the mean same-hand cell by these amounts; in cost B as transcribed it is 33.8 ms faster (`results/cost_b_scenarios.csv`). With an alternation benefit of 20 ms or 5 ms, QWERTY+6 stays ahead of PÜŞUD by 4.04–5.49 ms and 0.75–2.68 ms. With the slow typists' penalty of 20 ms or 28 ms, PÜŞUD is ahead by 1.99–4.73 ms and 3.49–6.48 ms. Solving for the break-even, PÜŞUD and QWERTY+6 tie when alternation is 4.0 ms slower than one-hand typing on books, 9.3 ms slower on Wikipedia, and 1.6 ms faster on comments. The cost-B verdict therefore holds as long as hand alternation saves at least about 2 ms, and reverses for typists who gain nothing from it. The same scenarios change the comparison with the same-hand alternative, which keeps the alternation rate of QWERTY-Az: with an alternation benefit of 20 ms QWERTY+6 is ahead of it by 1.86–2.41 ms, but with 5 ms same-hand +6 is ahead by 0.97–1.57 ms, and the two tie at a benefit of 9.3–11.9 ms. Same-hand +6 stays ahead of PÜŞUD in every scenario (by 2.18–4.56 ms). Slow typists in that study also used fewer fingers and relied more on visual search (Dhakal et al., 2018); our analysis assumes touch typing. Table 8 gives the modelled costs under these scenarios on books (`results/cost_b_scenarios_layouts.csv`). The gain of QWERTY+6 over QWERTY-Az falls from 16.6 ms as transcribed to 10.1 ms with a 5 ms alternation benefit and 4.5 ms with a 20 ms penalty.

**Table 8.** Modelled mean inter-key time (ms) on books under cost B with all alternation cells shifted so that the mean alternation cell differs from the mean same-hand cell by the stated amount.

| Scenario | QWERTY-Az | PÜŞUD | QWERTY+3 | QWERTY+6 | Same-hand +6 |
|---|---|---|---|---|---|
| As transcribed (−33.8 ms) | 170.44 | 161.56 | 157.72 | 153.82 | 159.34 |
| Alternation 20 ms faster | 177.40 | 168.80 | 166.04 | 163.89 | 166.30 |
| Alternation 5 ms faster | 184.94 | 176.65 | 175.05 | 174.81 | 173.83 |
| No difference | 187.45 | 179.26 | 178.05 | 178.45 | 176.35 |
| Alternation 20 ms slower | 197.50 | 189.72 | 190.07 | 193.00 | 186.40 |
| Alternation 28 ms slower | 201.52 | 193.91 | 194.88 | 198.83 | 190.42 |

**Agreement between the two optima.** The layout optimised for cost A ranks second under cost B. The layout optimised for cost B scores 1.296 under cost A (books), between the cost-A optimum (1.155) and QWERTY+6 (1.445). The two cost models therefore agree on the layouts compared here. Across random layouts, however, the agreement is only moderate (see *Sensitivity to penalty weights and model uncertainty*).

**Robustness of the choice of swaps.** Greedy search under cost B picks a different set of six swaps: a↔l, k↔ə, f↔r, ü↔ş, j↔k, e↔ğ. That layout is better under cost B (150.3 ms on books). Under cost A, however, it scores 1.779 / 1.887 / 1.804 against PÜŞUD's 1.801 / 1.914 / 1.779, so it loses to PÜŞUD on Wikipedia. QWERTY+6, by contrast, has a lower cost than PÜŞUD under costs A and B as transcribed on all corpora. So do the best six-swap layouts found for either cost model (see *How good is the greedy sequence?*), so this robustness is not unique to QWERTY+6; it is the greedy choice under cost B that is fragile.

#### Cost model C: inter-key times of English typists

Table 9 reports cost C (see *Cost model C* in Materials and methods).

**Table 9.** Mean inter-key time (ms) under cost C: raw medians and frequency-standardised.

| Layout | Raw, books | Raw, comments | Raw, Wikipedia | Standardised, books | Standardised, comments | Standardised, Wikipedia |
|---|---|---|---|---|---|---|
| QWERTY-Az | 190.86 | 185.10 | 185.60 | 205.75 | 202.75 | 203.87 |
| PÜŞUD | 182.90 | 184.69 | 182.08 | 187.58 | 187.71 | 187.17 |
| QWERTY+6 | 185.14 | 184.09 | 182.62 | 179.28 | 178.69 | 179.25 |
| Same-hand +6 | 191.05 | 188.90 | 190.43 | 190.21 | 191.47 | 190.20 |
| Best found (cost A) | 174.37 | 174.41 | 174.12 | 177.15 | 177.58 | 177.86 |
| Best found (cost B) | 174.05 | 174.00 | 174.98 | 176.68 | 176.85 | 177.00 |

- **Raw C: the comparison depends on how sparse cells are filled.** With the frequency-neutral fill, PÜŞUD is ahead on books and Wikipedia and QWERTY+6 on comments; the differences are within 2.24 ms, and QWERTY+6 is ahead of QWERTY-Az on every corpus. With fills consistent with English pair frequency, QWERTY+6 is behind PÜŞUD on every corpus (by 3.50–8.44 ms with each cell's own count, 0.78–4.55 ms with counts of at least 100) and also behind QWERTY-Az (5.17–9.43 and 1.41–5.77 ms). Both optimised layouts are clearly best under every fill.
- **Filled cells matter.** The filling model's median error on observed cells (19.9 ms) is larger than every difference between QWERTY+6 and PÜŞUD under raw C. Filled cells carry 28.22% of QWERTY+6's bigram mass on books, against 21.14% for PÜŞUD and 13.19% for QWERTY-Az. Under the four other frequency-neutral filling rules, QWERTY+6 is ahead of PÜŞUD on every corpus; over all five rules and three corpora it is ahead in 13 of 15 cases, with differences between −2.24 and 3.38 ms (`results/cost_c.csv`).
- **The model-free check agrees with raw C.** In the stratified comparison, PÜŞUD is ahead on books and Wikipedia and QWERTY+6 on comments. This check covers only the bigrams on observed cells: 71.78–76.07% of QWERTY+6's mass and 78.85–81.50% of PÜŞUD's.
- **Frequency-standardised C reproduces the ranking of costs A and B** on every corpus: Best found < QWERTY+6 < PÜŞUD < QWERTY-Az. QWERTY+6 is 7.9–9.0 ms faster than PÜŞUD in this scenario, which was added post hoc and is exploratory.
- **The same-hand alternative does not beat PÜŞUD under cost C.** It is behind PÜŞUD under raw C and under frequency-standardised C on every corpus.
- **Agreement with the other models is weak.** Over random layouts on books, raw C correlates with cost A at ρ = 0.28–0.49 and with cost B at ρ = 0.47–0.53 (`results/cost_c_agreement.csv`).

**Further checks of cost C (exploratory, `results/cost_c_extra.csv`).** These checks were added after a review of the results and are reported as exploratory.

- **Fill threshold.** The near-tie under raw C depends on the threshold below which cells are filled by the model. With *n*_min = 50 or 100, PÜŞUD − QWERTY+6 ranges from −2.25 to 1.26 ms; with *n*_min = 500, raw C also favours QWERTY+6 over PÜŞUD by 5.99–8.08 ms, but QWERTY-Az is then ahead of QWERTY+6 on comments (by 1.92 ms) and Wikipedia (by 0.47 ms).
- **Frequency correction on observed cells.** Applying the frequency correction to the observed medians instead of replacing them by the model keeps QWERTY+6 ahead on every corpus and threshold, but with a smaller margin (1.55–9.23 ms).
- **Key frequency.** Replacing the key effects of the model by row and finger effects plus the log frequency of each key in the dataset, held at its median for prediction so that keys English typists press often are not favoured, leaves QWERTY+6 ahead by 8.05–10.50 ms.
- **Uncertainty of the fitted model.** Resampling the observed cells with replacement and refitting the model 500 times gives 95% intervals for PÜŞUD − QWERTY+6 under frequency-standardised C of [3.62, 14.55] ms (books), [5.50, 13.34] ms (comments) and [4.37, 12.71] ms (Wikipedia); PÜŞUD is faster in 1.2%, 0.2% and 0.8% of the replicates. These intervals resample cells, not typists, so they omit between-typist variation and are probably too narrow.

The two versions are scenarios, not stages of learning. Raw C uses the timings of English QWERTY typists and favours layouts that keep frequent Azerbaijani bigrams on key pairs that are frequent in English; frequency-standardised C removes this advantage. In the first scenario the comparison depends on how sparse cells are filled, and PÜŞUD is ahead when they are filled consistently with English pair frequency; in the second, which is exploratory, QWERTY+6 is ahead. Neither scenario says how typists would perform in the first weeks after a switch or after long use; these are questions for a longitudinal user study.

**Share of the gap closed under each model.** Relative to the better of the two best-found layouts, which were optimised for costs A and B, QWERTY+6 closes 74.6 / 70.9 / 73.1% of the gap under cost A (books / comments / Wikipedia), 60.1 / 55.9 / 60.2% under cost B, 34.0 / 9.1 / 26.0% under raw C, and 91.1 / 92.9 / 91.6% under frequency-standardised C (`results/gap_closed_all.csv`). Under cost C neither reference layout was optimised for that cost, so these two shares compare QWERTY+6 only with layouts optimised for other models.

#### Sensitivity to penalty weights and model uncertainty

We varied the weights of cost A over a 3 × 3 × 3 grid: same-finger penalty ∈ {1, 3, 5}, same-hand penalty ∈ {0, 0.3, 0.6}, and row-jump penalty ∈ {0, 1.5, 3}.

- **The ranking never changes.** In all 27 settings and all three corpora (81/81), the order is Best found < QWERTY+6 < PÜŞUD < QWERTY-Az.
- **The margin stays positive.** The cost margin of QWERTY+6 over PÜŞUD ranges from 0.050 to 0.666. It is smallest when bigram penalties are weakest (1, 0, 0), where PÜŞUD's home-row advantage dominates.
- **The margin is mostly the same-finger term.** With the default weights, the same-finger term makes up 86.4% (books), 83.7% (comments) and 90.3% (Wikipedia) of PÜŞUD − QWERTY+6; the base effort favours PÜŞUD by 0.037–0.044 (`results/cost_a_decomposition.csv`). With the same-hand and row-jump penalties set to zero, the order reverses only if the same-finger penalty falls below 0.36–0.47, against 3.0 in the model; with the default same-hand penalty of 0.3, QWERTY+6 stays ahead even with no same-finger penalty at all (`results/cost_a_breakeven.csv`).
- **Re-deriving the swaps.** The grid above keeps the six swaps fixed, although they were chosen with the default weights. Re-running the greedy search under each of the 27 weight settings gives different swap sets, sharing 0–6 swaps with QWERTY+6. Every re-derived six-swap layout beats PÜŞUD under its own weights and under cost B on all three corpora (`results/greedy_rederived.csv`). The procedure, not only the particular swap set, is robust to the choice of weights.

**Uncertainty in the cost models.** The bootstrap CIs under *Generalisation across registers* cover corpus sampling only. To probe model uncertainty, we perturbed both models 1,000 times per setting (`robustness.py`, seed 42):

- **Cost B.** Each cell of the İşeri–Ekşioğlu matrix was multiplied by independent log-normal noise. With σ = 0.10, the full ranking held in every draw on every corpus. With σ = 0.20, QWERTY+6 beat PÜŞUD in 97.7–99.4% of draws.
- **Cost A.** Independent normal noise was added to the hand-set base efforts. With σ = 0.5, the full ranking held in every draw. With σ = 1.0, QWERTY+6 beat PÜŞUD in 99.9–100% of draws.
- **Agreement between the models.** Over random layouts, the two costs correlate only moderately on books: Spearman ρ = 0.55–0.69, depending on how the layouts are sampled (`results/cost_agreement.csv`). The models agree on the ranking of the layouts compared here, not on every detail.

**The same-hand alternative is less robust.** Same-hand +6 beats PÜŞUD under cost A in all 27 weight settings on every corpus, and under B′. Its cost-B margin is small, however (2.0–3.0 ms), and under noise on cost B it wins in only 86.9–95.0% of draws at σ = 0.10 and 69.9–80.7% at σ = 0.20 (`results/samehand_robustness.csv`). Under cost-A noise with σ = 1.0 it wins in 97.0–98.2% of draws. Under cost C it does not beat PÜŞUD (see *Cost model C*). Its advantage over PÜŞUD therefore depends on the cost model.

#### Generalisation across registers

Table 10 compares the books corpus (training) with the two held-out corpora.

**Table 10.** Held-out corpora (layouts designed on books).

| Metric | Corpus | QWERTY-Az | PÜŞUD | QWERTY+6 | Best found |
|---|---|---|---|---|---|
| Same-finger % | Comments | 8.24 | 14.52 | 4.31 | 1.25 |
| Same-finger % | Wikipedia | 7.72 | 14.12 | 4.68 | 1.32 |
| Home row % | Comments | 40.85 | 55.21 | 54.32 | 64.36 |
| Home row % | Wikipedia | 43.29 | 60.07 | 58.85 | 67.54 |
| Cost A | Comments | 2.29 | 1.91 | 1.55 | 1.24 |
| Cost A | Wikipedia | 2.27 | 1.78 | 1.47 | 1.17 |

All rankings carry over from books. QWERTY+6's same-finger rate on the held-out corpora (4.31%, 4.68%) stays close to its training value (4.17%).

**Statistical uncertainty.** The bootstrap intervals (see *Uncertainty*; Fig 5, `fig_sfb`) cover corpus sampling only (for model uncertainty see *Sensitivity to penalty weights and model uncertainty*). Bootstrap intervals within a corpus are narrow: about ±0.01–0.07 percentage points for SFB and ±0.001–0.004 for cost A. Every paired difference between layouts excludes zero. The smallest is the left-hand share of QWERTY+6 and PÜŞUD on books (difference −0.05 points, 95% CI [−0.10, −0.01]), which is negligible in practice. Sentences from the same book are not independent, so these intervals are probably too narrow. The differences that exclude zero include PÜŞUD's advantages over QWERTY+6:

- home row: +0.80 points on books, 95% CI [0.78, 0.83];
- little-finger load: −5.56 points on books, CI [−5.59, −5.53].

Variation **between** registers (e.g. QWERTY+6 SFB 4.17 / 4.31 / 4.68) is much larger than sampling noise within a register. Robustness across registers is therefore the relevant test.

#### How good are the optima?

**Search.** The search (see *Optimisation, minimal-change layouts and the Pareto front*) found a layout with cost 1.15511. 2 of the 16 SA runs reached it, and 14 of the 16 independent ILS runs from random starts reached the same permutation. No lower value was found. For cost B, 3 of 8 SA runs and all 16 ILS runs reached the same layout (142.77 ms).

We report these as best-known solutions. With *n* = 32, optimality cannot be proven with our methods; integer-programming formulations can find better keyboard layouts and certify bounds on their quality (Karrenbauer & Oulasvirta, 2014), but we did not use them. The Gilmore–Lawler lower bound (Gilmore, 1962; Lawler, 1963) limits how far they can be from the optimum: 1.0306 for cost A and 137.99 ms for cost B. Because the optimum lies at or above the bound, the best-found layouts exceed the optimum by at most 12.08% (cost A) and 3.47% (cost B), computed as best found / bound − 1 (`results/qap_bounds.csv`). The bound is known to be loose, so the true gaps are probably much smaller.

## Discussion

### The minimal-change candidate

QWERTY+6 is a simulation candidate for a revision of QWERTY-Az, not a selected or proven best layout:

- **Smaller change.** Six pair swaps move 12 letters. Digits, punctuation, AltGr symbols (@, ₼), and the i/İ, ı/I case pairs are unchanged. The moved letters still account for 52% of keystrokes, far fewer than PÜŞUD's 96% but not few, and 31.53% of keystrokes change hands. Measured by the share of relocated keystrokes rather than by the number of swaps, layouts that move more, rarer letters are more efficient (see *Relearning burden*).
- **The saving over QWERTY-Az depends on the model.** On books, QWERTY+6 lowers cost A by 37.0%, cost B by 9.8% as transcribed and 5.5% with a 5 ms alternation benefit, frequency-standardised C by 12.9% and raw C by 3.0% with the frequency-neutral fill, but raw C rises by 2.5% with a frequency-consistent fill. These are within-word bigram times; spaces, punctuation, corrections and pauses would dilute any effect on text-entry speed.
- **Captures most of the benefit under costs A and B.** It obtains 56–75% of the improvement available from a completely re-optimised layout: 56–60% relative to the cost-B optimum and 70–75% relative to the cost-A optimum, depending on register. Under raw cost C it obtains only 9–34%.
- **Near-optimal for six swaps, and staged.** It attains 98.4% of the cost-A gain of the best six-swap layout found (see *How good is the greedy sequence?*). Its first three swaps form the exact best three-swap layout, so adoption could proceed in two stages without undoing a learned swap, although the first stage raises the same-finger rate slightly and the benefit of staging is untested.
- **Lower modelled cost than the standard under costs A and B, but not under raw cost C.** Under cost A, cost B as transcribed, every weight setting, and every corpus, its modelled cost is lower than that of the national standard PÜŞUD, which relocates 30 of the 32 letters (only *o* and *ü* stay in place). Under raw cost C the comparison depends on how sparse cells are filled, and PÜŞUD is ahead when they are filled consistently with English pair frequency; QWERTY+6 is ahead in the exploratory frequency-standardised version (see *Cost model C*). Under cost B it loses its lead if hand alternation saves less than about 2 ms, as for the slow typists of Dhakal et al. (2018).
- **An alternative with smaller displacement.** Same-hand +6 keeps every letter on its hand and more than halves the mean displacement (1.93 against 4.24 keys). It gives up part of the gain under costs A and C, and under cost B it is ahead of QWERTY+6 when hand alternation saves less than about 9–12 ms; its advantage over PÜŞUD depends on the cost model. Whether smaller displacement makes relearning easier, and whether that would outweigh the smaller gain, can only be decided by a user study.
- **A more conservative first stage.** QWERTY+3 changes half as many letters, has a lower modelled cost than PÜŞUD under costs A and B, and is at least as robust as QWERTY+6 to the size of the alternation benefit; it does not, however, reduce the same-finger rate (see *Relearning burden*).

**Methods that transfer.** Three parts of this analysis do not depend on Azerbaijani: a nested greedy sequence that can be adopted in stages and checked against exhaustive and best-found k-swap layouts; burden proxies with a Pareto front of cost against relocated keystrokes; and a load-matched random baseline for judging an existing layout. They can be applied to other national QWERTY derivatives.

**Availability.** We provide QWERTY+6 for Windows (MSKLC source derived from KBDAZEL), Linux (xkb symbols including `az(latin)`), and macOS (`.keylayout`). Shortcut keys follow the letters. Each file was compiled and checked with its platform's own tools (Microsoft `kbdutool`, `xkbcli`, and Apple's keylayout DTD), and the compiled tables reproduce the intended letter positions. The Windows layout was also installed on a Windows 11 machine and verified by typing through the operating system's input path. The Linux and macOS files have not been tested on installed systems.

### Adoption and standardisation

A layout is adopted only if typists, schools, hardware vendors and operating systems accept it. PÜŞUD shows that a national standard and inclusion in Windows are not enough: switching was voluntary, and we know of no evidence that it displaced QWERTY-Az. A minimal-change revision may lower some barriers, but this is untested. On keyboards with QWERTY-Az legends, the printed keycaps remain correct for 20 of the 32 letters; on keyboards with only US legends, 15 of the 25 letters shared with English stay correct. The layout can be installed alongside QWERTY-Az; whether correct keycaps help relearning is uncertain, because skilled typists have poor explicit knowledge of key locations (Liu et al., 2010). Shortcut keys follow the letters: Ctrl+Z, X, C, V and S stay in place, but Ctrl+A moves to the physical K key and can no longer be pressed with the left hand alone, and a habitual press would issue another command (Ctrl+A on the physical A key gives Ctrl+K, Ctrl+F gives Ctrl+N, Ctrl+H gives Ctrl+I, and Ctrl+E and Ctrl+Y are exchanged), a further source of slips. The groups affected differ: experienced touch typists gain most from hand alternation in our models but have the most entrenched habits; typists who rely on visual search gain least; and for novices, who have no habits to unlearn, a minimal-change criterion has no special merit. It does not remove the main barrier, the habits of existing typists, whose cost our simulations do not capture. The gains also assume touch typing. Many typists are self-taught, and self-taught typists who use fewer fingers can type as fast as touch typists; a consistent assignment of letters to fingers is one of the predictors of their speed (Feit et al., 2016). Finger-based measures such as the same-finger rate apply to such typists only insofar as their finger assignment is consistent, and we do not know how common touch typing is among Azerbaijani typists. For these reasons QWERTY+6 is a candidate for testing, and this paper makes no recommendation about the national standard.

### Next step: a user study

The simulations predict lower modelled typing cost, not faster or more comfortable typing by people who already know QWERTY-Az. Whether any predicted gain survives relearning, and what relearning and interference cost, can only be measured with typists. A within-subject study of QWERTY+6 is being prepared; it will be preregistered before data collection and reported separately, and its draft materials are in the repository. One design issue is already clear from simulation: the bigrams that stop being same-finger under QWERTY+6 also change hands, so such a study can measure the joint effect of the swaps on these bigrams but not the same-finger cost alone.

### Limitations

- **Cost models.** Cost A is not calibrated on Azerbaijani typists. Cost B transfers measurements from seven participants in Turkey, ignores stroke direction, as Klein (2026) also notes, and derives its alternating-hand costs from typewriting data rather than measuring them; modern typists gain less from alternation (Dhakal et al., 2018). Cost C uses English typing; it fills sparse cells with a model, its frequency-standardised version was added after we saw the raw results, and neither version describes a stage of learning. Over random layouts the models correlate only moderately (A–B: ρ = 0.55–0.69) or weakly (C: ρ = 0.28–0.53). They agree on the ranking of QWERTY+6 and PÜŞUD under A, B and frequency-standardised C, but not under raw C. The model-independent statistics (rows, SFB, alternation, trigrams) do not depend on any of them, although SFB, alternation and row use are the terms that cost A weights.
- **Skipgrams.** QWERTY+6 has the highest same-finger skipgram rate of the layouts studied. In English typing data the point estimates show no time penalty for same-finger skipgrams, without an uncertainty estimate, and their effect on comfort and strain is not measured here.
- **Time is not comfort.** Costs B and C measure time, and cost A approximates effort. Typing time is an imperfect proxy for comfort: in paired preference tests, typists preferred the faster of two key pairs in only 66.9% of choices (Klein, 2026).
- **Relearning burden.** Our burden measures (relocated share, change of finger or hand, displacement, swap count) are plausible proxies, not measured learning costs, and they rank layouts differently (see *Relearning burden*).
- **Scope.** Only the 32 letters are modelled. Digits, punctuation, Shift, and space are not. Statistics are counted within words, so letters on either side of a space are not paired, although for the fingers they form skipgram-like sequences. The analysis assumes touch typing; it says nothing about two-finger or mobile typing.
- **Corpora.** The book corpus has lost its book identifiers, so bootstrap units are sentences. Capital *I* is mapped to *ı* by Azerbaijani case rules, but in comments it often stands for *İ* typed on an English keyboard; mapping it to *i* instead changes no metric by more than 0.09 points. Register differences may partly reflect current keyboard habits rather than language alone: informal writers often drop diacritics (Aykaç et al., 2026), and *ə* is on an awkward key in QWERTY-Az.
- **Adoption and interference.** No user study has been conducted yet. Typing speed after relearning, and the adoption barrier itself, remain open. Interference depends on how the layouts are used. A typist who uses QWERTY+6 on every device faces only the initial relearning, whereas typists who share office computers, type on phones that keep QWERTY-Az, or switch to English or Russian layouts must keep several maps apart. Typists who switch between QWERTY+6 and QWERTY-Az may suffer interference on exactly the 12 moved keys; two near-identical layouts may be harder to keep apart than two very different ones, because learning new responses to the same stimuli produces the strongest interference (Osgood, 1949). The ordering of layouts by relocated keystrokes may hold for learning one layout but reverse for typists who keep switching. Much everyday text is typed on phones, which this study does not cover.

## Conclusions

In simulation, six swaps applied to the default Azerbaijani layout remove most of the inefficiencies of QWERTY-Az that costs A and B measure. The resulting layout closes 70–75% of the gap to an optimised layout under cost A and 56–60% under cost B, is close to the best six-swap layout found, and has a lower modelled cost than the national standard PÜŞUD on three registers under both of these cost models and across all tested weightings; under cost B this holds only if hand alternation saves at least about 2 ms per bigram. These are model results, and their size depends on the cost model. Under the inter-key times of English typists, PÜŞUD is ahead when sparse cells are filled consistently with English pair frequency, and QWERTY+6 only in an exploratory frequency-standardised version. Three swaps already give a lower modelled cost than PÜŞUD under costs A and B and are at least as robust to the size of the alternation benefit; the further three buy the reduction in same-finger bigrams. The relearning burden is concentrated in letters that change hands; a same-hand alternative avoids this at the price of part of the gain, and layouts that move more but rarer letters reach lower cost for the same share of relocated keystrokes, at the price of more swaps. QWERTY+6 trades same-finger bigrams for same-finger skipgrams, for which point estimates from English typing data show no time penalty; their uncertainty was not estimated, so a small penalty remains possible. PÜŞUD places frequent letters well, and its designers did count same-finger sequences, but it puts 58% of keystrokes on the two index fingers. Random layouts with such loads have a median same-finger rate of 17.6%, against 7.5% with the loads of QWERTY-Az; PÜŞUD's 14.4% is better than random placement under its loads, and small changes to the loads would allow far lower rates. Whether a minimal-change revision would be adopted more readily than a complete redesign, and whether its relearning and interference costs are acceptable, are open questions that only studies with typists can answer.

## Declarations

### CRediT authorship contribution statement

Nihat Garibli: Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Validation, Visualization, Writing – original draft, Writing – review & editing.

### Declaration of competing interest

The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

### Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

### Data availability

Code and results are available at https://github.com/nihatgaribli/azerbaijani-keyboard-layouts and archived at Zenodo (version 0.8; https://doi.org/10.5281/zenodo.24887170 resolves to the latest version); the corpora are rebuilt from pinned public sources by `data_prep.py`; the sources and licences of the corpora and the access conditions of the 136M Keystrokes data are given under *Software and reproducibility*.

### Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Claude (Anthropic) to help write and debug analysis code, to edit the text and to obtain critical feedback on drafts (see *Use of AI tools*). After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

## Appendices

### Appendix A. Base effort per key (cost model A)

Table A.1 lists the base effort *b(p)* of each letter key.

**Table A.1.** Base effort per key in cost model A, by row and by column from left to right. Lower values are easier to reach.

| Row | Values by column (left to right) |
|---|---|
| Top (12) | 3.0, 2.0, 1.6, 1.8, 2.6, 3.0, 1.8, 1.6, 2.0, 3.0, 3.6, 4.2 |
| Home (11) | 1.6, 0.6, 0.2, 0.0, 1.0, 1.0, 0.0, 0.2, 0.6, 1.6, 2.4 |
| Bottom (9) | 3.2, 2.6, 2.0, 1.6, 2.8, 2.4, 1.6, 2.0, 2.6 |

### Appendix B. The same-hand alternative

```text
Same-hand +6 (j↔n, k↔ə, f↔r, a↔d, u↔ç, g↔t)
q ü e f g y ç i o p ö ğ
 d s a r t h n ə l ı k
  z x c v b j m u ş
```

## References

[Note: in the journal version the references are formatted by BibTeX from `paper/latex/references.bib`. Bibliographic details were checked against Crossref, publisher or catalogue pages on 3–6 November 2026; full texts were not read for Wagner et al. (2003), Deshwal & Deb (2006), Nivasch & Azaria (2023) and David (1985). The full texts of Dhakal et al. (2018), Klein (2026) and Aykaç et al. (2026, Section III-E) and the Microsoft (2024) page were read on 6 December 2026; Liu et al. (2010) was checked against its open-access abstract and the Colemak claims against colemak.com on the same day. References added on 6 December 2026 were checked against Crossref, and their content against the abstracts in OpenAlex (Bi & Zhai 2016, Dunlop & Levine 2012, Karrenbauer & Oulasvirta 2014, Feit et al. 2016, Liebowitz & Margolis 1990) or the project page norme-azerty.fr (Feit et al. 2021); Noyes (1983) and Osgood (1949) are cited for their well-known main points without access to the text.]

- Abbasov, A. M., Hajiyev, A. H., & Afandiyev, G. J. (2009). Statistical approach for an optimal placement of the letters of different alphabets on a computer keyboard. *Applied and Computational Mathematics*, 8(1), 36–41.
- Aykaç, Y. E. (2025). *Azerbaijani sentiment-labeled comment dataset* [Data set]. GitHub, commit 777fc5a. MIT licence. https://github.com/evrenaykac/SentimentLabeledComments
- Aykaç, Y. E., Ozkan, M., & Samet, R. (2026). Morpheme-aware hybrid sentiment analysis for Azerbaijani: A lexicon–embedding fusion with domain adaptation. *IEEE Access*, 14, 18828–18856. https://doi.org/10.1109/ACCESS.2026.3659042
- AzStand (2023). *AZS standartları kataloqu* [Catalogue of AZS standards], entry AZS 495-2010. Azerbaijan Institute of Standardization. https://azstand.gov.az/upload/files/AZS%20-KATALOQ%202023(1).pdf
- Bi, X., & Zhai, S. (2016). IJQwerty: What difference does one key change make? Gesture typing keyboard optimization bounded by one key position change from Qwerty. *Proc. CHI 2016*, 49–58. https://doi.org/10.1145/2858036.2858421
- Bi, X., Smith, B. A., & Zhai, S. (2010). Quasi-QWERTY soft keyboard optimization. *Proc. CHI 2010*, 283–286. https://doi.org/10.1145/1753326.1753367
- Coleman, S. (2006). *Colemak keyboard layout* [Keyboard layout]. Released 1 January 2006; accessed 6 December 2026. https://colemak.com
- David, P. A. (1985). Clio and the economics of QWERTY. *American Economic Review*, 75(2), 332–337.
- Deshwal, P. S., & Deb, K. (2006). Ergonomic design of an optimal Hindi keyboard for convenient use. *Proc. IEEE World Congress on Computational Intelligence (WCCI 2006)*, Vancouver, 2187–2194.
- Dhakal, V., Feit, A. M., Kristensson, P. O., & Oulasvirta, A. (2018). Observations on typing from 136 million keystrokes. *Proc. CHI 2018*. https://doi.org/10.1145/3173574.3174220
- Dunlop, M., & Levine, J. (2012). Multidimensional Pareto optimization of touchscreen keyboards for speed, familiarity and improved spell checking. *Proc. CHI 2012*, 2669–2678. https://doi.org/10.1145/2207676.2208659
- Dvorak, A., Merrick, N. L., Dealey, W. L., & Ford, G. C. (1936). *Typewriting Behavior*. American Book Company.
- Eggers, J., Feillet, D., Kehl, S., Wagner, M. O., & Yannou, B. (2003). Optimization of the keyboard arrangement problem using an ant colony algorithm. *European Journal of Operational Research*, 148(3), 672–686.
- Feit, A. M., Nancel, M., John, M., Karrenbauer, A., Weir, D., & Oulasvirta, A. (2021). AZERTY amélioré: Computational design on a national scale. *Communications of the ACM*, 64(2), 48–58. https://doi.org/10.1145/3382035
- Feit, A. M., Weir, D., & Oulasvirta, A. (2016). How we type: Movement strategies and performance in everyday typing. *Proc. CHI 2016*, 4262–4273. https://doi.org/10.1145/2858036.2858233
- Gilmore, P. C. (1962). Optimal and suboptimal algorithms for the quadratic assignment problem. *Journal of the Society for Industrial and Applied Mathematics*, 10(2), 305–313. https://doi.org/10.1137/0110022
- Hajiyev, A. H., & Afandiyev, G. J. (2009). On theoretical and probabilistic and statistical approaches for finding the optimal keyboard layout. *Journal of Automation and Information Sciences*, 41(10), 65–70. https://doi.org/10.1615/JAutomatInfScien.v41.i10.50
- İşeri, A., & Ekşioğlu, M. (2015). Estimation of digraph costs for keyboard layout optimization. *International Journal of Industrial Ergonomics*, 48, 127–138. https://doi.org/10.1016/j.ergon.2015.04.006
- Karrenbauer, A., & Oulasvirta, A. (2014). Improvements to keyboard optimization with integer programming. *Proc. UIST 2014*, 621–626. https://doi.org/10.1145/2642918.2647382
- Klein, A. (2026). Optimizing comfortable keyboard layouts using human typing preferences and language-dependent n-grams: The Engram study. *International Journal of Human–Computer Interaction*, 1–30. https://doi.org/10.1080/10447318.2026.2665409
- Krzywinski, M. (2005–2026). *Carpalx: keyboard layout optimizer*. https://mk.bcgsc.ca/carpalx/ (accessed 3 November 2026)
- Lawler, E. L. (1963). The quadratic assignment problem. *Management Science*, 9(4), 586–599. https://doi.org/10.1287/mnsc.9.4.586
- Liebowitz, S. J., & Margolis, S. E. (1990). The fable of the keys. *Journal of Law and Economics*, 33(1), 1–25. https://doi.org/10.1086/467198
- Liu, X., Crump, M. J. C., & Logan, G. D. (2010). Do you know where your fingers have been? Explicit knowledge of the spatial layout of the keyboard in skilled typists. *Memory & Cognition*, 38(4), 474–484. https://doi.org/10.3758/MC.38.4.474
- Malas, T. M., Taifour, S. S., & Abandah, G. A. (2008). Toward optimal Arabic keyboard layout using genetic algorithm. *Proc. 9th International Middle Eastern Multiconference on Simulation and Modeling (MESM 2008)*.
- Microsoft (2024). *Default input profiles (input locales) in Windows*. Microsoft Learn, updated 2 September 2024; accessed 6 December 2026. https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/default-input-locales-for-windows-language-packs
- Milli.az (2013, 8 November). Milli klaviatura işimizi asanlaşdıracaq? – Araşdırma [Will the national keyboard make our work easier? – Investigation]. https://news.milli.az/society/225118.html
- Nivasch, K., & Azaria, A. (2023). Keyboard layout optimization and adaptation. *International Journal on Artificial Intelligence Tools*, 32(5), 2360002. https://doi.org/10.1142/S0218213023600023
- Noyes, J. (1983). The QWERTY keyboard: a review. *International Journal of Man-Machine Studies*, 18(3), 265–281. https://doi.org/10.1016/S0020-7373(83)80010-8
- Onsorodi, A. H. H., & Korhan, O. (2020). Application of a genetic algorithm to the keyboard layout problem. *PLOS ONE*, 15(1), e0226611.
- Osgood, C. E. (1949). The similarity paradox in human learning: a resolution. *Psychological Review*, 56(3), 132–143. https://doi.org/10.1037/h0057488
- Oxu.az (2013, 29 October). Azərbaycanın milli klaviaturası – PÜŞUD [Azerbaijan's national keyboard – PÜŞUD]. https://oxu.az/iqtisadiyyat/azerbaycanin-milli-klaviaturasi-pusud
- Salthouse, T. A. (1984). Effects of age and skill in typing. *Journal of Experimental Psychology: General*, 113, 345–371.
- Wagner, M. O., Yannou, B., Kehl, S., Feillet, D., & Eggers, J. (2003). Ergonomic modelling and optimization of the keyboard arrangement with an ant colony algorithm. *Journal of Engineering Design*, 14(2), 187–208.
- Wikimedia Foundation (2023). *Azerbaijani Wikipedia, dump of 1 November 2023* (`wikimedia/wikipedia`, subset `20231101.az`) [Data set]. Hugging Face, revision b04c8d1. CC BY-SA 4.0. https://huggingface.co/datasets/wikimedia/wikipedia
- Yılmaz, A. E., & Çiçek, E. (2016). Optimized rearrangements of Turkish Q and F keyboards. *Hittite Journal of Science and Engineering*, 3(1), 23–28. https://doi.org/10.17350/HJSE19030000028
- Zeynalov, N. (2021). *Norvig's spell checker algorithm for Azerbaijani language* (book sentence corpus, `data/book_sentences_200k.txt`) [Data set]. GitHub, commit 9b90371. GPL-3.0. https://github.com/NijatZeynalov/Norvig-s-Spell-Checker-Algorithm-for-Azerbaijani-Language

## Figure captions

Figure files: `results/figures/` (PDF, PNG, and TIFF for submission). In the journal version each figure follows the paragraph in which it is first cited.

1. `fig_key_heatmap` — **The four main layouts and their key loads.** Letters on the 32 letter keys of an ANSI keyboard for QWERTY-Az, PÜŞUD, QWERTY+6 and Best found (the best layout found for cost A); the colour of each key gives its share of all letters in the book corpus.
2. `fig_kcurve` — **Cost and same-finger rate as a function of the number of swaps.** Cost A (top) and same-finger bigram rate (bottom) of QWERTY-Az after *k* greedy swaps, chosen on books, for the training corpus (books) and the two held-out corpora (comments, Wikipedia). Horizontal lines: PÜŞUD and Best found. The marked point is QWERTY+6.
3. `fig_finger_load` — **Load per finger.** Share of keystrokes typed by each finger in the four main layouts (book corpus). The vertical line separates the hands.
4. `fig_tradeoff` — **Gain against relocated keystrokes.** Cost A (top) and cost B (bottom) against the share of keystrokes on letters that leave their QWERTY-Az key (book corpus), for greedy swap sequences with and without the same-hand restriction. The dashed line is the Pareto front of cost against relocated share, computed for the cost of each panel; diamonds: PÜŞUD and Best found (the best layout found for cost A, in both panels).
5. `fig_sfb` — **Same-finger bigram rate by layout and corpus.** Share of within-word bigrams typed with one finger; error bars are 95% bootstrap confidence intervals (2,000 resamples of sentences, comments or articles).
