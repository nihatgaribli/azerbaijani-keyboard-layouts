#!/usr/bin/env python3
"""International Journal of Industrial Ergonomics (Elsevier) versiyasını paper/draft.md-dən yığır.

draft.md yeganə mənbədir; bu skript mətni dəyişmir. Elsevier "Your Paper Your Way": ilk göndərişdə format sərbəstdir,
ona görə elsarticle (preprint, 12pt, müəllif-il istinadları, elsarticle-harv.bst) istifadə olunur, fiqurlar mətndədir.

Çıxışlar (paper/ijie/):
  manuscript.tex, manuscript.pdf — fiqurlar ilk istinad olunan paraqrafdan sonra, cədvəllər mətndə, əlavələr sonda
  highlights.txt                 — 3–5 bənd (Elsevier ayrıca fayl istəyir)
  figures/Fig1.pdf … Fig5.pdf, Fig1.tif … Fig5.tif — results/figures-dən jurnal adları ilə
  ijie_submission.zip            — yuxarıdakıların hamısı + references.bib

Tələblər: pandoc (≥ 3), pdflatex, bibtex, elsarticle sinfi.
İstifadə: python paper/ijie/build_ijie.py
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "paper", "plos"))
from build_plos import (CITE, EQS, NAMES, UNICODE, cite_part, fix_table_widths, italic_math,  # noqa: E402
                        section)


def pandoc(md, extra=()):
    """Markdown → LaTeX; natbib müəllif-il istinadları saxlanılır (citep / citet)."""
    r = subprocess.run(["pandoc", "-f", "markdown-auto_identifiers", "-t", "latex", "--natbib", "--wrap=preserve",
                        "--syntax-highlighting=none", *extra], input=md.encode("utf-8"), capture_output=True, check=True)
    return r.stdout.decode("utf-8")

DRAFT = os.path.join(ROOT, "paper", "draft.md")
BIB = os.path.join(ROOT, "paper", "latex", "references.bib")
FIGSRC = os.path.join(ROOT, "results", "figures")
JOURNAL = "International Journal of Industrial Ergonomics"
UNNUMBERED = {"Declarations"}
NAME_SPAN = re.compile(r"^[\wİıəçşöüğÇŞÖÜĞ.\-’']+(?: et al\.| (?:and|&) [\wİıəçşöüğÇŞÖÜĞ.\-]+|, [\w]+,? and [\w]+)? $")


def convert_citations_authoryear(md):
    """Müəllif-il istinadları: '(Ad, 2009; Ad2, 2010)' → [@a; @b] (\\citep); 'Ad et al. (2009)' → @a (\\citet)."""
    used = []

    def paren(m):
        keys = [cite_part(p) for p in m.group(1).split(";")]
        if all(keys):
            used.extend(keys)
            return "[" + "; ".join("@" + k for k in keys) + "]"
        return m.group(0)
    md = re.sub(r"\(([^()]*?(?:19|20)\d\d(?:–\d{4})?)\)", paren, md)

    out, last = [], 0
    for m in re.finditer(r"\(((?:19|20)\d\d)\)", md):
        year = m.group(1)
        before = md[max(last, m.start() - 60):m.start()]
        best = None
        for n in NAMES:
            if (n, year) in CITE:
                i = before.rfind(n)
                if i >= 0 and (best is None or i > best[0]):
                    best = (i, CITE[(n, year)])
        if best is None:
            continue
        span = before[best[0]:]
        if not NAME_SPAN.match(span):
            raise ValueError(f"narrativ istinad tanınmadı: {span!r}({year})")
        start = m.start() - len(span)
        out.append(md[last:start] + "@" + best[1])
        used.append(best[1])
        last = m.end()
    out.append(md[last:])
    md = "".join(out)
    left = re.findall(r"[A-ZİÇŞ][\w.]+(?: et al\.)?(?:, | \()(?:19|20)\d\d[);]", md)
    return md, used, [x for x in left if "@" not in x]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    md = open(DRAFT, encoding="utf-8").read()
    title = md.split("\n", 1)[0].lstrip("# ").strip()
    abstract = section(md, "## Abstract", "**Keywords:**").strip()
    keywords = re.search(r"\*\*Keywords:\*\* (.+)", md).group(1).strip()
    highlights = [ln[2:].strip() for ln in section(md, "## Highlights", "---").splitlines() if ln.startswith("- ")]
    assert 3 <= len(highlights) <= 5 and all(len(h) <= 85 for h in highlights), highlights
    body = "## Introduction\n\n" + section(md, "## Introduction", "## Appendices")
    apps = section(md, "## Appendices", "## References")
    caps = section(md, "## Figure captions", None)
    figs = {int(m.group(1)): (m.group(2), m.group(3)) for m in re.finditer(r"^(\d)\. `(\w+)` — (.+)$", caps, re.M)}
    assert sorted(figs) == [1, 2, 3, 4, 5], figs

    for a, b in EQS.items():
        assert body.count(a) == 1, a
        body = body.replace(a, b)
    body = body.replace("(@, ₼)", "(@ and the manat sign)")
    body = body.replace("*n*_min", "$n_\\text{min}$")
    body = re.sub(r"(?<![\w$`])([CT])_([ABC])\b", r"$\1_\2$", body)
    body = italic_math(body)
    body, used, left = convert_citations_authoryear(body)
    assert not left, f"çevrilməmiş istinadlar: {left}"

    blocks = body.split("\n\n")
    out, i = [], 0
    while i < len(blocks):
        m = re.match(r"\*\*Table (\d+)\.\*\* (.+)", blocks[i], re.S)
        if m and i + 1 < len(blocks) and blocks[i + 1].lstrip().startswith("|"):
            first, _, rest = m.group(2).strip().partition(". ")
            out.append(fix_table_widths(blocks[i + 1]) + "\n\nTable: **" + first.rstrip(".") + ".** " + rest)
            i += 2
            continue
        out.append(blocks[i])
        i += 1
    placed, blocks, out = set(), out, []
    for b in blocks:
        out.append(b)
        for n in sorted(figs):
            if n not in placed and re.search(rf"\bFig {n}\b(?! of their paper)", b) and not b.startswith("#"):
                cap = pandoc(figs[n][1]).strip()
                out.append("```{=latex}\n\\begin{figure}[!htbp]\n\\centering\n\\includegraphics[width=\\linewidth,height=0.55\\textheight,keepaspectratio]{figures/Fig"
                           + str(n) + ".pdf}\n\\caption{" + cap + "}\n\\label{fig" + str(n) + "}\n\\end{figure}\n```")
                placed.add(n)
    assert placed == set(figs), placed
    body_tex = pandoc("\n\n".join(out), ("--shift-heading-level-by=-1",))
    for t in UNNUMBERED:
        body_tex = body_tex.replace("\\section{" + t + "}", "\\section*{" + t + "}")
    # bəyanatların alt başlıqları nömrəsiz
    k = body_tex.find("\\section*{Declarations}")
    if k >= 0:
        body_tex = body_tex[:k] + body_tex[k:].replace("\\subsection{", "\\subsection*{")
    body_tex = body_tex.replace(r"\begin{longtable}", "\\begingroup\\footnotesize\n\\begin{longtable}").replace(
        r"\end{longtable}", "\\end{longtable}\n\\endgroup")
    # "Fig N" → mətndə Elsevier üslubu ("Fig. N")
    body_tex = re.sub(r"\bFig (\d)\b(?! of their paper)", r"Fig.~\1", body_tex)

    apps = re.sub(r"^### Appendix [A-Z]\. ", "## ", apps, flags=re.M)
    apps_tex = pandoc(apps, ("--shift-heading-level-by=-1",))

    bibkeys = set(re.findall(r"^@\w+\{([^,]+),", open(BIB, encoding="utf-8").read(), re.M))
    assert not set(used) - bibkeys, set(used) - bibkeys

    abstract_tex = pandoc(italic_math(abstract)).strip()
    kw = " \\sep ".join(k.strip() for k in keywords.split(","))
    hl = "\n".join("\\item " + pandoc(h).strip() for h in highlights)
    md_hash = hashlib.sha256(md.encode("utf-8")).hexdigest()[:16]
    tex = f"""% Generated by paper/ijie/build_ijie.py from paper/draft.md (sha256 {md_hash}); do not edit by hand.
