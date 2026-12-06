# Stimulus sentences: source and licence

The sentences in this folder (`stimuli.csv`, `practice.csv`, `baseline_block.csv`) and in the typing test (`study/typing_test.html`) are taken from the **Azerbaijani Wikipedia** and are licensed under the **Creative Commons Attribution-ShareAlike 4.0 International licence (CC BY-SA 4.0)**, https://creativecommons.org/licenses/by-sa/4.0/.

- **Source:** Azerbaijani Wikipedia, dump of 1 November 2023, via the Hugging Face dataset `wikimedia/wikipedia`, subset `20231101.az`, revision `b04c8d1`.
- **Authors:** Wikipedia contributors. The article from which each sentence was taken, with its URL, is listed in `sources.csv`. The authors of an article are listed in its page history on Wikipedia.
- **Changes:** sentences were extracted from the articles, filtered automatically (`make_stimuli.py`), lower-cased, and stripped of punctuation. They were not otherwise edited.
- **Licence of this selection:** the selection and the derived files in this folder are shared under the same licence, CC BY-SA 4.0.

`sets_summary.csv` contains only statistics computed by `make_stimuli.py`. `sources.csv` is produced by `stimuli_attribution.py`.
