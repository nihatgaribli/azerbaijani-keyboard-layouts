# Minimal-Change Revisions of the Azerbaijani Keyboard: Gains, Relearning Burden, and the National Standard

**Nihat Garibli**
[TODO: affiliation — Baku State University, department; e-mail]

*Draft v0.4, revised 24 November 2026. All numbers are produced by the scripts in the project repository (`run_all.py`); see the Reproducibility section.*

---

## Abstract

Most Azerbaijani typists use QWERTY-Az, in which only 44% of keystrokes fall on the home row, the little fingers type 29% of letters, and 7.8% of within-word bigrams are typed with the same finger. We ask what minimal changes gain, and at what relearning cost. We use three corpora, books (8.9 M letters), user comments from social media and e-commerce (3.9 M), and Wikipedia (10.0 M), and three cost models: an effort model (A), digraph times of seven typists (B), and inter-key times of 77,323 English typists (C). Six letter-pair swaps (QWERTY+6) move 12 letters that account for 52% of keystrokes (PÜŞUD: 96%). In simulation, QWERTY+6 reduces same-finger bigrams to 4.2% and raises hand alternation from 50% to 73%, but raises same-finger skipgrams from 8.7% to 15.2%; under cost B it lowers the mean inter-key time from 170.5 ms to 153.8 ms. Six swaps close 70–75% of the gap to an optimised layout under cost A and 56–60% under cost B, and the greedy swaps attain 98.2% of the gain of the best six-swap layout found. Moving more but rarer letters lowers cost per relocated keystroke. QWERTY+6 outperforms the national standard PÜŞUD under costs A and B on every corpus and for all 27 penalty-weight settings tested; under cost C the two are close until English typing practice is removed by a post hoc adjustment. PÜŞUD places 58% of keystrokes on the two index fingers, and 14.5% of its within-word bigrams are typed with the same finger.

**Keywords:** keyboard layout, Azerbaijani, minimal change, same-finger bigrams, digraph cost, relearning

---

## 1. Introduction

Keyboard layout optimisation has a long history. It ranges from Dvorak's criteria (Dvorak et al., 1936) to metaheuristic searches such as ant colonies, genetic algorithms, and simulated annealing (Eggers et al., 2003; Wagner et al., 2003; Deshwal & Deb, 2006; Malas et al., 2008; Onsorodi & Korhan, 2020). Optimised layouts are rarely adopted, however, because users and institutions have already invested heavily in QWERTY (David, 1985; Feit et al., 2021). Some work therefore respects existing habits. Bi, Smith and Zhai (2010) optimised a soft keyboard while keeping letters close to their QWERTY positions, and Feit et al. (2021) used computational optimisation to design a new national standard layout for French. Nivasch and Azaria (2023) combined genetic search with a neural evaluation function and studied, with 300 participants, how users of different experience levels adapt to new layouts. Klein (2026) optimised layouts for comfort using human typing preferences and language-dependent n-grams. Yılmaz and Çiçek (2016) showed that a few rearrangements of the Turkish Q keyboard raise the home-row share from 43.9% to 60.6%. We follow this minimal-change line for Azerbaijani, a language close to Turkish. Unlike Yılmaz and Çiçek, we measure the relearning burden of each change and map the trade-off between burden and gain, we compare the greedy swaps with the best layouts reachable with the same number of swaps, and we compare the result with an existing national standard under three cost models.

Azerbaijani is written in a 32-letter Latin alphabet that includes ə, ı, ö, ü, ğ, ç, ş, and two layouts ship with Windows:

- **QWERTY-Az** ("Azerbaijani Latin", KBDAZEL) is a QWERTY layout. It adds the national letters at the punctuation positions and on W. It is the layout most Azerbaijani typists use.
- **PÜŞUD** ("Azerbaijani (Standard)", KBDAZST) is a complete redesign developed by scientists of the Institute of Cybernetics of the Azerbaijan National Academy of Sciences. It was adopted as a standard by a decision of the collegium of the Ministry of Communications and Information Technologies in 2010 (Milli.az, 2013). It is listed in the national standards catalogue as AZS 495-2010, "language-dependent keyboard layout of letters of the alphabet of Azerbaijan" (AzStand, 2023). Its scientific basis is a probabilistic-statistical method that uses single-letter, letter-pair and letter-triple frequencies and measured finger speeds (Abbasov et al., 2009; Hajiyev & Afandiyev, 2009). The layout shipped with Windows 8.1 in October 2013 (Milli.az, 2013; Oxu.az, 2013). Switching to it was never mandatory, and QWERTY-Az remained available alongside it (Milli.az, 2013). We are not aware of usage statistics. Press coverage at its release doubted that users would switch (Milli.az, 2013), and we know of no evidence that it has displaced QWERTY-Az.

PÜŞUD is therefore the natural reference for any proposal: it shows what a complete, carefully designed redesign achieves. This paper asks four questions:

1. How much can a small number of changes to the layout people already use improve it?
2. What do these changes cost in relearning, and how efficient are they for that cost?
3. How do minimal-change layouts compare with the national standard PÜŞUD?
4. Are the answers robust to the text register, the cost model and its weights, and sampling noise?

The contributions are as follows:

1. **A minimal-change layout.** In simulation, QWERTY+6 closes most of the gap between QWERTY-Az and an optimised layout, and the greedy swaps are close to the best six-swap layout found (Sections 4.2–4.3).
2. **A map of the burden–gain trade-off.** We measure how far relocated letters move and whether they change hand, compute a Pareto front of cost against relocated keystrokes, and derive a same-hand alternative (Section 4.4).
3. **A comparison with the national standard.** PÜŞUD's same-finger bigram rate is about twice that of QWERTY-Az; the cause is index-finger overload, and 85.7% of its same-finger bigrams pair a vowel with a consonant (Section 4.6).
4. **A robustness analysis** over three corpora with train/test separation, three cost models, trigram statistics, 27 penalty-weight settings, perturbations of the cost models, bootstrap confidence intervals, and cross-checked best-known optima (Sections 4.5 and 4.7–4.11).
5. **Open materials.** We release the code, data processing, keyboard files for Windows, Linux, and macOS, and a user-study protocol.

## 2. Background: the layouts

Figure 1 (`fig_key_heatmap`) shows the four main layouts compared in this paper on the 32 letter positions of an ANSI keyboard: 12 top-row, 11 home-row, and 9 bottom-row keys. The same-hand alternative is given in Appendix B.

```text
QWERTY-Az                  PÜŞUD
q ü e r t y u i o p ö ğ    p ü ş u d b m y o h x j
 a s d f g h j k l ı ə      g ı s a r n ə l i c ğ
  z x c v b n m ç ş          ç f v t k e q z ö

QWERTY+6 (proposed)        Optimal (model cost, best found)
q m y r t e u h o p ö ğ    g v e ü ö x k s y c ç f
 k s d n g i ə a l ı j      t i ə a ı m n r l d z
  z x c v b f ü ç ş          p ğ o u j q b ş h
```

**QWERTY-Az.** The national letters occupy keys that QWERTY reserves for punctuation, at the right edge of the keyboard. The most frequent letter, *ə*, sits under the right little finger, and *a* under the left one.

**PÜŞUD.** PÜŞUD places the most frequent letters (a, ə, i, r, n, l) on the home row, as its design intended. However, it assigns a, r, d, u, t, k to the left index finger and ə, n, m, b, e, q to the right index finger. Frequent Azerbaijani bigrams such as *ar*, *da*, *ən*, *mə* are therefore typed with one finger.

