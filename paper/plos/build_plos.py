#!/usr/bin/env python3
"""PLOS ONE versiyasını paper/draft.md-dən yığır (draft.md yeganə mənbədir; bu skript mətni dəyişmir).

Çıxışlar (paper/plos/):
  manuscript.tex, manuscript.pdf — PLOS LaTeX şablonu (v3.8, plos2025.bst), fiqursuz; fiqur başlıqları ilk
                                   istinad olunan paraqrafdan sonra, cədvəllər mətndə, Vancouver istinadları
  figures/Fig1.tif … Fig5.tif     — results/figures/*.tif (plots.py: RGB, LZW, 300 dpi) PLOS adları ilə
  S1_Appendix.pdf, S2_Appendix.pdf — əlavələr (ayrıca fayllar; başlıqları manuscript-in sonunda)
  plos_submission.zip              — yuxarıdakıların hamısı + manuscript.tex, references.bib, plos2025.bst

Tələblər: pandoc (≥ 3), pdflatex, bibtex.
İstifadə: python paper/plos/build_plos.py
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
DRAFT = os.path.join(ROOT, "paper", "draft.md")
BIB = os.path.join(ROOT, "paper", "latex", "references.bib")
FIGSRC = os.path.join(ROOT, "results", "figures")

# ---- istinadlar: müəllif-il → BibTeX açarı (paper/latex/references.bib) ----------------------------------
CITE = {
    ("Abbasov", "2009"): "abbasov2009", ("Hajiyev", "2009"): "hajiyev2009", ("Aykac", "2025"): "corpus_comments",
    ("AzStand", "2023"): "azstand2023", ("Bi", "2010"): "bi2010", ("David", "1985"): "david1985",
    ("Deshwal", "2006"): "deshwal2006", ("Dhakal", "2018"): "dhakal2018", ("Dvorak", "1936"): "dvorak1936",
    ("Eggers", "2003"): "eggers2003", ("Feit", "2021"): "feit2021", ("Gilmore", "1962"): "gilmore1962",
    ("İşeri", "2015"): "iseri2015", ("Klein", "2026"): "klein2026", ("Krzywinski", "2005"): "carpalx",
    ("Lawler", "1963"): "lawler1963", ("Malas", "2008"): "malas2008", ("Milli.az", "2013"): "milli2013",
    ("Nivasch", "2023"): "nivasch2023", ("Onsorodi", "2020"): "onsorodi2020", ("Oxu.az", "2013"): "oxu2013",
    ("Salthouse", "1984"): "salthouse1984", ("Wagner", "2003"): "wagner2003", ("Wikimedia", "2023"): "corpus_wiki", ("Yılmaz", "2016"): "yilmaz2016", ("Zeynalov", "2021"): "corpus_books",
    ("MacKenzie", "2003"): "mackenzie2003", ("Soukoreff", "2003"): "soukoreff2003",
    ("Bi", "2016"): "bi2016", ("Dunlop", "2012"): "dunlop2012", ("Feit", "2016"): "feit2016",
    ("Karrenbauer", "2014"): "karrenbauer2014", ("Liebowitz", "1990"): "liebowitz1990",
    ("Noyes", "1983"): "noyes1983", ("Osgood", "1949"): "osgood1949",
    ("Aykaç", "2025"): "corpus_comments", ("Aykaç", "2026"): "aykac2026",
    ("Microsoft", "2024"): "microsoft2024",
    ("Coleman", "2006"): "colemak2006", ("Liu", "2010"): "liu2010",
}
NAMES = sorted({n for n, _ in CITE}, key=len, reverse=True)


def cite_part(part):
    """'Abbasov et al., 2009' → açar; tanınmasa None."""
    m = re.fullmatch(r"\s*(.+?),?\s+((?:19|20)\d\d)(?:–\d{4})?\s*", part)
    if not m:
        return None
    first = m.group(1).split()[0].rstrip(",")
    return CITE.get((first, m.group(2)))


def convert_citations(md):
    used = []

    def paren(m):
        parts = m.group(1).split(";")
        keys = [cite_part(p) for p in parts]
        if all(keys):
            used.extend(keys)
            return "[" + "; ".join("@" + k for k in keys) + "]"
        return m.group(0)
    md = re.sub(r"\(([^()]*?(?:19|20)\d\d(?:–\d{4})?)\)", paren, md)

    def narrative(m):
        year = m.group(1)
        before = md_ref[0][max(0, m.start() - 60):m.start()]
        best = None
        for n in NAMES:
            if (n, year) in CITE:
                i = before.rfind(n)
                if i >= 0 and (best is None or i > best[0]):
                    best = (i, CITE[(n, year)])
        if best is None:
            return m.group(0)
        used.append(best[1])
        return f"[@{best[1]}]"
    md_ref = [md]
    md = re.sub(r"\(((?:19|20)\d\d)\)", narrative, md)
    left = re.findall(r"[A-ZİÇŞ][\w.]+(?: et al\.)?(?:, | \()(?:19|20)\d\d[);]", md)
    left = [x for x in left if "@" not in x]
    return md, used, left


# ---- riyaziyyat və xüsusi hallar ---------------------------------------------------------------------
EQS = {
    "  C_A(L) = Σ_c u_c · b(p_c) + Σ_{c,d} f_{cd} · π(p_c, p_d),":
        r"$$C_A(L) = \sum_c u_c\, b(p_c) + \sum_{c,d} f_{cd}\, \pi(p_c, p_d),$$",
    "  C_B(L) = Σ_{c,d} f_{cd} · T[p_c, p_d],":
        r"$$C_B(L) = \sum_{c,d} f_{cd}\, T[p_c, p_d],$$",
}
GREEK = {"π": r"\pi", "σ": r"\sigma", "ρ": r"\rho", "λ": r"\lambda", "Σ": r"\Sigma"}


def italic_math(md):
    """*u_c*, *f_{cd}*, *b(p)*, *π* kimi kursiv riyazi ifadələri $…$-a çevirir."""
    def rep(m):
        t = m.group(1)
        if not re.search(r"[_{}]|^[πσρλΣ]$|^\w\(\w+(, \w+)?\)$", t):
            return m.group(0)
        for g, tex in GREEK.items():
            t = t.replace(g, tex + " ")
        return f"${t.strip()}$"
    return re.sub(r"(?<![*\w])\*([^*\n]{1,25}?)\*(?![*\w])", rep, md)


def md_blocks(md):
    return md.split("\n\n")


def fix_table_widths(block):
    """Pipe cədvəlində ayırıcı xəttin tire sayını hər sütunun ən uzun bölünməz sözünə görə qurur. Pandoc geniş
    cədvəllərdə sütun enlərini bu tirelərdən götürür; belə olanda 'QWERTY+6' kimi sözlər qonşu sütuna daşmır."""
    lines = block.split("\n")
    if len(lines) < 3 or not re.match(r"^\|[\s:|-]+\|$", lines[1]):
        return block
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines if ln.strip().startswith("|")]
    rows = [r for k, r in enumerate(rows) if k != 1]
    ncol = len(rows[0])
    def tw(t):   # böyük hərflər və rəqəmlər kiçik hərflərdən enlidir
        return round(sum(1.5 if c.isupper() or c in "+%" else 1 for c in t))
    w = [max(max((tw(t) for t in r[j].replace("*", "").split()), default=1) for r in rows if j < len(r)) + 2
         for j in range(ncol)]
    # birinci sütun (düzülüş adları) qısa xanalarda bütöv sığsın: 'Optimal (cost A)' iki sətrə bölünməsin
    w[0] = max(w[0], min(20, max(tw(r[0].replace("*", "")) for r in rows) + 2))
    aligns = [c.strip() for c in lines[1].strip().strip("|").split("|")]
    sep = "|" + "|".join((":" if a.startswith(":") else "") + "-" * w[j] + (":" if a.endswith(":") and len(a) > 1 else "")
                         for j, a in enumerate(aligns)) + "|"
    lines[1] = sep
    return "\n".join(lines)


def pandoc(md, extra=()):
    r = subprocess.run(["pandoc", "-f", "markdown-auto_identifiers", "-t", "latex", "--natbib", "--wrap=preserve", "--syntax-highlighting=none", *extra],
                       input=md.encode("utf-8"), capture_output=True, check=True)
    tex = r.stdout.decode("utf-8")
    tex = tex.replace(r"\citep{", r"\cite{").replace(r"\citet{", r"\cite{")
    return tex


def section(md, start, end):
    a = md.index(start)
    b = md.index(end, a + len(start)) if end else len(md)
    return md[a + len(start):b].strip("\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    md = open(DRAFT, encoding="utf-8").read()
    title = md.split("\n", 1)[0].lstrip("# ").strip()
    short = re.search(r"\*\*Short title:\*\* (.+)", md).group(1).strip()
    abstract = section(md, "## Abstract", "**Keywords:**").strip()
    body = section(md, "## Introduction", "## Supporting information")
    si = section(md, "## Supporting information", "## References")
    caps = section(md, "## Figure captions", None)

    # fiqur başlıqları: "N. `fayl` — **Başlıq.** izah"
    figs = {}
    for m in re.finditer(r"^(\d)\. `(\w+)` — (.+)$", caps, re.M):
        figs[int(m.group(1))] = (m.group(2), m.group(3))
    assert sorted(figs) == [1, 2, 3, 4, 5], figs

    body = "## Introduction\n\n" + body
    for a, b in EQS.items():
        assert body.count(a) == 1, a
        body = body.replace(a, b)
    body = body.replace("(@, ₼)", "(@ and the manat sign)")
    body = body.replace("*n*_min", "$n_\\text{min}$")
    body = re.sub(r"(?<![\w$`])([CT])_([ABC])\b", r"$\1_\2$", body)   # C_A, C_B, C_C, T_C
    body = italic_math(body)
    body, used, left = convert_citations(body)
    assert not left, f"çevrilməmiş istinadlar: {left}"
    abstract_tex = pandoc(italic_math(abstract)).strip()

    # cədvəllər: "**Table N.** başlıq" paraqrafı → cədvəldən sonra "Table: ..." (pandoc başlığı)
    blocks = md_blocks(body)
    out, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        m = re.match(r"\*\*Table (\d+)\.\*\* (.+)", b, re.S)
        if m and i + 1 < len(blocks) and blocks[i + 1].lstrip().startswith("|"):
            cap = m.group(2).strip()
            first, _, rest = cap.partition(". ")
            out.append(fix_table_widths(blocks[i + 1]) + "\n\nTable: **" + first.rstrip(".") + ".** " + rest)
            i += 2
            continue
        out.append(b)
        i += 1
    blocks = out

    # fiqurlar: ilk istinad olunan paraqrafdan sonra
    placed = set()
    out = []
    for b in blocks:
        out.append(b)
        for n in sorted(figs):
            if n not in placed and re.search(rf"\bFig {n}\b(?! of their paper)", b) and not b.startswith("#"):
                cap = pandoc(figs[n][1]).strip()
                out.append("```{=latex}\n\\begin{figure}[!h]\n\\caption{" + cap + "}\n\\label{fig" + str(n) + "}\n\\end{figure}\n```")
                placed.add(n)
    assert placed == set(figs), placed
    body_tex = pandoc("\n\n".join(out), ("--shift-heading-level-by=-1",))

    # başlıqlar: PLOS nömrəsiz (\section*), ən çox 3 səviyyə (## → section, ### → subsection, #### → subsubsection)
    body_tex = re.sub(r"\\(section|subsection|subsubsection)\{", r"\\\1*{", body_tex)
    assert "\\paragraph{" not in body_tex, "4-cü səviyyə başlıq"
    body_tex = body_tex.replace(r"\begin{longtable}", "\\begingroup\\footnotesize\n\\begin{longtable}").replace(
        r"\end{longtable}", "\\end{longtable}\n\\endgroup")

    # əlavələr (SI): başlıqlar manuscript-də, məzmun ayrıca PDF-lərdə
    si_parts = re.split(r"^### (S\d Appendix)\. (.+)$", si, flags=re.M)[1:]
    si_items = [(si_parts[k], si_parts[k + 1].strip(), si_parts[k + 2].strip()) for k in range(0, len(si_parts), 3)]
    si_tex = "\\section*{Supporting information}\n\n"
    for lab, ttl, _ in si_items:
        key = lab.replace(" ", "_")
        si_tex += f"\\paragraph*{{{lab}.}}\n\\label{{{key}}}\n\\textbf{{{ttl}.}}\n\n"

    keys_used = sorted(set(used))
    bibkeys = set(re.findall(r"^@\w+\{([^,]+),", open(BIB, encoding="utf-8").read(), re.M))
    missing = set(keys_used) - bibkeys
    assert not missing, missing

    md_hash = hashlib.sha256(md.encode("utf-8")).hexdigest()[:16]
    tex = PREAMBLE + f"""
