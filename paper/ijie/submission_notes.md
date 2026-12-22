# Submission to the International Journal of Industrial Ergonomics (Elsevier)

Checked against the journal's Guide for Authors and open access page (pasted by the author, 6 December 2026).

## Publication route: subscription (free)

- **Subscription:** "No open access publication fee." Choose this option in the submission system.
- **Open access:** APC USD 3510 (excl. taxes). Do **not** choose it.
- **Self-archiving:** the accepted manuscript may be shared after a 24-month embargo; the published PDF may not be posted on ResearchGate or Academia.edu.
- **Preprints:** allowed and not counted as prior publication. During submission the journal offers a free SSRN preprint (optional). The draft and code are already public on GitHub and Zenodo, which counts as a preprint.

## Files to upload (from `paper/ijie/`, rebuilt by `python paper/ijie/build_ijie.py`)

Everything is also in `ijie_submission.zip`.

| File | Requirement it meets |
|---|---|
| `manuscript.tex`, `references.bib`, `manuscript.pdf` | LaTeX source plus a PDF (PDF alone is not accepted) |
| `figures/Figure_1.pdf` … `Figure_5.pdf` | Artwork as separate files, vector PDF with embedded fonts (TIFF versions also provided) |
| `highlights.docx` (or `highlights.txt`) | Separate editable file with "highlights" in the name; 5 bullets, each at most 85 characters |
| Declarations tool output (.docx) | Generate with Elsevier's declarations tool, select "I have nothing to declare", upload at "attach files" |
| Cover letter | `cover_letter.pdf` (built from `cover_letter.md`; if you submit on another day, change the date there and rebuild) |

## What the manuscript already meets

- Abstract 250 words (limit 250); 6 keywords (1–7); highlights 5 × ≤ 85 characters.
- Numbered sections; cross-references by number (Section 3.1.2, …); numbered display equations.
- Tables cited and numbered, captions above, no vertical rules; appendix table numbered A.1.
- Figures cited and numbered, captions with title and description; text in figures Arial, at least 8 pt.
- Author–year citations; references alphabetical with DOIs (any consistent style is accepted at submission).
- Title page: name, affiliation with full postal address (Baku State University, Academician Zahid Khalilov Street 33, AZ1148 Baku, Azerbaijan; taken from the university's own pages), corresponding author e-mail.
- Declarations section before the reference list: CRediT; competing interests (none); funding (the journal's standard sentence); data availability (GitHub; Zenodo version 0.8, concept DOI 10.5281/zenodo.24887170; research data Option C); "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process" in the journal's wording.
- British English throughout; no he/she.

## Before submitting (author)

1. Read `manuscript.pdf` in full.
2. Generate the declarations .docx with Elsevier's tool.
3. Submission system: ORCID, choose **Subscription**, optional SSRN preprint, optional suggested reviewers (people you know of, with no conflict of interest).
4. Y. E. Aykaç replied (6 December 2026): the use is fine; the citation he asked for is in the paper. He offered to read the manuscript. M. Ekşioğlu has not replied (reminder sent 22 December 2026); submission does not depend on it, see *Third-party material*.

Fallback journals, all free for the author: *International Journal of Human–Computer Interaction*, *Behaviour & Information Technology*, *International Journal on Artificial Intelligence Tools*, *Hittite Journal of Science and Engineering* (diamond open access).

## Third-party material

- **İşeri & Ekşioğlu (2015), Table 6 and Table 3.** The manuscript does not reproduce these tables. It uses the transcribed values for computation (cost B) and cites the paper. Permission to keep the transcription public was requested from M. Ekşioğlu on 6 December 2026; there was no reply by 22 December 2026, so the files (`data/iseri2015_*.txt`) were removed from the repository from version 0.8 on, and the Data statement says they are not redistributed. Readers with access to the paper can enter the tables; `measured_cost.py` checks them against a SHA-256 digest of our transcription (README, "İşeri–Ekşioğlu files"). Versions 0.6 and 0.7 on Zenodo and the git history still contain the files; if the authors or the publisher object, ask Zenodo support to restrict those versions. If permission arrives later, the files can be added back.
- **Cover letter date.** Set to 22 December 2026; change it in `cover_letter.md` and run `build_ijie.py` again if the submission day is different.