**PÜŞUD's design.** According to Q. Əfəndiyev of the Institute of Cybernetics, one of its creators, the layout grew out of a 2002 base model and a 2005 proposal. Its design took into account "the regularities of the Azerbaijani language, the frequency of letters and the activity of the fingers" and placed frequent letters in the centre of the keyboard (Milli.az, 2013). Abbasov et al. (2009) describe the method. They estimated single-letter, letter-pair and letter-triple frequencies from texts of about 400,000 letters and built a base model in which "the consonant letters are always settled around vowel letters". They then grouped the letters into 14 clusters with similar frequency distributions (Kolmogorov–Smirnov test) and obtained about 500 variants by exchanging letters at cluster borders. Each variant was evaluated by simulated typing of a 120,000-letter text against two objectives: a typing time *T* = Σ *v_i m_i* based on measured finger speeds, and the number *K*₂ + *K*₃ of two and three consecutive presses with the same finger. The design therefore did consider same-finger sequences, but only as a criterion for choosing among variants of the base model. The published layout (their Fig. 1) has the same letter positions as the Windows layout. The original design also splits the space bar into three parts, with the outer parts typing the frequent suffixes *lər* and *lar*; Windows does not implement these keys. The authors reported a gain of about 14.5% in typing time over QWERTY. The name PÜŞUD comes from the first five keys of the top letter row, in the same way as QWERTY. Q. Əfəndiyev is the G. Afandiyev of Abbasov et al. (2009) and of Hajiyev & Afandiyev (2009), where his name is given as Gorkhmaz Javanshir ogly Afandiyev. To our knowledge, no independent evaluation of PÜŞUD on a large corpus has been published.

## 3. Method

### 3.1 Corpora

| Corpus | Source | Licence | Units | Letters | Within-word bigrams |
|---|---|---|---|---|---|
| Books | Zeynalov (2021), spell-checker corpus, 47 books in 6 domains | GPL-3.0 | 194,368 sentences | 8,917,495 | 7,480,832 |
| Comments | Aykac (2025), sentiment-labelled social-media and e-commerce comments | MIT | 55,673 comments | 3,894,579 | 3,232,415 |
| Wikipedia | Wikimedia Foundation (2023), Azerbaijani Wikipedia, 2023-11-01 dump | CC BY-SA 4.0 | 3,344 articles | 10,003,632 | 8,487,073 |

**Provenance.** Every download is pinned to a fixed commit or revision and verified by its SHA-256 hash (`data_prep.py`). The comment corpus is read directly from the original spreadsheet (Aykac, 2025).

**Preparation.** Text is lower-cased with Azerbaijani case rules (I → ı, İ → i) and restricted to the 32 letters of the alphabet. Unigrams, bigrams and trigrams are counted **within words** only, because the space bar is pressed with the thumb.

**Wikipedia sample.** We drew articles of at least 1,000 characters, excluding disambiguation pages, in random order (seed 42) until 10 M letters were reached. Reference sections and lines shorter than 40 characters were removed.

**The `ə` share by register.** It differs between registers: 9.89% in books, 8.95% in Wikipedia, and 7.56% in comments. Informal writers often substitute *e* or *a* for *ə*.

**Train/test separation.** All design decisions (the swaps and the optimised layouts) use the book corpus only. Comments and Wikipedia are held-out test corpora.

### 3.2 Model-independent statistics

We report the share of keystrokes on each row, on the left hand, and on the little fingers. Over within-word bigrams, we report:

- the **same-finger bigram rate (SFB)**: two different letters typed consecutively by the same finger;
- the **hand-alternation rate**;
- the **row-jump rate**: same-hand top↔bottom movement.

Over within-word trigrams *abc*, we report the statistics common in the layout-design community: the **same-finger skipgram rate (SFS)**, where *a* ≠ *c* are typed by the same finger; **two-key rolls**, where two consecutive letters are typed by one hand with different fingers and the third by the other hand; **trigram alternation**; **one-hand rolls**, where all three letters are typed by one hand with a monotone finger sequence; and **redirects**, where the finger sequence of a one-hand trigram changes direction (`trigram_metrics.py`).

Fingers follow standard touch-typing assignment: columns 4–5 are the left index finger, columns 6–7 the right index finger, and columns 10–12 the right little finger.

**Relearning burden.** Relative to QWERTY-Az, we report the share of keystrokes on relocated letters and split it by the new position: same finger, same hand but another finger, or the other hand. We also report the mean displacement of relocated keystrokes, in key widths on a staggered ANSI keyboard (`learning_burden.py`).

### 3.3 Cost model A: simplified effort model

In the spirit of Carpalx (Krzywinski, 2005), the cost of layout *L* is

  C_A(L) = Σ_c u_c · b(p_c) + Σ_{c,d} f_{cd} · π(p_c, p_d),

The terms are:

- *u_c* and *f_{cd}* are the unigram and bigram relative frequencies;
- *b(p)* is a per-key base effort: home-row index and middle fingers = 0, top-row little finger up to 4.2 (Appendix A);
- *π* is zero for bigrams typed with different hands. For same-hand bigrams it equals 0.3, plus 3.0 if the two keys use the same finger, plus 1.5 for a top↔bottom row jump.

These weights are not calibrated empirically. We therefore test their influence in Section 4.9 and replace the model by measured costs in Sections 4.7–4.8.

### 3.4 Cost model B: measured digraph costs

İşeri and Ekşioğlu (2015) measured digraph-tapping rates of seven participants, who pressed each key with its touch-typing finger, for all 241 same-hand key pairs of a 32-key layout. They converted these rates to inter-key times and derived alternating-hand costs from Salthouse (1984). Their key numbering coincides with our 32 positions.

We transcribed their Table 6 (32 × 32 ms) and define

  C_B(L) = Σ_{c,d} f_{cd} · T[p_c, p_d],

which is the mean inter-key time in ms. This is the same quantity as their "penalty score": Turkish Q 170 ms, F 149 ms, and their optimised I-layout 141 ms.

**Transcription checks.**

- The alternating-hand block is additive by construction. An additive fit leaves residuals ≤ 0.58 ms.
- 211 of the 241 same-hand cells agree with the paper's own formula (30000 / tapping rate × 1.016) within 2 ms.
- Ten cells deviate by more than 5 ms. These discrepancies are present in the published tables. We therefore also report a variant B′ in which the same-hand cells are recomputed from their Table 3. All conclusions are identical under B′.

### 3.5 Cost model C: inter-key times from a large typing dataset

Cost B rests on seven participants. As a third, much larger source we use the 136M Keystrokes dataset (Dhakal et al., 2018), which records every key press of about 168,000 people typing English sentences in an online test. We select the 77,323 participants who type QWERTY with nine or ten fingers on a desktop or laptop keyboard, and take every pair of consecutive key presses within a sentence that both fall on our 32 letter positions, dropping pairs whose second key is followed by a backspace. This gives 30,583,684 key pairs. The cost matrix T_C holds the median inter-key time of each ordered key pair, and C_C(L) is defined like C_B (`dhakal_cost.py`).