\\begin{{document}}
\\vspace*{{0.2in}}
\\begin{{flushleft}}
{{\\Large
\\textbf{{{latex_escape(title)}}}
}}
\\newline
\\\\
Nihat Garibli\\textsuperscript{{1*}}
\\\\
\\bigskip
\\textbf{{1}} Baku State University, Baku, Azerbaijan
\\\\
\\bigskip
* qaribli.nihat.nemat@bsu.edu.az
\\end{{flushleft}}

\\section*{{Abstract}}
{abstract_tex}

\\clearpage
\\newgeometry{{top=0.85in,left=1in,right=1in,footskip=0.75in}}
\\linenumbers

{body_tex}

{si_tex}
\\nolinenumbers
\\bibliography{{references}}

\\end{{document}}
"""
    tex = f"% Generated by paper/plos/build_plos.py from paper/draft.md (sha256 {md_hash}); do not edit by hand.\n% Short title: {short}\n" + tex
    os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
    open(os.path.join(HERE, "manuscript.tex"), "w", encoding="utf-8", newline="\n").write(tex)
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
        if cmd[0] == "bibtex":
            # plos2025.bst səhifəsi olmayan konfrans məqaləsində ". ." yazır
            bbl = os.path.join(HERE, "manuscript.bbl")
            t = open(bbl, encoding="utf-8").read()
            t = re.sub(r"(\d{4})\. \.\n", r"\1.\n", t)
            # həmçinin müəllif adlarındakı nöqtəni boşluqla əvəz edir: "Milli.az", "Oxu.az"
            t = re.sub(r"\{\\relax (\w+) az\}", r"\1.az", t)
            open(bbl, "w", encoding="utf-8", newline="\n").write(t)
        if rc != 0 and cmd[0] == "pdflatex":
            errs = [ln for ln in log.splitlines() if ln.startswith("!")]
            sys.exit(f"pdflatex xətası: {errs[:5]}")
    pages = re.search(r"Output written on manuscript.pdf \((\d+) pages", log)
    warn = [ln for ln in log.splitlines() if "Warning" in ln and "Overfull" not in ln]
    over = len(re.findall(r"Overfull \\hbox", log))

    # fiqurlar
    for n, (name, _) in sorted(figs.items()):
        shutil.copy(os.path.join(FIGSRC, f"{name}.tif"), os.path.join(HERE, "figures", f"Fig{n}.tif"))

    # əlavə PDF-ləri
    for lab, ttl, content in si_items:
        key = lab.replace(" ", "_")
        si_md = f"# {lab}. {ttl}\n\n{content}\n"
        stex = SI_PREAMBLE + "\\begin{document}\n" + pandoc(si_md) + "\n\\end{document}\n"
        open(os.path.join(HERE, f"{key}.tex"), "w", encoding="utf-8", newline="\n").write(stex)
        rc, slog = run(["pdflatex", "-interaction=nonstopmode", f"{key}.tex"])
        assert rc == 0, (key, [ln for ln in slog.splitlines() if ln.startswith("!")][:3])

    with zipfile.ZipFile(os.path.join(HERE, "plos_submission.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in ["manuscript.tex", "manuscript.pdf", "references.bib", "plos2025.bst"] + \
                 [f"{lab.replace(' ', '_')}.pdf" for lab, _, _ in si_items] + [f"figures/Fig{n}.tif" for n in sorted(figs)]:
            z.write(os.path.join(HERE, f), f)
    print(f"manuscript.pdf: {pages.group(1) if pages else '?'} səhifə; istinad olunan mənbə: {len(keys_used)}; "
          f"overfull hbox: {over}; xəbərdarlıq: {len(warn)}")
    for w in warn[:10]:
        print("  ", w)
    unused = bibkeys - set(keys_used)
    if unused:
        print("references.bib-də istinad olunmayan:", ", ".join(sorted(unused)))


def latex_escape(t):
    return t.replace("&", r"\&").replace("%", r"\%")


UNICODE = r"""
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\DeclareUnicodeCharacter{0259}{\ifdim\fontdimen1\font>0pt\kern.1em\relax\fi\rotatebox[origin=c]{180}{e}\ifdim\fontdimen1\font>0pt\kern-.1em\relax\fi}
\DeclareUnicodeCharacter{018F}{\ifdim\fontdimen1\font>0pt\kern.1em\relax\fi\resizebox*{!}{\fontcharht\font`\E}{\rotatebox[origin=c]{180}{e}}\ifdim\fontdimen1\font>0pt\kern-.1em\relax\fi}
\DeclareUnicodeCharacter{2194}{\ensuremath{\leftrightarrow}}
\DeclareUnicodeCharacter{2192}{\ensuremath{\rightarrow}}
\DeclareUnicodeCharacter{2212}{\ensuremath{-}}
\DeclareUnicodeCharacter{00D7}{\ensuremath{\times}}
\DeclareUnicodeCharacter{00B7}{\ensuremath{\cdot}}
\DeclareUnicodeCharacter{2264}{\ensuremath{\leq}}
\DeclareUnicodeCharacter{2265}{\ensuremath{\geq}}
\DeclareUnicodeCharacter{2260}{\ensuremath{\neq}}
\DeclareUnicodeCharacter{2208}{\ensuremath{\in}}
\DeclareUnicodeCharacter{00B1}{\ensuremath{\pm}}
\DeclareUnicodeCharacter{2032}{\ensuremath{'}}
\DeclareUnicodeCharacter{03C3}{\ensuremath{\sigma}}
\DeclareUnicodeCharacter{03C1}{\ensuremath{\rho}}
\DeclareUnicodeCharacter{03C0}{\ensuremath{\pi}}
\DeclareUnicodeCharacter{03BB}{\ensuremath{\lambda}}
\DeclareUnicodeCharacter{03A3}{\ensuremath{\Sigma}}
\DeclareUnicodeCharacter{2082}{\textsubscript{2}}
\DeclareUnicodeCharacter{2083}{\textsubscript{3}}
"""

# PLOS LaTeX şablonunun (v3.8, aprel 2026; paper/plos/plos_latex_template.tex) preambulası; şablondakı paketlər
# silinməyib, yalnız əlavə edilib (UTF-8, cədvəllər).
PREAMBLE = r"""\documentclass[10pt,letterpaper]{article}
\usepackage[top=0.85in,left=2.75in,footskip=0.75in]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{changepage}
\usepackage{textcomp,marvosym}
\usepackage{cite}
\usepackage{nameref,hyperref}
\usepackage[right]{lineno}
\usepackage[nopatch=eqnum]{microtype}
\DisableLigatures[f]{encoding = *, family = * }
\usepackage[table]{xcolor}
\usepackage{array}
\newcolumntype{+}{!{\vrule width 2pt}}
\newlength\savedwidth
\newcommand\thickcline[1]{%
  \noalign{\global\savedwidth\arrayrulewidth\global\arrayrulewidth 2pt}%
  \cline{#1}%
  \noalign{\vskip\arrayrulewidth}%
  \noalign{\global\arrayrulewidth\savedwidth}%
}
\newcommand\thickhline{\noalign{\global\savedwidth\arrayrulewidth\global\arrayrulewidth 2pt}%
\hline
\noalign{\global\arrayrulewidth\savedwidth}}
\raggedright
\setlength{\parindent}{0.5cm}
\textwidth 5.25in
\textheight 8.75in
\usepackage[aboveskip=1pt,labelfont=bf,labelsep=period,justification=raggedright,singlelinecheck=off]{caption}
\renewcommand{\figurename}{Fig}
\bibliographystyle{plos2025}
\makeatletter
\renewcommand{\@biblabel}[1]{\quad#1.}
\makeatother
\usepackage{lastpage,fancyhdr,graphicx}
\usepackage{epstopdf}
\pagestyle{fancy}
\fancyhf{}
\rfoot{\thepage/\pageref{LastPage}}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrule}{\hrule height 2pt \vspace{2mm}}
\fancyheadoffset[L]{2.25in}
\fancyfootoffset[L]{2.25in}
\lfoot{\today}
%% Include all user-defined macros below
""" + UNICODE + r"""
\usepackage{longtable,booktabs,calc}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\usepackage{fancyvrb}
\fvset{fontsize=\small}
%% END MACROS SECTION
"""

SI_PREAMBLE = r"""\documentclass[10pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage{graphicx,amsmath}
""" + UNICODE + r"""
\usepackage{longtable,booktabs,calc,array}
\newcounter{none}  % pandoc: nömrəsiz cədvəllər
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\pagestyle{empty}
"""

if __name__ == "__main__":
    main()
