# Azerbaijani keyboard layouts: QWERTY-Az, PÜŞUD and QWERTY+6

Code, data and materials for a corpus-based comparison of Azerbaijani keyboard layouts.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24887170.svg)](https://doi.org/10.5281/zenodo.24887170) Archived on Zenodo: all versions https://doi.org/10.5281/zenodo.24887170; version 0.8 (journal submission) https://doi.org/10.5281/zenodo.25513440; version 0.7 https://doi.org/10.5281/zenodo.24892363; version 0.6 https://doi.org/10.5281/zenodo.24887171.

The national standard **PÜŞUD** (AZS 495-2010) has a same-finger bigram rate of 14.4% on the book corpus, about twice that of **QWERTY-Az** (7.7%), the default Azerbaijani keyboard in Windows. **QWERTY+6**, a research and simulation candidate rather than a recommended layout, keeps QWERTY-Az and swaps six letter pairs (`f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i`). This lowers the same-finger rate to 4.2%.

In simulation, QWERTY+6 (a candidate, not a proven best layout) has a lower modelled cost than PÜŞUD on three corpora (books, social-media and e-commerce comments, Wikipedia) under cost model A (a simplified effort model; all 27 penalty-weight settings tested) and under cost model B (hybrid digraph costs of İşeri & Ekşioğlu, 2015: measured same-hand cells, derived alternation cells), the latter only if hand alternation saves at least about 2 ms per bigram. Under cost C (inter-key times from 136M Keystrokes) with raw English timings, the comparison depends on how sparse cells are filled, and PÜŞUD is ahead when they are filled consistently with English pair frequency; QWERTY+6 is ahead only in an exploratory, post hoc frequency-standardised version. The first three swaps (QWERTY+3) are at least as robust a candidate as all six. Relearning and interference costs have not been measured.

Paper: *A few letter swaps for the Azerbaijani keyboard: A corpus-based simulation of gains, relearning burden, and comparison with the national standard*; master text [`paper/draft.md`](paper/draft.md). The journal version for the *International Journal of Industrial Ergonomics* (Elsevier, elsarticle) is built from it by `paper/ijie/build_ijie.py` into [`paper/ijie/`](paper/ijie/); an earlier PLOS ONE build is archived in [`paper/plos/`](paper/plos/). An earlier, shorter IEEE conference version is archived in [`paper/latex/`](paper/latex/).

## Reproduce

Requirements: Python ≥ 3.10 with `numpy`, `scipy`, `pandas`, `pyarrow`, `openpyxl`, `matplotlib`, and `statsmodels` (required by `tests/test_lmm.py`, a step of `run_all.py`, which checks the mixed model in `lmm.py`). Building the journal version also needs `pandoc` (≥ 3) and a LaTeX distribution with `pdflatex` and `bibtex`.

```bash
python -X utf8 run_all.py --prep
```

- **Run time.** About 5 h on 16 cores (measured 06.12.2026): about 26 min for the corpus analyses, 2 h 43 min for `power_sim.py` and 1 h 56 min for `study_design_checks.py`. `data_prep.py` also downloads the 136M Keystrokes archive (1.5 GB, non-commercial research licence with attribution); it is not redistributed.
- **What it does.** It downloads the corpora into `data/raw/` (pinned to fixed commits and verified by SHA-256) and regenerates every number in `results/` and every figure in `results/figures/`. This needs the two İşeri–Ekşioğlu tables, which are not included (see below); without them, the scripts that need them are skipped and their archived outputs in `results/` are kept.
- **Seeds.** All random seeds are fixed.
- **Logs.** Each script writes its output to `results/<script>_log.txt`.

| Script | What it does |
|---|---|
| `data_prep.py` | Downloads and prepares the three corpora |
| `analysis.py` | Computes all metrics for the four layouts on the three corpora |
| `kcurve.py` | Computes the k-swap curve (greedy swaps chosen on books) |
| `sensitivity.py` | Tests 27 penalty-weight settings |
| `bootstrap.py` | Computes bootstrap 95% CIs (paired) |
| `measured_cost.py` | Evaluates the layouts under the İşeri–Ekşioğlu hybrid digraph costs (cost B) |
| `sa_measured.py`, `sa_model.py` | Finds best-known optima (SA + 2-opt, verified by ILS) |
| `kswap_optimal.py` | Finds the best layout within k swaps of QWERTY-Az (exhaustive for k ≤ 3, ILS up to 12) |
| `robustness.py` | Perturbs both cost models (1,000 draws per setting), measures their agreement, and computes the keystroke share of moved letters |
| `pareto.py` | Pareto front of cost against the share of relocated keystrokes (cost A and cost B) |
| `trigram_metrics.py` | Trigram statistics: same-finger skipgrams, rolls, redirects; skipgram-penalty sensitivity |
| `dhakal_cost.py` | Cost model C from the 136M Keystrokes data (Dhakal et al., 2018): raw and frequency-standardised inter-key times, filling-rule sensitivity, stratified check |
| `power_sim.py` | Simulation-based power analysis of the user study: empirical anchor for the same-finger slowdown, the mixed-model test with practice and baseline data, and the two-stage sequential design (`power_sequential.csv`, `sesoi_calibration.csv`) |
| `lmm.py` | Crossed random-effects mixed model (REML) for the primary user-study test; checked against statsmodels by `tests/test_lmm.py` |
| `learning_burden.py` | Relearning burden relative to QWERTY-Az (relocated keystrokes, same finger / same hand / other hand, displacement) for the greedy and same-hand swap sequences, PÜŞUD and the best-found layout; robustness of the same-hand alternative |
| `pusud_original.py` | Compares with PÜŞUD's original design (Abbasov et al., 2009): checks that its Fig. 1 matches KBDAZST, the vowel–consonant share of PÜŞUD's same-finger bigrams, and all layouts with the original *lər*/*lar* suffix keys |
| `plots.py` | Draws the figures |
| `power_analysis.py`, `make_stimuli.py`, `make_baseline_block.py` | Prepare the user study: initial power analysis (superseded), stimulus sets, and the session-0 baseline block |
| `stimuli_attribution.py` | Lists the Wikipedia source article of every stimulus sentence (`docs/stimuli/sources.csv`, CC BY-SA 4.0 attribution) |
| `make_keyboards.py` | Writes the QWERTY+6 keyboard files |
| `make_typing_test.py` | Builds the typing-test app |
| `analyze_study.py` | Analyses the user-study data |
| `reviewer_checks.py` | Checks requested by the simulated five-reviewer panel: cost decompositions and break-even points, re-derived greedy swaps, cost-C variants, QAP lower bounds, extra layout metrics, hand alternation of the study's bigram classes |
| `revision_checks.py` | Checks requested by the later simulated review rounds: candidate layouts (QWERTY+2/+3/+6, same-hand +6, Pareto front point, national letters only), exhaustive continuations of QWERTY+3, random layouts with matched finger and row loads, cost-B alternation scenarios, finger loads, letters shared with US QWERTY |
| `study_design_checks.py` | Simulates the user study under a realistic null (hand alternation without a same-finger cost) with and without covariates |
| `paper/ijie/build_ijie.py` | Builds the journal manuscript (elsarticle LaTeX, PDF), highlights and figure files from `paper/draft.md` |
| `tests/check_paper_numbers.py` | Checks every number in the paper against `results/` (last step of `run_all.py`) |

## Keyboard files

QWERTY+6 for Windows (MSKLC), Linux (xkb) and macOS: see [`keyboards/README.md`](keyboards/README.md). The files were generated from the Windows "Azerbaijani Latin" layout and verified with each platform's own tools:

- **Windows:** compiled with Microsoft `kbdutool`; the DLL tables were read back by `tests/verify_kbd_dll.py`.
- **Linux:** compiled with `xkbcli`; checked by `tests/verify_xkb_keymap.py`.
- **macOS:** validated against Apple's TN2056 DTD by `tests/validate_keylayout.py`.

The Windows layout was also installed on Windows 11 and verified by sending physical scan codes to Notepad (`tests/verify_typing_notepad.py`). The Linux and macOS files have not yet been tested on installed systems.

## User study materials

- Protocol: [`docs/user_study_plan.md`](docs/user_study_plan.md)
- Preregistration text: [`docs/preregistration.md`](docs/preregistration.md)
- Ethics documents (in Azerbaijani): [`docs/ethics/`](docs/ethics/)
- Stimuli: [`docs/stimuli/`](docs/stimuli/)
- Typing test: [`study/typing_test.html`](study/typing_test.html). It is a single offline HTML file.
- Analysis: `analyze_study.py`. It is validated on simulated data by `tests/test_analyze_study.py`.

Participant data (`data/study/`) is excluded from the repository.

## Data and licences

| Data | Source | Licence |
|---|---|---|
| Book corpus (`data/book.txt`) | NijatZeynalov/norvig-s-spell-checker-algorithm-for-azerbaijani-language | GPL-3.0 |
| Comments (`data/comments.txt`) | evrenaykac/SentimentLabeledComments (Aykaç, 2025; see also Aykaç et al., 2026, IEEE Access, doi:10.1109/ACCESS.2026.3659042), original `.xlsx` | MIT |
| Wikipedia sample (`data/wiki.txt`, `docs/stimuli/`, `study/typing_test.html`) | wikimedia/wikipedia `20231101.az`; source article of each sentence in `docs/stimuli/sources.csv` | CC BY-SA 4.0 (see `docs/stimuli/README.md`) |
| Digraph costs (`data/iseri2015_*.txt`, not included) | Transcribed from Tables 3 and 6 of İşeri & Ekşioğlu (2015), *Int. J. Industrial Ergonomics* 48, 127–138 | Copyright of the original publisher; not redistributed (see below) |
| KBDAZEL definition (`data/raw/KBDAZEL_kbdlayout.info.klc`) | kbdlayout.info export of Windows `kbdazel.dll` | © Microsoft; used as reference |

The corpus files (`data/book.txt`, `data/comments.txt`, `data/wiki.txt`) are not stored in the repository: `data_prep.py` rebuilds them from the pinned sources and verifies their hashes. Only the small reference files `data/raw/KBDAZEL_kbdlayout.info.klc` and `data/raw/xkb_symbols_az` are included.

**İşeri–Ekşioğlu files.** Cost B uses Tables 3 and 6 of İşeri & Ekşioğlu (2015). Our transcription was included in versions 0.6 and 0.7; from version 0.8 it is not redistributed, because permission to share it could not be obtained. To reproduce cost B, enter the tables from the original paper in two UTF-8 text files (lines starting with `#` are comments; key numbers follow Fig. 1 of that paper: top row 1, 4, …, 28, 30, 32; home row 2, 5, …, 29, 31; bottom row 3, 6, …, 27):

- `data/iseri2015_table6_lower.txt`: the lower triangle of Table 6 (interkey times in ms), one line per key `i: v1 v2 … vi`, giving the values for keys 1…i;
- `data/iseri2015_table3.txt`: the 241 same-hand pairs of Table 3, one line per pair `i j m`.

`run_all.py` skips the scripts that need these files if they are missing (`NEEDS_ISERI`), and `measured_cost.py` warns if the entered values differ from the transcription used in the paper (it compares a SHA-256 digest of the numbers, ignoring comments and spacing). Some skipped scripts also compute results for costs A and C, so those outputs are not regenerated without the tables either.

The code is released under the MIT licence (`LICENSE`). Data files keep the licences of their sources.

## Citation

See [`CITATION.cff`](CITATION.cff).
