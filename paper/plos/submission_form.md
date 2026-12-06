# PLOS ONE submission form: texts to paste

These statements go into the Editorial Manager form, not into the manuscript file. Items marked TODO must be checked or completed by the author.

## Article type and titles

- **Article type:** Research Article
- **Full title:** Six letter swaps for the Azerbaijani keyboard: A corpus-based simulation study and comparison with the national standard
- **Short title:** Six letter swaps for the Azerbaijani keyboard
- **Classification terms (suggested):** keyboards; human–computer interaction; ergonomics; computational linguistics; simulation and modeling; Azerbaijani language

## Author

- Nihat Garibli, Baku State University, Baku, Azerbaijan; qaribli.nihat.nemat@bsu.edu.az; ORCID 0009-0003-4755-6356 (corresponding author)

## Financial disclosure

[TODO: confirm] The author received no specific funding for this work.

## Competing interests

[TODO: confirm] The author has declared that no competing interests exist.

## Author contributions (CRediT)

Nihat Garibli: Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Validation, Visualization, Writing – original draft, Writing – review & editing.

## Ethics statement

This study analyses published text corpora and a published, anonymised typing dataset (136M Keystrokes; Dhakal et al., 2018), used under its licence for non-commercial research. No new data were collected from human participants, so ethics approval was not required. [TODO: confirm with the BSU ethics committee whether a formal waiver is needed.]

## Data availability statement

[TODO: insert the GitHub URL and the Zenodo DOI once the repository is public.]

All code, processed data and results are available at [GitHub URL] and archived at Zenodo ([DOI]). `python run_all.py --prep` downloads the source data, verifies their SHA-256 hashes and regenerates every number and figure. The corpora are derived from third-party datasets and are shared under their original licences: books (N. Zeynalov, GitHub, commit 9b90371, GPL-3.0), comments (Y. E. Aykac, GitHub, commit 777fc5a, MIT) and Azerbaijani Wikipedia (Wikimedia Foundation, Hugging Face dataset wikimedia/wikipedia, subset 20231101.az, revision b04c8d1, CC BY-SA 4.0). The 136M Keystrokes dataset (Dhakal et al., 2018) is available from https://userinterfaces.aalto.fi/136Mkeystrokes/ for non-commercial research; it is not redistributed, and the code downloads it and verifies its hash. The digraph cost matrix was transcribed from Table 6 of İşeri and Ekşioğlu (2015).

## Use of AI tools

Disclosed in the manuscript (Materials and methods, "Use of AI tools").

## Files to upload

From `paper/plos/` (rebuilt by `python paper/plos/build_plos.py`; everything is also in `plos_submission.zip`):

- Manuscript: `manuscript.pdf` (LaTeX submissions are uploaded as PDF at first submission; `manuscript.tex`, `references.bib` and `plos2025.bst` are needed after acceptance)
- Figures: `figures/Fig1.tif` … `figures/Fig5.tif` (TIFF, RGB, LZW, 300 dpi, Arial)
- Supporting information: `S1_Appendix.pdf`, `S2_Appendix.pdf`
- Cover letter: `cover_letter.md` (convert to PDF or paste; at most one page; do not ask for a fee waiver in it)

## Before submitting

- Check the article processing charge and fee assistance on https://plos.org/publication-fees (could not be checked automatically). A fee waiver is requested in the submission form, not in the cover letter.
- Email Y. E. Aykac about the citation of the comment corpus.
- Make the repository public and create the Zenodo DOI; insert both into the manuscript ("Software and reproducibility") and into the data availability statement.
- Read and confirm the "Use of AI tools" statement in the manuscript.