\\documentclass[preprint,12pt,authoryear]{{elsarticle}}
{UNICODE}
\\usepackage{{amsmath,amssymb,graphicx,longtable,booktabs,calc,array}}
\\usepackage[hidelinks]{{hyperref}}
\\usepackage{{lineno}}
\\usepackage[margin=1in]{{geometry}}
\\newcounter{{none}}
\\providecommand{{\\tightlist}}{{\\setlength{{\\itemsep}}{{0pt}}\\setlength{{\\parskip}}{{0pt}}}}
\\journal{{{JOURNAL}}}
\\begin{{document}}
\\begin{{frontmatter}}
\\title{{{title}}}
\\author[bsu]{{Nihat Garibli\\corref{{cor1}}}}
\\ead{{qaribli.nihat.nemat@bsu.edu.az}}
\\cortext[cor1]{{Corresponding author. ORCID 0009-0003-4755-6356.}}
\\affiliation[bsu]{{organization={{Baku State University}}, city={{Baku}}, country={{Azerbaijan}}}}
\\begin{{abstract}}
{abstract_tex}
\\end{{abstract}}
\\begin{{highlights}}
{hl}
\\end{{highlights}}
\\begin{{keyword}}
{kw}
\\end{{keyword}}
\\end{{frontmatter}}
\\linenumbers