**Sparse cells.** English rarely uses some of the positions that carry Azerbaijani letters in QWERTY-Az ([, ], ;, ', comma, period). 369 of the 1,024 cells have fewer than 100 observations. We fill them with a log-linear model fitted to the well-observed cells, with an effect for each first key and each second key, and indicators for the same hand, the same finger, the same key, and same-hand row and column distance. Its median absolute error on the observed cells is 19.9 ms (Spearman ρ = 0.684). We report the share of each layout's bigram mass that falls on filled cells, and we repeat the analysis with four other filling rules: the median of the observed cells, the mean of cells with the same hand, finger and row-distance pattern, and linear predictions from cost A and from cost B.

**English typing practice.** In these data, key pairs that are frequent in English are typed faster. When the logarithm of each cell's count is added to the model above, a tenfold higher count multiplies the inter-key time by 0.824 (95% CI [0.809, 0.840]), with the key effects and the geometric covariates held fixed. Raw C therefore rewards layouts that place frequent Azerbaijani bigrams on key pairs that are frequent in English, such as QWERTY-Az. We report two versions. **Raw C** uses the observed medians and describes typing at the moment of switching, by people trained on English QWERTY. **Practice-adjusted C** predicts every cell from the model with the count term fixed at the median count, and approximates the motor cost at equal practice, as after long use of any layout. The adjustment was added after we saw the raw results; we report both. As a model-free check, we split the observed cells into ten strata of English frequency, divide each cell's median by the median of its stratum, and average this ratio over the bigrams that fall on observed cells, without any filling.

### 3.6 Optimisation, minimal-change layouts and the Pareto front

Both costs A and B are quadratic assignment problems over 32! permutations. Cost C is used for evaluation only; we do not optimise layouts for it.

**Upper bounds.** We use simulated annealing (SA) with random pair swaps and linear cooling, followed by 2-opt (pair-swap) local search:

- cost A: 16 runs × 5 M iterations;
- cost B: 8 runs × 1 M iterations.

Half of the runs start from QWERTY-Az and half from random permutations. We verify each result with an independent iterated local search (ILS) from 16 random starts: random 2–5 swaps followed by 2-opt, 3,000 iterations.

**The minimal-change layout.** Greedy search starts from QWERTY-Az and at each step applies the single pair swap that most reduces C_A. We call the layout after *k* swaps QWERTY+k.

**The same-hand alternative.** The same greedy search, restricted to swaps between two keys of the same hand in QWERTY-Az, so that no letter changes hands. We call the layout after six such swaps same-hand +6.

**Best k-swap layouts.** Greedy search need not find the best layout reachable with *k* swaps. We therefore search directly for the lowest-cost layout whose Cayley distance from QWERTY-Az (the minimum number of pair swaps needed to reach it) is at most *k*. A three-cycle such as (f o n) counts as two swaps. For *k* ≤ 3 we enumerate all such layouts exhaustively (17,954,456 permutations). For *k* = 1…12 we run ILS over lists of *k* swaps: 16 runs × 150 iterations, each perturbing two swaps and then improving by single-swap replacement; one run starts from the greedy list. On *k* ≤ 3 the ILS reaches the exhaustive optimum in 16 of 16 runs. Both cost models are searched on the book corpus.

**Pareto front.** Counting swaps is one measure of burden; the share *R*(*L*) of keystrokes on relocated letters is another. For 16 values of λ we minimise C(L) + λ·R(L) by ILS from three starts (QWERTY-Az, QWERTY+6 and the optimum of the same cost), for cost A and for cost B on books (`pareto.py`). The non-dominated points among all layouts found, the greedy and same-hand sequences, PÜŞUD and the optima form the front.

### 3.7 Independence of the evaluation

The swaps were selected with cost A, which is also one of our evaluation criteria, so an evaluation under cost A alone would be circular. The held-out corpora test generalisation across registers, not across cost models. The independent checks are therefore the model-free statistics, cost B, and cost C. Cost B rests on seven typists in Turkey and cost C on English typists, so neither is a direct measurement of Azerbaijani typing; only the planned user study can provide one (Section 5).

### 3.8 Uncertainty

We estimate 95% percentile bootstrap confidence intervals (2,000 resamples, seed 42) by resampling text units: sentences, comments, or articles. All layouts are evaluated on the same resample, so differences between layouts are paired.

## 4. Results

### 4.1 Where QWERTY-Az loses

Table 1 compares the four main layouts on the book corpus.

**Table 1.** Book corpus (training). Lower is better for SFB, row jumps, and cost.

| Metric | QWERTY-Az | PÜŞUD | QWERTY+6 | Optimal |
|---|---|---|---|---|
| Home row % | 43.72 | 59.59 | 58.76 | 68.04 |
| Top row % | 35.32 | 25.65 | 29.10 | 19.00 |
| Bottom row % | 20.96 | 14.76 | 12.14 | 12.97 |
| Left hand % | 43.79 | 45.37 | 45.37 | 49.60 |
| Little fingers % | 28.93 | 5.75 | 11.25 | 14.01 |
| Same-finger bigrams % | 7.76 | **14.48** | 4.17 | 1.17 |
| Hand alternation % | 50.31 | 52.22 | 72.81 | 80.00 |
| Row jumps % | 9.31 | 3.38 | 1.69 | 0.58 |
| Cost A | 2.29 | 1.80 | 1.45 | 1.16 |
| Cost B (ms) | 170.5 | 161.7 | 153.8 | 147.2 |

QWERTY-Az has a low home-row share, a high little-finger load, frequent row jumps, and alternates hands on only half of the bigrams. The optimised layout shows how much better a layout can be on all of these at once. The remaining sections ask how much of this difference a few swaps recover, at what relearning cost, and how the result compares with PÜŞUD.

### 4.2 Six swaps

Greedy search from QWERTY-Az selects, in order: f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i, g↔r, h↔o, f↔ö, g↔t, e↔j, b↔v. The sequence is the same whether the search uses the 600 most frequent bigrams (99.6% of the bigram mass) or all bigrams.

Figure 2 (`fig_kcurve`) shows cost and SFB as a function of *k* on all three corpora:

- **Three swaps beat PÜŞUD.** QWERTY+3 already has a lower cost A than PÜŞUD on books and Wikipedia; on comments, two swaps suffice. Under cost B, three swaps suffice on every corpus.
- **Six swaps close most of the gap.** QWERTY+6 closes 74.5% (books), 70.2% (comments), and 72.9% (Wikipedia) of the cost-A gap between QWERTY-Az and the cost-A optimum. Under cost B it closes 60.2%, 55.9%, and 60.2% of the gap between QWERTY-Az and the cost-B optimum.
- **Returns diminish gradually, without a sharp knee.** Twelve swaps close 89.1% (books).
- **Under measured costs, more swaps can hurt.** The measured cost is lowest at *k* = 10 on books and Wikipedia and at *k* = 9 on comments; QWERTY+11 and QWERTY+12 are slightly worse than QWERTY+10 on every corpus.
- **SFB does not fall monotonically.** The third swap (j↔ə) moves *ə* to the right index finger. This temporarily raises SFB from 4.41% to 7.84%, while the cost still falls through better rows and alternation.

**Which bigrams change.** QWERTY+6 removes 62 same-finger bigram types, accounting for 5.79% of the text (most frequent: *ki, un, aq, qa, ik, nu*). It creates 60 new ones, accounting for 2.20% (*ha, ah, fə, fi*). The net reduction of 3.59 percentage points equals the drop in SFB from 7.76% to 4.17%.

### 4.3 How good is the greedy sequence?

Table 2 compares the greedy layouts with the best *k*-swap layouts (Section 3.6; `results/kswap_optimal.csv`).

**Table 2.** Greedy versus best *k*-swap layouts on books. "Share" is the greedy gain over QWERTY-Az as a percentage of the best gain.

| *k* | Greedy C_A | Best C_A | Share | Greedy C_B (ms) | Best C_B (ms) | Share |
|---|---|---|---|---|---|---|
| 1 | 2.0295 | 2.0295 | 100.0% | 162.80 | 162.80 | 100.0% |
| 2 | 1.8290 | 1.8290 | 100.0% | 158.27 | 158.27 | 100.0% |
| 3 | 1.6953 | 1.6953 | 100.0% | 155.86 | 155.36 | 96.7% |
| 4 | 1.6000 | 1.6000 | 100.0% | 153.68 | 152.89 | 95.5% |
| 5 | 1.5203 | 1.5096 | 98.6% | 151.47 | 150.66 | 95.9% |
| 6 | 1.4461 | 1.4309 | 98.2% | 150.27 | 149.50 | 96.3% |
| 7 | 1.3927 | 1.3775 | 98.3% | 149.17 | 148.33 | 96.2% |
| 8 | 1.3517 | 1.3415 | 98.9% | 148.46 | 147.64 | 96.4% |
| 9 | 1.3275 | 1.3145 | 98.7% | 148.00 | 147.02 | 95.8% |
| 10 | 1.3086 | 1.2852 | 97.7% | 147.64 | 146.63 | 95.8% |
| 11 | 1.2948 | 1.2533 | 96.0% | 147.27 | 146.03 | 94.9% |
| 12 | 1.2812 | 1.2323 | 95.4% | 146.89 | 145.31 | 93.7% |

*Rows k ≤ 3 are exact optima; larger k are best found. The C_B columns compare greedy search under cost B with the best k-swap layout under cost B; they do not refer to QWERTY+6.*

- **Greedy is optimal for small k.** Under cost A, the greedy layouts are the exact optima for *k* ≤ 3, and no better four-swap layout was found (16 of 16 runs). In particular, QWERTY+3, which already beats PÜŞUD, cannot be improved with three swaps.
- **The loss at k = 6 is small.** The best six-swap layout found (f↔n, a↔k, e↔m, h↔ə, i↔j, y↔ü; 13 of 16 runs) has cost A 1.4309 against 1.4461 for QWERTY+6. Greedy thus attains 98.2% of the attainable six-swap gain. Across *k* = 1…12, greedy attains at least 95.4% under cost A and at least 93.7% under cost B.
- **Same letters, different pairing.** The best six-swap layout moves exactly the same 12 letters as QWERTY+6, paired differently. On books it has practically the same measured cost (153.82 ms for both; difference < 0.01 ms) and a lower SFB (3.52% vs 4.17%), but more row jumps (1.82% vs 1.69%). On comments and Wikipedia its measured cost is 0.5–1.2 ms lower (`results/kswap_best6.csv`).
- **The best layouts are not nested.** The best five-swap layout keeps j↔ə; the best six-swap layout drops it and adds h↔ə and i↔j. A typist moving from the best three-swap to the best six-swap layout would have to undo a swap already learned. Greedy layouts are nested by construction, so QWERTY+3 → QWERTY+6 is a staged transition in which every learned swap is kept.

We therefore keep QWERTY+6 as the proposal. Its loss against the best six-swap layout appears only under the uncalibrated cost A and is about 1%. The two layouts are tied under measured costs on the corpus used for selection, and QWERTY+6 offers a staged adoption path.

### 4.4 Relearning burden, the Pareto front, and a same-hand alternative

Twenty of the 32 letter keys keep their position in QWERTY+6. The 12 moved letters, however, include the three most frequent ones (*a*, *ə*, *i*) and account for 52.10% of keystrokes on books (51.34% on comments, 52.15% on Wikipedia; `results/moved_letters.csv`). For PÜŞUD the share is 95.87%. How far the letters move matters as well (Table 3).

**Table 3.** Relearning burden relative to QWERTY-Az and performance, books. Burden columns are percentages of all keystrokes; displacement is the mean over relocated keystrokes, in key widths.

| Layout | Relocated letters | Relocated % | Same finger % | Same hand % | Other hand % | Displacement | SFB % | Alternation % | Cost A | Cost B (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| QWERTY+6 | 12 | 52.10 | 0.00 | 20.64 | 31.46 | 4.23 | 4.17 | 72.81 | 1.4461 | 153.82 |
| Same-hand +6 | 12 | 50.07 | 19.32 | 30.76 | 0.00 | 1.92 | 3.52 | 50.31 | 1.5270 | 159.36 |
| PÜŞUD | 30 | 95.87 | 22.27 | 52.33 | 21.27 | 2.88 | 14.48 | 52.22 | 1.8043 | 161.67 |
| Optimal | 30 | 91.48 | 11.40 | 26.23 | 53.85 | 4.51 | 1.17 | 80.00 | 1.1573 | 147.17 |

*"Same hand" means the same hand but another finger.*

- **QWERTY+6 moves letters far.** Four of its six swaps (f↔n, a↔k, m↔ü, e↔y) exchange letters between the hands, so 31.46% of keystrokes move to the other hand, with a mean displacement of 4.23 keys. Much of its gain comes from this: hand alternation rises from 50.31% to 72.81%.
- **Swaps are not the cheapest burden.** Figure 3 (`fig_tradeoff`) plots cost against the share of relocated keystrokes, with the Pareto front. Measured by that share, QWERTY+6 lies off the front: a layout optimised for the trade-off reaches cost A 1.3493 with 49.60% of keystrokes relocated, against 1.4461 for QWERTY+6, and cost B 147.62 ms with 45.80% relocated, against 153.82 ms. The front layouts achieve this by moving more letters (17 and 13) that are individually rarer. Which measure of burden matters more, the number of moved letters or the share of keystrokes they carry, cannot be decided in simulation; the planned user study tests only QWERTY+6, so answering it requires a study that compares layouts with different burden profiles. Under the swap count, QWERTY+6 is close to the best (Section 4.3).
- **Is the front comparison fair?** The front layouts were optimised on books for the cost they are plotted against, whereas QWERTY+6 was selected with cost A. We therefore evaluate both front points on all corpora and under every cost model (`results/pareto_eval.csv`). The cost-A front point reaches its layout with 15 swaps rather than six. It is also better than QWERTY+6 under cost B (1.2–2.3 ms) and raw cost C (4.9–6.6 ms) on every corpus, but slightly worse under practice-adjusted C (0.4–1.3 ms). The cost-B front point (13 letters, 12 swaps) is worse than QWERTY+6 under cost A and under practice-adjusted C on every corpus, and so is the greedy six-swap layout chosen with cost B under cost A: their advantage is specific to cost B.
- **Why we keep QWERTY+6.** The cost-A front layout is better than QWERTY+6 under costs A and B and raw C, and we do not hide this. Its advantage disappears, however, under practice-adjusted C, the only measured model that compares layouts at equal practice and so describes long-term use. It also moves 17 letters instead of 12, which means 17 keys to relabel and to keep apart from QWERTY-Az, and it cannot be reached in nested stages. We therefore keep QWERTY+6 as the proposal and report the front layout as a comparison.
- **The same-hand alternative.** Restricting the greedy search to same-hand swaps gives j↔n, k↔ə, f↔r, a↔d, u↔ç, g↔t. No letter changes hands, the mean displacement is 1.92 keys, and 19.32% of keystrokes stay on the same finger. It has a lower same-finger rate than QWERTY+6 (3.52% against 4.17%) and a home-row share of 59.74%, but hand alternation cannot change (50.31%) and the little fingers keep 16.60% of the load. It gains less: same-hand +6 reaches cost A 1.5270 and cost B 159.36 ms, against 1.4461 and 153.82 ms for QWERTY+6. On the held-out corpora it has cost A 1.6102 (comments) and 1.5062 (Wikipedia), and cost B 160.43 and 159.12 ms.

PÜŞUD relocates almost all keystrokes and lies furthest from the front under both costs.

### 4.5 Trigram statistics

Table 4 reports the trigram statistics on books.

**Table 4.** Trigram statistics, books (% of within-word trigrams).

| Layout | SFS | SFS without SFB | Two-key rolls | Trigram alternation | One-hand rolls | Redirects |
|---|---|---|---|---|---|---|
| QWERTY-Az | 8.68 | 8.26 | 40.70 | 25.76 | 3.18 | 14.75 |
| PÜŞUD | 12.11 | 9.60 | 30.25 | 28.68 | 3.43 | 10.25 |
| QWERTY+6 | 15.24 | 15.07 | 32.21 | 51.30 | 0.93 | 5.31 |
| Same-hand +6 | 12.74 | 12.63 | 43.77 | 25.76 | 4.72 | 16.46 |
| Optimal | 10.48 | 10.46 | 31.11 | 60.87 | 0.08 | 2.88 |

- **QWERTY+6 trades same-finger bigrams for skipgrams.** Its SFS rate (15.24%) is the highest of all layouts, against 8.68% for QWERTY-Az and 12.11% for PÜŞUD. The same pattern holds on comments and Wikipedia (`results/trigram_metrics.csv`). A skipgram leaves one keystroke of time for the finger to move, so it is usually considered less costly than a same-finger bigram.
- **Measured skipgram time.** In the cost-C data we measured the interval from *a* to *c* in 21,248,220 key triples *a x c*. Same-finger skipgrams are not slower than others: their median is 286 ms, against 303 ms for other skipgrams, and with key effects and geometry held fixed the same-finger factor is 0.962 (0.979 with the practice term). In typing time, therefore, the higher skipgram rate of QWERTY+6 carries no measurable penalty; effects on comfort or strain are not captured.
- **Why its skipgrams are cheap.** In QWERTY+6, 86.33% of same-finger skipgrams have their middle letter on the other hand (QWERTY-Az 52.70%, PÜŞUD 56.00%), so the finger can move while the other hand types. In the cost-C data, a middle key on the other hand speeds up any skipgram: with key effects and geometry held fixed, its factor is 0.928. The same-finger factor stays close to 1 once the middle hand is controlled: 0.968 with the middle hand as a covariate, 0.987 among skipgrams whose middle key is on the other hand, and 0.947 among those on the same hand. The speed of QWERTY+6's skipgrams therefore comes from the alternating middle letter, and the shared finger adds no measurable cost.
- **Fewer redirects.** QWERTY+6 cuts redirects from 14.75% to 5.31%, because more trigrams alternate hands (51.30% against 25.76%).
- **A conservative scenario.** Ignoring this evidence, when cost A is extended by a skipgram penalty w · 3.0 per skipgram (counting skipgrams that are not also same-finger bigrams), QWERTY+6 stays below PÜŞUD for w = 0.25, 0.5 and 1.0 on every corpus; with w = 1, a skipgram costs as much as a same-finger bigram.

### 4.6 Comparison with the national standard

**What PÜŞUD achieves.** PÜŞUD meets its design goal. It raises the home-row share from 44% to 60% and almost removes little-finger load (5.75%).

**What it costs.** It also nearly doubles the same-finger rate, to 14.48% against 7.76% for QWERTY-Az. The largest contributors are *ar* (1.82% of all bigrams), *ən* (1.40%), *da* (1.32%), *mə* (1.14%), *ra* (0.89%), and *rd* (0.70%).

**The cause.** Figure 4 (`fig_finger_load`) shows the mechanism. In PÜŞUD the left index finger types 30.4% of all letters and the right index finger 27.9%. In QWERTY-Az these shares are 15.7% and 18.0%.

**Why the design criterion did not prevent it.** 85.7% of PÜŞUD's same-finger bigrams pair a vowel with a consonant (books; 87.4% on comments, 85.2% on Wikipedia). This follows from the base-model rule of placing consonants around vowels: on the home row, the key next to a vowel is often typed by the same index finger (*a* and *r*, *ə* and *n*). The *K*₂ + *K*₃ criterion could only choose among about 500 variants of this base model, evaluated on a 120,000-letter text.

**The reported gain.** With cost B we estimate PÜŞUD's gain over QWERTY-Az at 5.2% (161.7 against 170.5 ms), against the 14.5% that its designers reported over QWERTY. The two numbers are not directly comparable: Abbasov et al. (2009) do not specify which QWERTY variant they compared with, and they used their own finger-speed model and a 120,000-letter text, whereas we use the İşeri–Ekşioğlu costs and QWERTY-Az on our corpora.

**The *lər*/*lar* keys.** Windows omits the two suffix keys of the original design. We model them by typing every *lər* or *lar* inside a word with one thumb press, which removes these letters and the bigrams around them from the statistics (`pusud_original.py`). The keys cover 4.44% of letters on books. PÜŞUD's same-finger rate barely changes (14.48% → 14.28%). Its costs (1.837 and 162.1 ms) stay above those of QWERTY+6 without the keys (1.446 and 153.8 ms), and the same holds on all three corpora. Giving the keys to every layout leaves the ranking unchanged. This model does not credit the keystrokes saved by typing three letters with one press.

**Effect on cost.** Despite the same-finger penalty, PÜŞUD has a lower cost than QWERTY-Az under costs A and B. Its row and finger gains outweigh the penalty. QWERTY+6 obtains a similar home-row share (58.76%) without the penalty. PÜŞUD keeps two advantages over QWERTY+6: a slightly higher home-row share and about half the little-finger load (5.75% against 11.25%), which matters for strain.

### 4.7 Cost model B: measured digraph costs

**Table 5.** Mean inter-key time (ms) under the measured digraph costs of İşeri and Ekşioğlu (2015). The Optimal (B) row is optimised for this cost on books.

| Layout | Books | Comments | Wikipedia |
|---|---|---|---|
| QWERTY-Az | 170.5 | 170.0 | 169.6 |
| PÜŞUD | 161.7 | 162.5 | 162.1 |
| QWERTY+6 | 153.8 | 155.4 | 154.0 |
| Optimal (cost A) | 147.2 | 148.4 | 148.0 |
| Optimal (cost B) | 142.8 | 143.9 | 143.7 |

**Ranking and effect size.** The ranking is identical in every corpus and under the B′ variant. QWERTY+6 is 7.1–8.1 ms faster per keystroke than PÜŞUD, i.e. 4.4–5.0% of PÜŞUD's mean inter-key time. The paired 95% CIs are narrow (books: −7.85 ms [−7.88, −7.81]).

**Agreement between the two optima.** The layout optimised for cost A ranks second under cost B. The layout optimised for cost B scores 1.295 under cost A (books), between the cost-A optimum (1.157) and QWERTY+6 (1.446). The two cost models therefore agree on the layouts compared here. Across random layouts, however, the agreement is only moderate (Section 4.9).

**Robustness of the choice of swaps.** Greedy search under cost B picks a different set of six swaps: a↔l, k↔ə, f↔r, ü↔ş, j↔k, e↔ğ. That layout is better under cost B (150.3 ms on books). Under cost A, however, it scores 1.779 / 1.887 / 1.805 against PÜŞUD's 1.804 / 1.914 / 1.779, so it loses to PÜŞUD on Wikipedia. QWERTY+6, by contrast, beats PÜŞUD under costs A and B on all corpora. So do the best six-swap layouts found for either cost model (Section 4.3), so this robustness is not unique to QWERTY+6; it is the greedy choice under cost B that is fragile.

### 4.8 Cost model C: inter-key times of English typists

Table 6 reports cost C (Section 3.5).

**Table 6.** Mean inter-key time (ms) under cost C: raw medians and practice-adjusted.

| Layout | Raw, books | Raw, comments | Raw, Wikipedia | Adjusted, books | Adjusted, comments | Adjusted, Wikipedia |
|---|---|---|---|---|---|---|
| QWERTY-Az | 190.53 | 185.10 | 185.59 | 205.69 | 202.75 | 203.86 |
| PÜŞUD | 182.80 | 184.69 | 182.07 | 187.57 | 187.71 | 187.16 |
| QWERTY+6 | 184.92 | 184.09 | 182.61 | 179.25 | 178.69 | 179.26 |
| Same-hand +6 | 190.96 | 188.90 | 190.42 | 190.17 | 191.47 | 190.19 |
| Optimal (cost A) | 174.60 | 173.72 | 174.34 | 176.99 | 176.87 | 177.50 |
| Optimal (cost B) | 174.48 | 175.02 | 175.14 | 177.24 | 177.35 | 177.46 |

- **Raw C: QWERTY+6 and PÜŞUD are close.** PÜŞUD is ahead on books and Wikipedia, QWERTY+6 on comments; the differences are within 2.12 ms. Both optimised layouts are clearly best, and QWERTY+6 is ahead of QWERTY-Az on every corpus.
- **Filled cells matter.** The filling model's median error on observed cells (19.9 ms) is larger than every difference between QWERTY+6 and PÜŞUD under raw C. Filled cells carry 27.97% of QWERTY+6's bigram mass on books, against 21.18% for PÜŞUD and 13.03% for QWERTY-Az. Under the four other filling rules, QWERTY+6 is ahead of PÜŞUD on every corpus; over all five rules and three corpora it is ahead in 13 of 15 cases, with differences between −2.12 and 3.38 ms (`results/cost_c.csv`).
- **The model-free check agrees with raw C.** In the stratified comparison, PÜŞUD is ahead on books and Wikipedia and QWERTY+6 on comments. This check covers only the bigrams on observed cells: 72.03–76.07% of QWERTY+6's mass and 78.82–81.50% of PÜŞUD's.
- **Practice-adjusted C reproduces the ranking of costs A and B** on every corpus: Optimal < QWERTY+6 < PÜŞUD < QWERTY-Az. QWERTY+6 is 7.9–9.0 ms faster than PÜŞUD.
- **The same-hand alternative does not beat PÜŞUD under cost C.** It is behind PÜŞUD under raw C and under the main adjusted version on every corpus.
- **Agreement with the other models is weak.** Over random layouts on books, raw C correlates with cost A at ρ = 0.28–0.49 and with cost B at ρ = 0.47–0.53 (`results/cost_c_agreement.csv`).

We read the two versions as answers to different questions. Raw C describes the first weeks after a switch, when English QWERTY habits still dominate; it favours layouts that keep frequent Azerbaijani bigrams on key pairs that English typists practise often. Practice-adjusted C describes the motor cost once a layout has been practised as much as QWERTY. Under the first reading, QWERTY+6 and PÜŞUD are tied; under the second, QWERTY+6 is clearly ahead. The raw version can thus also be read as a further measure of the relearning burden of Section 4.4.

### 4.9 Sensitivity to penalty weights and model uncertainty

We varied the weights of cost A over a 3 × 3 × 3 grid: same-finger penalty ∈ {1, 3, 5}, same-hand penalty ∈ {0, 0.3, 0.6}, and row-jump penalty ∈ {0, 1.5, 3}.

- **The ranking never changes.** In all 27 settings and all three corpora (81/81), the order is Optimal < QWERTY+6 < PÜŞUD < QWERTY-Az.
- **The margin stays positive.** The cost margin of QWERTY+6 over PÜŞUD ranges from 0.050 to 0.666. It is smallest when bigram penalties are weakest (1, 0, 0), where PÜŞUD's home-row advantage dominates.

**Uncertainty in the cost models.** The bootstrap CIs in Section 4.10 cover corpus sampling only. To probe model uncertainty, we perturbed both models 1,000 times per setting (`robustness.py`, seed 42):

- **Cost B.** Each cell of the İşeri–Ekşioğlu matrix was multiplied by independent log-normal noise. With σ = 0.10, the full ranking held in every draw on every corpus. With σ = 0.20, QWERTY+6 beat PÜŞUD in 97.7–99.4% of draws.
- **Cost A.** Independent normal noise was added to the hand-set base efforts. With σ = 0.5, the full ranking held in every draw. With σ = 1.0, QWERTY+6 beat PÜŞUD in 99.9–100% of draws.
- **Agreement between the models.** Over random layouts, the two costs correlate only moderately on books: Spearman ρ = 0.55–0.69, depending on how the layouts are sampled (`results/cost_agreement.csv`). The models agree on the ranking of the layouts compared here, not on every detail.

**The same-hand alternative is less robust.** Same-hand +6 beats PÜŞUD under cost A in all 27 weight settings on every corpus, and under B′. Its measured-cost margin is small, however (2.0–3.0 ms), and under noise on cost B it wins in only 86.9–95.0% of draws at σ = 0.10 and 69.9–81.0% at σ = 0.20 (`results/samehand_robustness.csv`). Under cost-A noise with σ = 1.0 it wins in 97.0–98.2% of draws. Under cost C it does not beat PÜŞUD (Section 4.8). Its advantage over PÜŞUD therefore depends on the cost model.

### 4.10 Generalisation across registers

Table 7 compares the books corpus (training) with the two held-out corpora.

**Table 7.** Held-out corpora (layouts designed on books).

| Metric | Corpus | QWERTY-Az | PÜŞUD | QWERTY+6 | Optimal |
|---|---|---|---|---|---|
| Same-finger % | Comments | 8.24 | 14.52 | 4.31 | 1.30 |
| Same-finger % | Wikipedia | 7.73 | 14.13 | 4.69 | 1.38 |
| Home row % | Comments | 40.85 | 55.21 | 54.32 | 64.36 |
| Home row % | Wikipedia | 43.29 | 60.07 | 58.86 | 67.54 |
| Cost A | Comments | 2.29 | 1.91 | 1.55 | 1.23 |
| Cost A | Wikipedia | 2.27 | 1.78 | 1.47 | 1.17 |

All rankings carry over from books. QWERTY+6's same-finger rate on the held-out corpora (4.31%, 4.69%) stays close to its training value (4.17%).

**Statistical uncertainty.** The bootstrap intervals (Section 3.8; Figure 5, `fig_sfb`) cover corpus sampling only (for model uncertainty see Section 4.9). Bootstrap intervals within a corpus are narrow: about ±0.01–0.07 percentage points for SFB and ±0.001–0.004 for cost A. Every paired difference between layouts excludes zero, with one exception: on books, QWERTY+6 and PÜŞUD have the same left-hand share (difference 0.00 points, 95% CI [−0.04, 0.04]). The differences that exclude zero include PÜŞUD's advantages over QWERTY+6:

- home row: +0.83 points on books, 95% CI [0.81, 0.86];
- little-finger load: −5.50 points on books, CI [−5.53, −5.48].

Variation **between** registers (e.g. QWERTY+6 SFB 4.17 / 4.31 / 4.69) is much larger than sampling noise within a register. Robustness across registers is therefore the relevant test.

### 4.11 How good are the optima?

**The original annealing result was not optimal.** An earlier optimum was found with 4 short annealing runs (60 k iterations, top-600 bigrams), with cost A 1.182 on books. It is not even a 2-opt local optimum: a single pass of pair swaps reduces it to 1.159.

**Improved search.** The longer search (Section 3.6) found a layout with cost 1.15725. Four of the 16 SA runs reached it, and 14 of the 16 independent ILS runs from random starts reached the same permutation. No lower value was found. For cost B, 6 of 8 SA runs and all 16 ILS runs reached the same layout (142.80 ms).

We report these as best-known solutions. With *n* = 32, optimality cannot be proven.

## 5. The minimal-change proposal

We propose QWERTY+6 as a practical revision of QWERTY-Az:

- **Smaller change.** Six pair swaps move 12 letters. Digits, punctuation, AltGr symbols (@, ₼), and the i/İ, ı/I case pairs are unchanged. The moved letters still account for 52% of keystrokes, so the relearning burden is smaller than PÜŞUD's (96%) but not small, and 31.46% of keystrokes change hands. Measured by the share of relocated keystrokes rather than by the number of swaps, layouts that move more, rarer letters are more efficient (Section 4.4).
- **Captures most of the benefit.** It obtains 56–75% of the improvement available from a completely re-optimised layout: 56–60% relative to the cost-B optimum and 70–75% relative to the cost-A optimum, depending on register.
- **Near-optimal for six swaps, and staged.** It attains 98.2% of the cost-A gain of the best six-swap layout found (Section 4.3). Its first three swaps form the exact best three-swap layout, so adoption can proceed in two stages without undoing a learned swap.
- **Outperforms the standard under costs A and B; tied under raw cost C.** Under costs A and B, every weight setting, and every corpus, it outperforms the national standard PÜŞUD, which relocates 30 of the 32 letters (only *o* and *ü* stay in place). Under the English inter-key times of cost C the two are close before practice is accounted for, and QWERTY+6 is ahead after (Section 4.8).
- **An alternative for easier relearning.** Same-hand +6 keeps every letter on its hand and less than halves the mean displacement (1.92 against 4.23 keys). It gives up part of the gain, and its advantage over PÜŞUD depends on the cost model. Whether the easier relearning outweighs the smaller gain can only be decided by a user study.

**Availability.** We provide QWERTY+6 for Windows (MSKLC source derived from KBDAZEL), Linux (xkb symbols including `az(latin)`), and macOS (`.keylayout`). Shortcut keys follow the letters. Each file was compiled and checked with its platform's own tools (Microsoft `kbdutool`, `xkbcli`, and Apple's keylayout DTD), and the compiled tables reproduce the intended letter positions. The Windows layout was also installed on a Windows 11 machine and verified by typing through the operating system's input path. The Linux and macOS files have not been tested on installed systems.

**Next step: a user study.** Simulation results must be confirmed in a user study. We pre-specify a within-subject protocol with seven sessions: a QWERTY-Az baseline (session 0), five QWERTY+6 training sessions, and a QWERTY-Az re-test. There are two primary, mechanistic hypotheses: inter-key intervals of the 62 bigram types that stop being same-finger (class A) should shorten relative to bigrams with moved letters whose same-finger status does not change (class M) (H1), and those of the 60 types that become same-finger (class B) should lengthen relative to class M (H1b). Stimulus sets are balanced for bigram distribution and same-finger rate and follow the conventions of MacKenzie and Soukoreff (2003); errors are measured with the total error rate of Soukoreff and MacKenzie (2003).

Applying practice-adjusted cost C to the stimulus sets, the median log(IKI_A/IKI_M) contrast is expected to change by −0.101 from session 0 to session 5, which includes the change of key positions as well as of same-finger status. Raw C and cost B predict larger changes (−0.311 and −0.223). In the cost-C data, same-finger bigrams are 43% slower than other bigrams before any adjustment, and the same-finger term alone adds 7% once key positions and distances are held fixed. In simulations of the full protocol (log-time noise 0.55, as in the cost-C data), the practice-adjusted prediction corresponds to a mean coefficient of −0.163 in the primary test described below. The practice-adjusted figures describe typists at equal practice, and all predictions assume that letter positions are already known; in session 5 the layout is still new, and recalling letter positions may mask part of the effect. We set the smallest effect of interest at a coefficient of −0.05 (log units), that is, class-A bigrams becoming 10.9 ms faster relative to class M, or 31% of the simulated prediction on the same scale; it is a mechanism criterion, not a practical speed gain.

We first planned a participant-level *t*-test on the change of the median log-ratio. Simulations showed two problems. With test sentences only, its power for a change of −0.05 was 0.35–0.37 at *n* = 25 and 0.47–0.53 at *n* = 40 (about 71 participants for 0.80 power). Moreover, the contrast depends on which bigrams fall into the stimulus sets: with the layout unchanged, it rejected the null in up to 26.8% of simulations, depending on the set pair. The primary test is therefore a linear mixed model of log inter-key interval with crossed random effects for participants and bigrams, including a by-bigram slope for session; with a *t* reference distribution (n − 1 degrees of freedom) its false-positive rate stayed at or below 5.2% (a normal reference distribution reached 6.8%). Two fixed additions raise its power without lengthening the training sessions: the first 25 practice sentences of session 5, which are the same for all participants, and a 25-sentence baseline block in session 0, chosen to match session 5 in class-A and class-M bigram types.

The sample is two-stage group-sequential: an interim analysis at 25 valid participants and a final analysis at 40, with Lan–DeMets O'Brien–Fleming-type α spending (nominal two-sided *p* thresholds 0.0132 and 0.0450). In simulations (400 runs per scenario), the design stops at *n* = 25 in 98.0–98.5% of runs at the predicted effect; at the smallest effect of interest it has power 0.775–0.807 with an expected *n* of 35.2–35.3 (fixed *n* = 25: 0.603–0.632; fixed *n* = 40: 0.792–0.823); under the null, its overall false-positive rate is 0.030. The interpretation is fixed in advance: H1 is supported if the coefficient is negative and *p* is below the threshold of the stage; the design stops early only for efficacy, so at the interim analysis any other result means that recruitment continues to *n* = 40. At the final analysis, a result that is not supported counts as evidence against an effect of interest if the lower limit of the 90% confidence interval lies above −0.05 (one-sided equivalence test at α = .05), and as inconclusive otherwise. A pilot with 5–8 participants (sessions 0–2) will check the protocol and measure the duration of session 0 and the share of candidates who meet the inclusion criteria; its effect size is reported descriptively but not used to choose *n*.

## 6. Limitations

- **Cost models.** Cost A is not calibrated on Azerbaijani typists. Cost B transfers measurements from seven participants in Turkey, ignores stroke direction, and derives its alternating-hand costs rather than measuring them. Cost C uses English typing; it fills sparse cells with a model, and its practice adjustment was added after we saw the raw results. Over random layouts the models correlate only moderately (A–B: ρ = 0.55–0.69) or weakly (C: ρ = 0.28–0.53). They agree on the ranking of QWERTY+6 and PÜŞUD under A, B and practice-adjusted C, but not under raw C. The model-independent statistics (rows, SFB, alternation, trigrams) do not depend on any of them.
- **Skipgrams.** QWERTY+6 has the highest same-finger skipgram rate of the layouts studied. In English typing data same-finger skipgrams cost no extra time, but their effect on comfort and strain is not measured here.
- **Relearning burden.** Our burden measures (relocated share, change of finger or hand, displacement, swap count) are plausible proxies, not measured learning costs, and they rank layouts differently (Section 4.4).
- **Scope.** Only the 32 letters are modelled. Digits, punctuation, Shift, and space are not. The analysis assumes touch typing; it says nothing about two-finger or mobile typing.
- **Corpora.** The book corpus has lost its book identifiers, so bootstrap units are sentences. Capital *I* is mapped to *ı* by Azerbaijani case rules, but in comments it often stands for *İ* typed on an English keyboard; mapping it to *i* instead changes no metric by more than 0.09 points. Register differences may partly reflect current keyboard habits rather than language alone: informal writers often type *e* or *a* for *ə*, which is on an awkward key in QWERTY-Az.
- **Adoption and interference.** No user study has been conducted yet. Typing speed after relearning, and the adoption barrier itself, remain open. Typists who switch between QWERTY+6 and QWERTY-Az on shared computers may suffer interference on exactly the 12 moved keys; two near-identical layouts may be harder to keep apart than two very different ones. The planned QWERTY re-test (session 6) measures part of this cost. Physical keyboards remain the norm in offices, education, and administration, but much everyday text is typed on phones, which this study does not cover.

## 7. Conclusion

Six swaps applied to the layout Azerbaijani typists already know remove most of QWERTY-Az's inefficiencies in simulation. The resulting layout closes 70–75% of the gap to an optimised layout under cost A and 56–60% under cost B, is close to the best six-swap layout, and outperforms the national standard PÜŞUD on three registers under both of these cost models and across all tested weightings. Under the inter-key times of English typists the two are tied until English practice is accounted for. The relearning burden is concentrated in letters that change hands; a same-hand alternative avoids this at the price of part of the gain, and layouts that move more but rarer letters reach lower cost for the same share of relocated keystrokes, at the price of more swaps. QWERTY+6 trades same-finger bigrams for same-finger skipgrams, which in English typing data cost no extra time. PÜŞUD places frequent letters well, and its designers did count same-finger sequences, but their base model placed consonants around vowels on the index fingers. The resulting index-finger overload doubles the same-finger bigram rate compared with QWERTY-Az. For language communities whose national layouts have not been adopted, minimal-change revisions of QWERTY may be a more realistic path than complete redesigns, provided that a user study confirms that relearning and interference costs are acceptable.

## Reproducibility and data availability

**Code.** All code and processed data are available at [TODO: repository URL]. `python run_all.py --prep` regenerates every number and figure in this paper; on a 16-core machine the full run takes about 2 h 36 min, most of it in the power simulations of the user-study design (`power_sim.py`). All random seeds are fixed.

**Licences.** The corpora are redistributed under their original licences (GPL-3.0, MIT, CC BY-SA 4.0). The digraph cost matrix is transcribed from İşeri and Ekşioğlu (2015); cite the original paper. The 136M Keystrokes data are free for non-commercial research with attribution (Dhakal et al., 2018); we do not redistribute them, and `data_prep.py` downloads them and verifies their hash.

## References

[TODO: format to the target venue's style. Bibliographic details were checked against Crossref, publisher or catalogue pages on 3–6 November 2026; full texts were not read for Wagner et al. (2003), Deshwal & Deb (2006), Nivasch & Azaria (2023), Klein (2026), David (1985) and Dhakal et al. (2018).]

- Abbasov, A. M., Hajiyev, A. H., & Afandiyev, G. J. (2009). Statistical approach for an optimal placement of the letters of different alphabets on a computer keyboard. *Applied and Computational Mathematics*, 8(1), 36–41.
- Aykac, Y. E. (2025). *Azerbaijani sentiment-labeled comment dataset* [Data set]. GitHub, commit 777fc5a. MIT licence. https://github.com/evrenaykac/SentimentLabeledComments
- AzStand (2023). *AZS standartları kataloqu* [Catalogue of AZS standards], entry AZS 495-2010. Azerbaijan Institute of Standardization. https://azstand.gov.az/upload/files/AZS%20-KATALOQ%202023(1).pdf
- Bi, X., Smith, B. A., & Zhai, S. (2010). Quasi-QWERTY soft keyboard optimization. *Proc. CHI 2010*, 283–286. https://doi.org/10.1145/1753326.1753367
- David, P. A. (1985). Clio and the economics of QWERTY. *American Economic Review*, 75(2), 332–337.
- Deshwal, P. S., & Deb, K. (2006). Ergonomic design of an optimal Hindi keyboard for convenient use. *Proc. IEEE World Congress on Computational Intelligence (WCCI 2006)*, Vancouver, 2187–2194.
- Dhakal, V., Feit, A. M., Kristensson, P. O., & Oulasvirta, A. (2018). Observations on typing from 136 million keystrokes. *Proc. CHI 2018*. https://doi.org/10.1145/3173574.3174220
- Dvorak, A., Merrick, N. L., Dealey, W. L., & Ford, G. C. (1936). *Typewriting Behavior*. American Book Company.
- Eggers, J., Feillet, D., Kehl, S., Wagner, M. O., & Yannou, B. (2003). Optimization of the keyboard arrangement problem using an ant colony algorithm. *European Journal of Operational Research*, 148(3), 672–686.
- Feit, A. M., Nancel, M., John, M., Karrenbauer, A., Weir, D., & Oulasvirta, A. (2021). AZERTY amélioré: Computational design on a national scale. *Communications of the ACM*, 64(2), 48–58. https://doi.org/10.1145/3382035
- Hajiyev, A. H., & Afandiyev, G. J. (2009). On theoretical and probabilistic and statistical approaches for finding the optimal keyboard layout. *Journal of Automation and Information Sciences*, 41(10), 65–70. https://doi.org/10.1615/JAutomatInfScien.v41.i10.50
- İşeri, A., & Ekşioğlu, M. (2015). Estimation of digraph costs for keyboard layout optimization. *International Journal of Industrial Ergonomics*, 48, 127–138. https://doi.org/10.1016/j.ergon.2015.04.006
- Klein, A. (2026). Optimizing comfortable keyboard layouts using human typing preferences and language-dependent n-grams: The Engram study. *International Journal of Human–Computer Interaction*, 1–30. https://doi.org/10.1080/10447318.2026.2665409
- Krzywinski, M. (2005–2026). *Carpalx: keyboard layout optimizer*. https://mk.bcgsc.ca/carpalx/ (accessed 3 November 2026)
- MacKenzie, I. S., & Soukoreff, R. W. (2003). Phrase sets for evaluating text entry techniques. *CHI '03 Extended Abstracts*.
- Malas, T. M., Taifour, S. S., & Abandah, G. A. (2008). Toward optimal Arabic keyboard layout using genetic algorithm. *Proc. 9th International Middle Eastern Multiconference on Simulation and Modeling (MESM 2008)*.
- Milli.az (2013, 8 November). Milli klaviatura işimizi asanlaşdıracaq? – Araşdırma [Will the national keyboard make our work easier? – Investigation]. https://news.milli.az/society/225118.html
- Nivasch, K., & Azaria, A. (2023). Keyboard layout optimization and adaptation. *International Journal on Artificial Intelligence Tools*, 32(5), 2360002. https://doi.org/10.1142/S0218213023600023
- Onsorodi, A. H. H., & Korhan, O. (2020). Application of a genetic algorithm to the keyboard layout problem. *PLOS ONE*, 15(1), e0226611.
- Oxu.az (2013, 29 October). Azərbaycanın milli klaviaturası – PÜŞUD [Azerbaijan's national keyboard – PÜŞUD]. https://oxu.az/iqtisadiyyat/azerbaycanin-milli-klaviaturasi-pusud
- Salthouse, T. A. (1984). Effects of age and skill in typing. *Journal of Experimental Psychology: General*, 113, 345–371.
- Soukoreff, R. W., & MacKenzie, I. S. (2003). Metrics for text entry research: an evaluation of MSD and KSPC, and a new unified error metric. *Proc. CHI 2003*.
- Wagner, M. O., Yannou, B., Kehl, S., Feillet, D., & Eggers, J. (2003). Ergonomic modelling and optimization of the keyboard arrangement with an ant colony algorithm. *Journal of Engineering Design*, 14(2), 187–208.
- Wikimedia Foundation (2023). *Azerbaijani Wikipedia, dump of 1 November 2023* (`wikimedia/wikipedia`, subset `20231101.az`) [Data set]. Hugging Face, revision b04c8d1. CC BY-SA 4.0. https://huggingface.co/datasets/wikimedia/wikipedia
- Yılmaz, A. E., & Çiçek, E. (2016). Optimized rearrangements of Turkish Q and F keyboards. *Hittite Journal of Science and Engineering*, 3(1), 23–28. https://doi.org/10.17350/HJSE19030000028
- Zeynalov, N. (2021). *Norvig's spell checker algorithm for Azerbaijani language* (book sentence corpus, `data/book_sentences_200k.txt`) [Data set]. GitHub, commit 9b90371. GPL-3.0. https://github.com/NijatZeynalov/Norvig-s-Spell-Checker-Algorithm-for-Azerbaijani-Language

## Appendix A. Base effort per key (cost model A)

| Row | Values by column (left to right) |
|---|---|
| Top (12) | 3.0, 2.0, 1.6, 1.8, 2.6, 3.0, 1.8, 1.6, 2.0, 3.0, 3.6, 4.2 |
| Home (11) | 1.6, 0.6, 0.2, 0.0, 1.0, 1.0, 0.0, 0.2, 0.6, 1.6, 2.4 |
| Bottom (9) | 3.2, 2.6, 2.0, 1.6, 2.8, 2.4, 1.6, 2.0, 2.6 |

## Appendix B. The same-hand alternative

```text
Same-hand +6 (j↔n, k↔ə, f↔r, a↔d, u↔ç, g↔t)
q ü e f g y ç i o p ö ğ
 d s a r t h n ə l ı k
  z x c v b j m u ş
```

## Figures (files in `results/figures/`)

1. `fig_key_heatmap` — letter frequency per key for the four main layouts (books).
2. `fig_kcurve` — cost A and same-finger rate vs. number of swaps *k*, three corpora, with PÜŞUD and Optimal reference lines.
3. `fig_tradeoff` — cost A and cost B vs. the share of keystrokes on relocated letters (books): greedy and same-hand swap sequences, the Pareto front, PÜŞUD and Optimal.
4. `fig_finger_load` — share of keystrokes per finger (books).
5. `fig_sfb` — same-finger bigram rate per layout and corpus with bootstrap 95% CIs.