{body_tex}

\\appendix
{apps_tex}

\\bibliographystyle{{elsarticle-harv}}
\\bibliography{{references}}
\\end{{document}}
"""
    os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
    for n, (name, _) in sorted(figs.items()):
        for ext in ("pdf", "tif"):
            shutil.copy(os.path.join(FIGSRC, f"{name}.{ext}"), os.path.join(HERE, "figures", f"Fig{n}.{ext}"))
    open(os.path.join(HERE, "manuscript.tex"), "w", encoding="utf-8", newline="\n").write(tex)
    open(os.path.join(HERE, "highlights.txt"), "w", encoding="utf-8", newline="\n").write(
        "Highlights\n\n" + "\n".join("• " + h for h in highlights) + "\n")
    shutil.copy(BIB, os.path.join(HERE, "references.bib"))

    def run(cmd):
        r = subprocess.run(cmd, cwd=HERE, capture_output=True)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    for ext in ("aux", "bbl"):   # köhnə .bbl ilk pdflatex-i poza bilər
        if os.path.exists(os.path.join(HERE, f"manuscript.{ext}")):
            os.remove(os.path.join(HERE, f"manuscript.{ext}"))
    for cmd in (["pdflatex", "-interaction=nonstopmode", "manuscript.tex"], ["bibtex", "manuscript"],
                ["pdflatex", "-interaction=nonstopmode", "manuscript.tex"], ["pdflatex", "-interaction=nonstopmode", "manuscript.tex"]):
        rc, log = run(cmd)
        if rc != 0 and cmd[0] == "pdflatex":
            sys.exit(f"pdflatex xətası: {[ln for ln in log.splitlines() if ln.startswith('!')][:5]}")
    pages = re.search(r"Output written on manuscript.pdf \((\d+) pages", log)
    warn = [ln for ln in log.splitlines() if "Warning" in ln and "Overfull" not in ln and "float specifier" not in ln]
    over = len(re.findall(r"Overfull \\hbox", log))
    with zipfile.ZipFile(os.path.join(HERE, "ijie_submission.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in ["manuscript.pdf", "manuscript.tex", "references.bib", "highlights.txt"] + \
                 [f"figures/Fig{n}.{e}" for n in sorted(figs) for e in ("pdf", "tif")]:
            z.write(os.path.join(HERE, f), f)
    print(f"manuscript.pdf: {pages.group(1) if pages else '?'} səhifə; istinad olunan mənbə: {len(set(used))}; "
          f"overfull hbox: {over}; xəbərdarlıq: {len(warn)}")
    for w in warn[:10]:
        print("  ", w)
    unused = bibkeys - set(used)
    if unused:
        print("references.bib-də istinad olunmayan:", ", ".join(sorted(unused)))


if __name__ == "__main__":
    main()
