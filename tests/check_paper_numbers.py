#!/usr/bin/env python3
"""Məqalədəki rəqəmləri results/ fayllarına qarşı yoxlayır (draft ↔ LaTeX ↔ CSV).

Hər iddia üçün rəqəm results/*.csv və ya results/*_log.txt-dən hesablanır, məqalədəki kimi
yuvarlaqlaşdırılır və mətndə axtarılır:
  * cədvəllər sətir-sətir müqayisə olunur (sətirdəki bütün rəqəmlər ardıcıllıqla eyni olmalıdır);
  * mətn iddiaları qısa kontekstlə axtarılır (boşluq, LaTeX işarələri və mənfi işarəsinin
    növü nəzərə alınmır);
  * məntiqi iddialar ("3 dəyişmə PÜŞUD-u keçir", "minimum k=10-dadır") birbaşa hesablanır.
Yoxlanılan sənədlər: paper/draft.md, paper/latex/main.tex, CLAUDE.md, docs/user_study_plan.md,
docs/preregistration.md.

Uğursuz yoxlama ya mətndə köhnəlmiş rəqəm, ya da mətnin yenidən yazıldığı deməkdir; hər iki halda
mətni CSV ilə tutuşdurun. Data yükləmir, bir neçə saniyə çəkir.

İstifadə: python -X utf8 tests/check_paper_numbers.py   (çıxış kodu: 0 = hamısı OK)
"""
import csv
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import LAYOUTS  # noqa: E402

RES = os.path.join(ROOT, "results")
DOCS = {
    "md": "paper/draft.md",
    "tex": "paper/latex/main.tex",
    "claude": "CLAUDE.md",
    "plan": "docs/user_study_plan.md",
    "prereg": "docs/preregistration.md",
}
COMMA = {"claude", "plan"}   # Azərbaycanca mətnlər: onluq vergül, minliklər boşluqla

RAW = {k: open(os.path.join(ROOT, p), encoding="utf-8").read() for k, p in DOCS.items()}


def norm(s):
    for a, b in [("\\%", "%"), ("\\,", ""), ("\\ ", " "), ("\\pm", "±"), ("\\times", "×"), ("\\rho", "ρ"), ("\\sigma", "σ"), ("$", ""),
                 ("~", " "), ("---", "—"), ("--", "–"), ("−", "-"), ("**", ""), ("*", ""), ("`", "")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", "", s)


NORM = {k: norm(v) for k, v in RAW.items()}
RESULTS = []   # (ok, sənəd, ad, izah)


def rows(name):
    with open(os.path.join(RES, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def log(name):
    return open(os.path.join(RES, name), encoding="utf-8").read()


def f(x, d, doc="md"):
    """Yarım yuxarı yuvarlaqlaşdırma (CSV-dəki onluq yazılış üzrə); Azərbaycanca sənədlərdə vergül."""
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = f"{q:.{d}f}" if d > 0 else f"{q:.0f}"
    return s.replace(".", ",") if doc in COMMA else s


def need(label, needle, *docs):
    """needle: str və ya sənəd → str funksiyası."""
    for d in docs:
        n = needle(d) if callable(needle) else needle
        ok = norm(n) in NORM[d]
        RESULTS.append((ok, d, label, "" if ok else f"tapılmadı: {n!r}"))


def absent(label, needle, *docs):
    """Köhnəlmiş və ya səhv olduğu müəyyən edilmiş ifadə mətndə olmamalıdır."""
    for d in docs:
        ok = norm(needle) not in NORM[d]
        RESULTS.append((ok, d, label, "" if ok else f"səhv ifadə qalıb: {needle!r}"))


def fact(label, cond, detail=""):
    RESULTS.append((bool(cond), "—", label, "" if cond else detail))


NUM = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def table(label, doc, anchor, row_label, values):
    """anchor-dan sonrakı ilk uyğun sətirdə row_label-dən sonrakı rəqəmlər values-a bərabər olmalıdır."""
    lines = RAW[doc].splitlines()
    start = next((i for i, ln in enumerate(lines) if anchor in ln), None)
    if start is None:
        RESULTS.append((False, doc, label, f"cədvəl tapılmadı: {anchor!r}"))
        return
    key = norm(("| " + row_label + " |") if doc in ("md", "claude") else (row_label + " &"))
    for ln in lines[start:start + 60]:
        n = norm(ln)
        if n.startswith(key):
            got = NUM.findall(n[len(key):])
            ok = got == values
            RESULTS.append((ok, doc, f"{label}: {row_label}", "" if ok else f"mətndə {got}, CSV-də {values}"))
            return
    RESULTS.append((False, doc, f"{label}: {row_label}", "sətir tapılmadı"))


# ---------------------------------------------------------------- məlumat
LONG = {(r["korpus"], r["düzülüş"], r["metrika"]): float(r["dəyər"]) for r in rows("metrics_long.csv")}
WIDE = {r["metrika"]: r for r in rows("metrics_wide.csv")}
MC = {(r["korpus"], r["variant"], r["müqayisə"]): r for r in rows("measured_cost.csv")}
VA = "A (Table 6)"
SAM = {(r["korpus"], r["düzülüş"]): r for r in rows("sa_measured.csv")}
SAMOD = {(r["korpus"], r["düzülüş"]): float(r["Xərc (aşağı=yaxşı)"]) for r in rows("sa_model.csv")}
KC = {(int(r["k"]), r["korpus"]): r for r in rows("kcurve.csv")}
MKC = {(r["korpus"], r["variant"], int(r["k"])): r for r in rows("measured_kcurve.csv")}
SENS = rows("sensitivity.csv")
BOOT = rows("bootstrap_ci.csv")
CS = {r["korpus"]: r for r in rows("corpus_stats.csv")}
FL = {r["düzülüş"]: r for r in rows("finger_load.csv")}
BC = rows("bigram_classes.csv")
KS = {(r["model"], int(r["k"])): r for r in rows("kswap_optimal.csv")}
B6 = {(r["korpus"], r["düzülüş"]): r for r in rows("kswap_best6.csv")}
TOP = [r for r in rows("sfb_top_bigrams.csv") if r["korpus"] == "kitab" and r["düzülüş"] == "PÜŞUD"]
POW = rows("power_analysis.csv")
STIM = rows(os.path.join("..", "docs", "stimuli", "sets_summary.csv"))
CORP = ["kitab", "şərh", "vikipediya"]
LAY = ["QÜERTY-Az", "PÜŞUD", "QÜERTY+6", "Optimal"]
SFB, HOME, COST = "Eyni barmaq bigram %", "Orta sıra %", "Xərc (aşağı=yaxşı)"


def ms(c, lay):
    return float(MC[(c, VA, lay)]["ms"])


# ---------------------------------------------------------------- 1. Korpuslar
units = {r["korpus"]: int(r["vahid sayı"]) for r in BOOT}
for c, tex_name, u in [("kitab", "Books", "sent."), ("şərh", "Comments", "comm."), ("vikipediya", "Wikipedia", "art.")]:
    table("Korpus cədvəli", "tex", r"\label{tab:corpora}", tex_name,
          [f"{units[c]:,}", f"{int(CS[c]['hərf']):,}", f"{int(CS[c]['bigram']):,}"])
mil = {c: f(int(CS[c]["hərf"]) / 1e6, 1) for c in CORP}
need("Korpus həcmi (annotasiya)", f"books ({mil['kitab']} M letters)", "tex")
need("Korpus həcmi (annotasiya, md)", f"books, {mil['kitab']} M letters", "md")
need("Korpus həcmi (annotasiya)", f"commerce comments, {mil['şərh']} M", "md")
need("Korpus həcmi (annotasiya, tex)", f"e-commerce ({mil['şərh']} M)", "tex")
need("Korpus həcmi (annotasiya)", f"Wikipedia ({mil['vikipediya']} M)", "tex")
need("Korpus həcmi (annotasiya, md)", f"Wikipedia, {mil['vikipediya']} M)", "md")

# ---------------------------------------------------------------- 2. Cədvəl 1 (kitab)
T1 = [("Orta sıra %", "Home row %", "Home row \\%"), ("Yuxarı sıra %", "Top row %", "Top row \\%"),
      ("Aşağı sıra %", "Bottom row %", "Bottom row \\%"), ("Sol əl %", "Left hand %", None),
      ("Çeçələ barmaqlar %", "Little fingers %", "Little fingers \\%"),
      (SFB, "Same-finger bigrams %", "Same-finger \\%"),
      ("Əl alternasiyası %", "Hand alternation %", "Alternation \\%"),
      ("Sıra sıçrayışı %", "Row jumps %", "Row jumps \\%"), (COST, "Cost A", "Cost A")]
for m, md_l, tex_l in T1:
    vals = [WIDE[m][f"{n} (kitab)"] for n in LAY]
    table("Cədvəl 1", "md", "**Table 2.**", md_l, vals)
    if tex_l:
        table("Cədvəl 1", "tex", r"\label{tab:main}", tex_l, vals)
cb = [f(ms("kitab", n), 1) for n in LAY]
table("Cədvəl 1", "md", "**Table 2.**", "Cost B (ms)", cb)
table("Cədvəl 1", "tex", r"\label{tab:main}", "Cost B (ms)", cb)

# CLAUDE.md-dəki böyük cədvəl (27 sətir)
AZ = {"Orta sıra %": "Orta sıra %", "Yuxarı sıra %": "Yuxarı sıra %", "Aşağı sıra %": "Aşağı sıra %",
      "Sol əl %": "Sol əl %", "Çeçələ barmaqlar %": "Çeçələ barmaqlar %", SFB: "SFB %",
      "Əl alternasiyası %": "Əl alternasiyası %", "Sıra sıçrayışı %": "Sıra sıçrayışı %", COST: "Xərc"}
CNAME = {"kitab": "kitab", "şərh": "şərh", "vikipediya": "viki"}
for m, lab in AZ.items():
    for c in CORP:
        vals = [WIDE[m][f"{n} ({c})"].replace(".", ",") for n in LAY]
        if m == COST:
            vals = [f(float(WIDE[m][f"{n} ({c})"]), 2, "claude") for n in LAY]
        lines = [ln for ln in RAW["claude"].splitlines() if ln.startswith(f"| {lab} ({CNAME[c]}) |")]
        got = [v.strip() for v in lines[0].split("|")[2:-1]] if lines else None
        RESULTS.append((got == vals, "claude", f"CLAUDE.md cədvəli: {lab} ({c})",
                        "" if got == vals else f"mətndə {got}, CSV-də {vals}"))

# ---------------------------------------------------------------- 3. Annotasiya və 4.1
fl = FL["PÜŞUD"]
idx = float(fl["L index"]) + float(fl["R index"])
need("PÜŞUD şəhadət barmaqları", f"places {f(idx, 0)}% of keystrokes", "tex")
need("PÜŞUD şəhadət barmaqları (md)", f"PÜŞUD's finger loads, {f(idx, 0)}% on the index fingers", "md")
need("SFB PÜŞUD / QÜERTY-Az (annotasiya)",
     f"{f(LONG[('kitab', 'PÜŞUD', SFB)], 1)}% of its within-word bigrams", "tex")
need("SFB PÜŞUD (annotasiya, md)", f"PÜŞUD {f(LONG[('kitab', 'PÜŞUD', SFB)], 1)}%", "md")
need("SFB QÜERTY-Az (annotasiya)", f"{f(LONG[('kitab', 'QÜERTY-Az', SFB)], 1)}% of within-word bigrams are typed with the same finger", "md", "tex")
need("QÜERTY-Az orta sıra və çeçələ (annotasiya)", f"only {f(LONG[('kitab', 'QÜERTY-Az', HOME)], 0)}% of keystrokes fall on the home row, "
     f"the little fingers type {f(LONG[('kitab', 'QÜERTY-Az', 'Çeçələ barmaqlar %')], 0)}% of letters", "tex")
need("QÜERTY-Az orta sıra və çeçələ (annotasiya, md)", f"places only {f(LONG[('kitab', 'QÜERTY-Az', HOME)], 0)}% of keystrokes on the home row; "
     f"the little fingers type {f(LONG[('kitab', 'QÜERTY-Az', 'Çeçələ barmaqlar %')], 0)}% of letters", "md")
need("QÜERTY-Az: Windows-un əsas Azərbaycan klaviaturası (Microsoft, 2024)", "primary keyboard of the Azerbaijani input profile in Windows (Microsoft, 2024)", "md")
absent("Köhnə iddia: əksər yazanlar (istifadə statistikası yoxdur)", "It is the layout most Azerbaijani typists use", "md")
absent("Köhnə iddia: əksər yazanlar (annotasiya)", "Most Azerbaijani typists use QWERTY-Az", "md")
need("SFB və alternasiya QÜERTY+6 (annotasiya)",
     f"to {f(LONG[('kitab', 'QÜERTY+6', SFB)], 1)}% and raises hand alternation from "
     f"{f(LONG[('kitab', 'QÜERTY-Az', 'Əl alternasiyası %')], 0)}% to "
     f"{f(LONG[('kitab', 'QÜERTY+6', 'Əl alternasiyası %')], 0)}%", "tex")
need("Annotasiya: SFB və çeçələ (md)", f"cut same-finger bigrams to {f(LONG[('kitab', 'QÜERTY+6', SFB)], 1)}% and little-finger load to "
     f"{f(LONG[('kitab', 'QÜERTY+6', 'Çeçələ barmaqlar %')], 0)}%", "md")
need("Ölçülmüş xərc (annotasiya)",
     f"from {f(ms('kitab', 'QÜERTY-Az'), 1)} ms to {f(ms('kitab', 'QÜERTY+6'), 1)} ms", "tex")
for r in TOP[:6]:
    tail = " of all bigrams)" if r["sıra"] == "1" else ")"
    need("PÜŞUD-un ən böyük SFB-ləri", f"*{r['bigram']}* ({f(float(r['bütün bigramların %-i']), 2)}%{tail}", "md")
need("Şəhadət barmaq yükü", f"{f(float(fl['L index']), 1)}% of all letters and the right index finger "
     f"{f(float(fl['R index']), 1)}%", "md")
need("Şəhadət barmaq yükü", f"{f(float(fl['L index']), 1)}% and {f(float(fl['R index']), 1)}% of all letters, against "
     f"{f(float(FL['QÜERTY-Az']['L index']), 1)}% and {f(float(FL['QÜERTY-Az']['R index']), 1)}%", "tex")
need("Şəhadət barmaq yükü (QÜERTY-Az)", f"these shares are {f(float(FL['QÜERTY-Az']['L index']), 1)}% and "
     f"{f(float(FL['QÜERTY-Az']['R index']), 1)}%", "md")
need("PÜŞUD orta sıra", f"from {f(LONG[('kitab', 'QÜERTY-Az', HOME)], 0)}% to {f(LONG[('kitab', 'PÜŞUD', HOME)], 0)}%", "md")
fact("PÜŞUD hər iki xərcdə QÜERTY-Az-dan yaxşıdır",
     LONG[("kitab", "PÜŞUD", COST)] < LONG[("kitab", "QÜERTY-Az", COST)] and ms("kitab", "PÜŞUD") < ms("kitab", "QÜERTY-Az"))
# PÜŞUD 30 hərfi yerindən oynadır (yalnız o və ü yerində qalır)
same = sorted(ch for ch in LAYOUTS["PÜŞUD"] if LAYOUTS["PÜŞUD"][ch] == LAYOUTS["QÜERTY-Az"][ch])
fact("PÜŞUD: 30 hərf yerini dəyişir, yalnız o və ü qalır", same == ["o", "ü"], f"yerində qalanlar: {same}")
need("PÜŞUD: 30 hərf", f"relocates {32 - len(same)} of the 32 letters", "md")
keep = sum(LAYOUTS["QÜERTY+6"][ch] == LAYOUTS["QÜERTY-Az"][ch] for ch in LAYOUTS["QÜERTY-Az"])
fact("QÜERTY+6: 20 düymə yerində qalır", keep == 20, f"hesablanan: {keep}")

# ---------------------------------------------------------------- 4. k əyrisi (4.2)
for c in CORP:
    kc = next(k for k in range(13) if float(KC[(k, c)][COST]) < float(KC[(k, c)]["PÜŞUD xərc"]))
    fact(f"A xərci: PÜŞUD-u keçmək üçün lazım olan k ({c})", kc == {"kitab": 3, "şərh": 2, "vikipediya": 3}[c], f"hesablanan k={kc}")
    km = next(k for k in range(13) if float(MKC[(c, VA, k)]["ms"]) < float(MKC[(c, VA, k)]["PÜŞUD ms"]))
    fact(f"B xərci: PÜŞUD-u keçmək üçün lazım olan k ({c})", km == 3, f"hesablanan k={km}")
cl6 = [f(float(KC[(6, c)]["Bağlanmış fərq %"]), 1) for c in CORP]
need("6 dəyişmə bağlanmış fərq (A)", f"closes {cl6[0]}% (books), {cl6[1]}% (comments), and {cl6[2]}% (Wikipedia)", "md")
need("6 dəyişmə bağlanmış fərq (A)", f"closes {cl6[0]}%, {cl6[1]}%, and {cl6[2]}% of the cost-A gap", "tex")
need("6 dəyişmə bağlanmış fərq (A)", "**" + " / ".join(f(float(KC[(6, c)]["Bağlanmış fərq %"]), 1, "claude") for c in CORP), "claude")
clb = []
for c in CORP:
    m0, m6 = (float(MKC[(c, VA, k)]["ms"]) for k in (0, 6))
    mo = float(MKC[(c, VA, 0)]["Optimal ms"])
    clb.append(100 * (m0 - m6) / (m0 - mo))
# Məqalədə B üçün yalnız eyni modelin optimumu ilə müqayisə (rəy: A-optimumuna qədər fərq iki modeli qarışdırır)
gb = [float(SAM[(c, "QÜERTY+6")]["bağlanmış fərq % (ölçülmüş)"]) for c in CORP]
need("6 dəyişmə bağlanmış fərq (B, B-optimuma qədər)",
     f"closes {f(gb[0], 1)}%, {f(gb[1], 1)}%, and {f(gb[2], 1)}% of the gap between QWERTY-Az and the cost-B optimum", "md")
need("6 dəyişmə bağlanmış fərq (B, B-optimuma qədər)",
     f"and {f(gb[0], 1)}%, {f(gb[1], 1)}%, and {f(gb[2], 1)}% of the cost-B gap to the cost-B optimum", "tex")
need("Annotasiya: 56–60%", f"and {f(min(gb), 0)}–{f(max(gb), 0)}% under cost B", "md", "tex")
absent("Qarışıq metrik (B, A-optimumuna qədər)", "of the gap to the cost-A optimum", "md", "tex")
need("6 dəyişmə bağlanmış fərq (B)", " / ".join(f(v, 1, "claude") for v in clb) + "%-ni bağlayır", "claude")
rng = [float(KC[(6, c)]["Bağlanmış fərq %"]) for c in CORP]
need("Annotasiya: 70–75%", f"Six swaps close {f(min(rng), 0)}–{f(max(rng), 0)}% of the gap", "tex")  # md annotasiyası 06.12.2026-da qısaldıldı (≤ 250 söz)
need("12 dəyişmə", f"Twelve swaps close {f(float(KC[(12, 'kitab')]['Bağlanmış fərq %']), 1)}% (books", "md")
need("SFB monoton deyil",
     f"from {f(float(KC[(2, 'kitab')][SFB]), 2)}% to {f(float(KC[(3, 'kitab')][SFB]), 2)}%", "md", "tex")
for c in CORP:
    mk = [float(MKC[(c, VA, k)]["ms"]) for k in range(13)]
    fact(f"Ölçülmüş xərclə minimum k=11-dədir, k=12 k=10-dan pisdir ({c})",
         mk.index(min(mk)) == 11 and mk[12] > mk[10], f"ms: {mk}")
need("Ölçülmüş k əyrisinin minimumu", "lowest at *k* = 11 on every corpus; the twelfth swap raises it again", "md")
need("Ölçülmüş k əyrisinin minimumu", "the minimum is at k=11 on every corpus", "tex")

# Bigram sinifləri
A = [r for r in BC if r["sinif"].startswith("A")]
B = [r for r in BC if r["sinif"].startswith("B")]
sa, sb = sum(float(r["kitab payı %"]) for r in A), sum(float(r["kitab payı %"]) for r in B)
need("A sinfi", f"removes {len(A)} same-finger bigram types, accounting for {f(sa, 2)}%", "md")
need("B sinfi", f"creates {len(B)} new ones, accounting for {f(sb, 2)}%", "md")
need("A sinfi", f"removes {len(A)} same-finger bigram types ({f(sa, 2)}% of text", "tex")
need("B sinfi", f"creates {len(B)} ({f(sb, 2)}%", "tex")
need("A − B", f"net reduction of {f(sa - sb, 2)} percentage points", "md")
fact("A − B = SFB düşüşü", f(sa - sb, 2) == f(LONG[("kitab", "QÜERTY-Az", SFB)] - LONG[("kitab", "QÜERTY+6", SFB)], 2))
need("A sinfi (plan)", f"{len(A)} bigram, kitab mətninin {f(sa, 2, 'plan')}%-i", "plan")
need("B sinfi (plan)", f"{len(B)} bigram, mətnin {f(sb, 2, 'plan')}%-i", "plan")
need("A sinfi (ön qeydiyyat)", f"(class A, {len(A)} types)", "prereg")

# ---------------------------------------------------------------- 5. Ölçülmüş xərc (4.3)
for n, md_l, tex_l in [("QÜERTY-Az", "QWERTY-Az", "QWERTY-Az"), ("PÜŞUD", "PÜŞUD", "PÜŞUD"),
                       ("QÜERTY+6", "QWERTY+6", "\\qsix{}"), ("Optimal", "Best found (cost A)", "Optimal (cost A)")]:
    vals = [f(ms(c, n), 1) for c in CORP]
    table("Cədvəl 5", "md", "**Table 7.**", md_l, vals)
    table("Cədvəl 2", "tex", r"\label{tab:costB}", tex_l, vals)
vals = [f(float(SAM[(c, "Optimal (ölçülmüş)")]["ölçülmüş ms"]), 1) for c in CORP]
table("Cədvəl 5", "md", "**Table 7.**", "Best found (cost B)", vals)
table("Cədvəl 2", "tex", r"\label{tab:costB}", "Optimal (cost B)", vals)
d = [-float(MC[(c, VA, "QÜERTY+6 − PÜŞUD")]["ms"]) for c in CORP]
need("QÜERTY+6 PÜŞUD-dan sürətlidir", f"{f(min(d), 1)}–{f(max(d), 1)} ms faster", "md", "tex")
need("QÜERTY+6 PÜŞUD-dan sürətlidir", f"{f(min(d), 1, 'claude')}–{f(max(d), 1, 'claude')} ms sürətlidir", "claude")
r = MC[("kitab", VA, "QÜERTY+6 − PÜŞUD")]
need("CI (kitab)", f"[{f(float(r['CI 2.5%']), 2)}, {f(float(r['CI 97.5%']), 2)}]", "md", "tex")
need("CI (kitab)", f"{f(float(r['ms']), 2)} ms", "md", "tex")
fact("B′ variantında sıralama eynidir", all(
    float(MC[(c, v, "QÜERTY+6")]["ms"]) < float(MC[(c, v, "PÜŞUD")]["ms"]) < float(MC[(c, v, "QÜERTY-Az")]["ms"])
    for c in CORP for v in {k[1] for k in MC}))
fact("Bütün ölçülmüş fərq CI-ləri sıfırı əhatə etmir", all(
    float(x["CI 97.5%"]) < 0 for k, x in MC.items() if "−" in k[2]))
mopt = float(SAM[("kitab", "Optimal (ölçülmüş)")][COST])
need("Ölçülmüş optimum A xərcində", f"scores {f(mopt, 3)} under cost A", "md", "tex")
need("A optimumu", f"cost-A optimum ({f(SAMOD[('kitab', 'Optimal (model, SA v3)')], 3)})", "md", "tex")
need("QÜERTY+6 A xərci", f"({f(SAMOD[('kitab', 'QÜERTY+6')], 3)})", "md", "tex")
fact("Model optimumu ölçülmüş xərclə 2-ci yerdədir",
     sorted((float(x["ölçülmüş ms"]), k[1]) for k, x in SAM.items() if k[0] == "kitab")[1][1] == "Optimal")
g = {c: SAM[(c, "QÜERTY+6 (ölçülmüş acgöz)")] for c in CORP}
need("Ölçülmüş acgöz", f"({f(float(g['kitab']['ölçülmüş ms']), 1)} ms on books)", "md")
need("Ölçülmüş acgöz", f"({f(float(g['kitab']['ölçülmüş ms']), 1)} ms)", "tex")
# 3 onluq: sa_measured.csv 4 onluqla yazılır (məs. 1.8045), ikiqat yuvarlaqlaşdırmanın qarşısını almaq üçün log-dan
_gA = re.findall(r"QÜERTY\+6 \(ölçülmüş acgöz\)\s.*?model xərci ([\d.]+)", log("sa_measured_log.txt"))
assert len(_gA) == 3
need("Ölçülmüş acgöz A xərcində",
     " / ".join(_gA) + " against PÜŞUD's " +
     " / ".join(f(float(SAM[(c, 'PÜŞUD')][COST]), 3) for c in CORP), "md")
need("Ölçülmüş acgöz vikidə PÜŞUD-a uduzur",
     f"({_gA[2]} vs. {f(float(SAM[('vikipediya', 'PÜŞUD')][COST]), 3)})", "tex")
fact("Ölçülmüş acgöz vikidə PÜŞUD-a uduzur",
     float(g["vikipediya"][COST]) > float(SAM[("vikipediya", "PÜŞUD")][COST]))
clm = [float(SAM[(c, "QÜERTY+6")]["bağlanmış fərq % (ölçülmüş)"]) for c in CORP]
need("B optimumuna qədər bağlanmış fərq", f"{f(min(clm), 0)}–{f(max(clm), 0)}% relative to the cost-B optimum", "md")
need("Ümumi aralıq", f"{f(min(clm), 0)}–{f(max(rng), 0)}% of the", "md", "tex")
need("Ölçülmüş yuxarı sərhəd", f"({f(float(SAM[('kitab', 'Optimal (ölçülmüş)')]['ölçülmüş ms']), 2)} ms)", "md", "tex")

# ---------------------------------------------------------------- 6. Həssaslıq
combos = {(r["SFB_PEN"], r["SAME_HAND_PEN"], r["ROW_JUMP_PEN"]) for r in SENS}
okc = sum(r["tam sıralama gözlənilən"] == "True" for r in SENS)
need("Həssaslıq: kombinasiya sayı", f"for all {len(combos)} penalty-weight settings tested", "tex")
need("Həssaslıq: kombinasiya sayı (md)", f"for all {len(combos)} weight settings", "md")
need("Həssaslıq: 81/81", f"({okc}/{len(SENS)})", "md")
need("Həssaslıq: 81/81", f"holds in {okc} of {len(SENS)} cases", "tex")
marg = [(float(r["xərc PÜŞUD"]) - float(r["xərc QÜERTY+6"]), r) for r in SENS]
mn, mx = min(marg, key=lambda x: x[0]), max(marg, key=lambda x: x[0])
need("Həssaslıq: fərq aralığı", f"from {f(mn[0], 3)} to {f(mx[0], 3)}", "md", "tex")
fact("Ən kiçik fərq (1, 0, 0)-dadır",
     (float(mn[1]["SFB_PEN"]), float(mn[1]["SAME_HAND_PEN"]), float(mn[1]["ROW_JUMP_PEN"])) == (1, 0, 0))

# ---------------------------------------------------------------- 7. Test korpusları və bootstrap
for m, lab in [(SFB, "Same-finger %"), (HOME, "Home row %"), (COST, "Cost A")]:
    for c, cn in [("şərh", "Comments"), ("vikipediya", "Wikipedia")]:
        table("Cədvəl 7", "md", "**Table 10.**", f"{lab} | {cn}", [WIDE[m][f"{n} ({c})"] for n in LAY])
for c, cn in [("şərh", "comments"), ("vikipediya", "Wikipedia")]:
    v = [WIDE[SFB][f"{n} ({c})"] for n in LAY]
    need("Test korpuslarında SFB", f"{v[0]}%, {v[1]}%, {v[2]}%, and {v[3]}% on {cn}", "tex")
single = [x for x in BOOT if "−" not in x["müqayisə"]]
hw = lambda met: [(float(x["CI 97.5%"]) - float(x["CI 2.5%"])) / 2 for x in single if x["metrika"] == met]  # noqa: E731
need("Bootstrap SFB yarım-eni", f"±{f(min(hw(SFB)), 2)}–{f(max(hw(SFB)), 2)}", "md", "tex")
need("Bootstrap xərc yarım-eni", f"±{f(min(hw(COST)), 3)}–{f(max(hw(COST)), 3)}", "md")
bq = {(x["korpus"], x["müqayisə"], x["metrika"]): x for x in BOOT}
x = bq[("kitab", "QÜERTY+6 − PÜŞUD", HOME)]
need("PÜŞUD-un orta sıra üstünlüyü", f"+{f(-float(x['nöqtə']), 2)} points on books, 95% CI "
     f"[{f(-float(x['CI 97.5%']), 2)}, {f(-float(x['CI 2.5%']), 2)}]", "md")
need("PÜŞUD-un orta sıra üstünlüyü", f"(+{f(-float(x['nöqtə']), 2)} points on books)", "tex")
x = bq[("kitab", "QÜERTY+6 − PÜŞUD", "Çeçələ barmaqlar %")]
need("PÜŞUD-un çeçələ üstünlüyü", f"-{f(float(x['nöqtə']), 2)} points on books, CI "
     f"[-{f(float(x['CI 97.5%']), 2)}, -{f(float(x['CI 2.5%']), 2)}]", "md")
need("PÜŞUD-un çeçələ üstünlüyü", f"(-{f(float(x['nöqtə']), 2)} points)", "tex")
zero = [k for k, x in bq.items() if "−" in k[1] and float(x["CI 2.5%"]) <= 0 <= float(x["CI 97.5%"])]
fact("Heç bir cütləşmiş fərq sıfırı əhatə etmir (təkrarsız korpus)", zero == [], f"sıfırı əhatə edənlər: {zero}")
x = bq[("kitab", "QÜERTY+6 − PÜŞUD", "Sol əl %")]
need("Sol əl istisnası", f"{f(float(x['nöqtə']), 2)} points, 95% CI [{f(float(x['CI 2.5%']), 2)}, {f(float(x['CI 97.5%']), 2)}]", "md")
need("Sol əl istisnası", f"({f(float(x['nöqtə']), 2)} points, CI [{f(float(x['CI 2.5%']), 2)},{f(float(x['CI 97.5%']), 2)}])", "tex")
v6 = [WIDE[SFB][f"QÜERTY+6 ({c})"] for c in CORP]
need("Registr fərqi", f"{v6[0]}, {v6[1]}, and {v6[2]}%", "tex")

# ---------------------------------------------------------------- 8. Optimumlar (4.6)
sm = log("sa_model_log.txt")
v1, v1o = re.search(r"Optimal v1: ([\d.]+);\s+2-opt-dan sonra: ([\d.]+)", sm).groups()
need("v1 xərci", f"{f(v1, 3)} on books", "tex")
need("v1 + 2-opt", f"reduces it to {f(v1o, 3)}", "tex")
best = SAMOD[("kitab", "Optimal (model, SA v3)")]
need("v3 xərci", f"{f(best, 5)}", "md", "tex")
need("v3 xərci", f"v3 = {f(best, 5, 'claude')}", "claude")
sa_hit = re.search(r"ən yaxşı nəticəyə çatan seed-lər: (\d+)/(\d+)", sm).groups()
ils_hit = re.search(r"ən yaxşıya çatan ILS seed-ləri: (\d+)/(\d+)", sm).groups()
need("SA seed-ləri (A)", f"Four of the {sa_hit[1]} SA runs" if sa_hit[0] == "4" else f"{sa_hit[0]} of the {sa_hit[1]}", "md")
need("SA seed-ləri (A)", f"Four of {sa_hit[1]} SA runs" if sa_hit[0] == "4" else f"{sa_hit[0]} of {sa_hit[1]}", "tex")
need("ILS seed-ləri (A)", f"{ils_hit[0]} of the {ils_hit[1]} independent ILS runs", "md")
need("ILS seed-ləri (A)", f"{ils_hit[0]} of {ils_hit[1]} ILS runs", "tex")
smm = log("sa_measured_log.txt")
sab = re.search(r"ən yaxşı nəticəyə çatan seed-lər: (\d+)/(\d+)", smm).groups()
ilb = re.search(r"ən yaxşıya çatan ILS seed-ləri: (\d+)/(\d+)", smm).groups()
need("SA/ILS seed-ləri (B)", f"{sab[0]} of {sab[1]} SA runs and all {ilb[0]} ILS runs", "md")
need("SA/ILS seed-ləri (B)", f"{sab[0]} of {sab[1]} SA runs and {ilb[0]} of {ilb[1]} ILS runs", "tex")
fact("ILS (B) hamısı eyni", ilb[0] == ilb[1])

# ---------------------------------------------------------------- 9. Ən yaxşı k-dəyişmə (4.7)
ks = log("kswap_optimal_log.txt")
nenum = re.search(r"model A: tam sayılan düzülüş ([\d,]+)", ks).group(1)
need("Tam sayma", nenum, "md", "tex")
fact("k ≤ 3: ILS dəqiq optimumu tapır (16/16, hər iki model)",
     all(KS[(m, k)]["ILS = dəqiq"] == "True" and KS[(m, k)]["ILS ən yaxşıya çatan iş"] == "16/16"
         for m in "AB" for k in (1, 2, 3)))
fact("Model A: acgöz k ≤ 4-də ən yaxşıya bərabərdir, k=5-də yox",
     all(KS[("A", k)]["acgöz = ən yaxşı"] == "True" for k in (1, 2, 3, 4)) and KS[("A", 5)]["acgöz = ən yaxşı"] == "False")
fact("Model A, k=4: ILS 16/16", KS[("A", 4)]["ILS ən yaxşıya çatan iş"] == "16/16")
for k in (1, 2, 3, 4, 6, 12):
    a, b = KS[("A", k)], KS[("B", k)]
    vals = [f(float(a["acgöz xərc"]), 4), f(float(a["ən yaxşı k xərc"]), 4), f(float(a["acgöz, ən yaxşının qazancının %-i"]), 1),
            f(float(b["acgöz xərc"]), 2), f(float(b["ən yaxşı k xərc"]), 2), f(float(b["acgöz, ən yaxşının qazancının %-i"]), 1)]
    table("Cədvəl 2", "md", "**Table 3.**", str(k), vals)
    table("Cədvəl 4", "tex", r"\label{tab:kswap}", str(k), vals)
share = lambda m: [float(KS[(m, k)]["acgöz, ən yaxşının qazancının %-i"]) for k in range(1, 13)]  # noqa: E731
s6 = f(float(KS[("A", 6)]["acgöz, ən yaxşının qazancının %-i"]), 1)
need("k=6 payı", f"attain {s6}% of the", "tex")  # md annotasiyasından çıxdı
need("k=6 payı", f"attains {s6}%", "md", "tex")
need("Minimum pay (A)", f"at least {f(min(share('A')), 1)}%", "md", "tex")
need("Minimum pay (B)", f"at least {f(min(share('B')), 1)}% under cost B", "tex")
need("Minimum pay (B, md)", f"and {f(min(share('B')), 1)}% under cost B", "md")
need("ILS k=6", f"{KS[('A', 6)]['ILS ən yaxşıya çatan iş'].replace('/', ' of ')} runs", "md")
fact("Ən yaxşı 6 (A) = (a k) (e m) (f n) (h ə) (i j) (y ü)", KS[("A", 6)]["ən yaxşı dövrlər"] == "(a k) (e m) (f n) (h ə) (i j) (y ü)")
moved = lambda cyc: set(re.sub(r"[() ]", "", cyc))  # noqa: E731
q6moved = {ch for ch in LAYOUTS["QÜERTY+6"] if LAYOUTS["QÜERTY+6"][ch] != LAYOUTS["QÜERTY-Az"][ch]}
fact("Ən yaxşı 6 eyni 12 hərfi oynadır", moved(KS[("A", 6)]["ən yaxşı dövrlər"]) == q6moved and len(q6moved) == 12)
fact("Ən yaxşı 3-də j↔ə var, ən yaxşı 6-da yoxdur (iç-içə deyil)",
     "(j ə)" in KS[("A", 3)]["ən yaxşı dövrlər"] and "(j ə)" not in KS[("A", 6)]["ən yaxşı dövrlər"])
q, bb = B6[("kitab", "QÜERTY+6 (acgöz A)")], B6[("kitab", "ən yaxşı 6 (A)")]
fact("kswap_best6: QÜERTY+6 sətri metrics ilə eynidir",
     f(float(q["SFB %"]), 2) == WIDE[SFB]["QÜERTY+6 (kitab)"] and f(float(q["xərc A"]), 5) == f(SAMOD[("kitab", "QÜERTY+6")], 5))
need("Ən yaxşı 6: A xərci", f"{f(float(bb['xərc A']), 4)} against {f(float(q['xərc A']), 4)}", "md", "tex")
need("Ən yaxşı 6: SFB", f"({f(float(bb['SFB %']), 2)}% vs {f(float(q['SFB %']), 2)}%)", "md")
need("Ən yaxşı 6: SFB", f"{f(float(bb['SFB %']), 2)}% against {f(float(q['SFB %']), 2)}%", "tex")
fact("Ən yaxşı 6: kitabda B xərci QÜERTY+6 ilə 0,1 ms-dən az fərqlənir",
     abs(float(bb["xərc B (ms)"]) - float(q["xərc B (ms)"])) < 0.1 and f(float(q["xərc B (ms)"]), 2) == "153.82")
need("Ən yaxşı 6: B xərci", f"({f(float(bb['xərc B (ms)']), 2)} ms against {f(float(q['xərc B (ms)']), 2)} ms for QWERTY+6)", "md")
need("Ən yaxşı 6: B xərci", f"({f(float(bb['xərc B (ms)']), 2)} vs {f(float(q['xərc B (ms)']), 2)} ms)", "tex")
need("Ən yaxşı 6: sıçrayış", f"({f(float(bb['sıçrayış %']), 2)}% vs {f(float(q['sıçrayış %']), 2)}%)", "md", "tex")
db = [float(B6[(c, "QÜERTY+6 (acgöz A)")]["xərc B (ms)"]) - float(B6[(c, "ən yaxşı 6 (A)")]["xərc B (ms)"])
      for c in ("şərh", "vikipediya")]
need("Ən yaxşı 6: test korpuslarında B", f"{f(min(db), 1)}–{f(max(db), 1)} ms lower", "md", "tex")

# "yeganə" iddiası: ən yaxşı 6 (A və B) də hər iki modeldə, 3 korpusda PÜŞUD-u keçir
for lay in ("ən yaxşı 6 (A)", "ən yaxşı 6 (B)"):
    fact(f"{lay} hər iki modeldə PÜŞUD-u keçir", all(
        float(B6[(c, lay)]["xərc A"]) < float(B6[(c, "PÜŞUD")]["xərc A"])
        and float(B6[(c, lay)]["xərc B (ms)"]) < float(B6[(c, "PÜŞUD")]["xərc B (ms)"]) for c in CORP))
absent("'Yeganə altı dəyişmə' iddiası (səhvdir)", "only six-swap layout", "md", "tex")
absent("'Yeganə altı dəyişmə' iddiası (səhvdir)", "dayanıqlı qalan seçim odur", "claude")
absent("'Dominates' (Pareto üstünlüyü yoxdur)", "dominates PÜŞUD", "md", "tex")
# PÜŞUD-un əsası: tam mətn əlçatan deyil, rəsmi annotasiya "yalnız tək hərf" demir (bax CLAUDE.md, 1-ci tapıntı)
absent("'Yalnız tək hərf tezliyi' iddiası (mənbə ilə təsdiqlənmir)", "single-letter frequencies only", "md", "tex")
absent("'Yalnız tək hərf tezliyi' iddiası (mənbə ilə təsdiqlənmir)", "ignores letter sequences", "md", "tex")
absent("'Yalnız tək hərf tezliyi' iddiası (mənbə ilə təsdiqlənmir)", "yalnız tək hərf tezliyinə baxıb", "claude")
absent("İstifadə statistikası olmadan qəti iddia", "it has not displaced QWERTY-Az", "md", "tex")
absent("SentimentAZ istinadı (müəllifin qərarı ilə çıxarılıb)", "SentimentAZ", "md", "tex")
absent("Əfəndiyev TODO-su (müəllif təsdiqləyib)", "author to confirm", "md", "tex")
# Abbasov et al. (2009) tam mətni: dizaynda K2+K3 (eyni barmaq) meyarı var, köhnə iddialar səhvdir
for needle in ("none of them mentions same-finger", "do not mention same-finger letter pairs",
               "do not include same-finger letter sequences", "was not available to us",
               "considered bigram statistics", "unigram objective"):
    absent("Köhnə iddia: PÜŞUD eyni barmaq cütlərinə baxmayıb (səhvdir)", needle, "md", "tex")

# ---------------------------------------------------------------- 9a. PÜŞUD-un orijinal dizaynı (pusud_original.py)
PO = {(r["korpus"], r["variant"], r["düzülüş"]): r for r in rows("pusud_original.csv")}
CV = {r["korpus"]: float(r["sait–samit cütlərinin SFB-dəki payı %"]) for r in rows("pusud_cv_sfb.csv")}
need("Sait–samit payı (kitab)", f"{f(CV['kitab'], 1)}% of its same-finger bigrams pair a vowel with a consonant", "tex")
need("Sait–samit payı (3 korpus)", f"{f(CV['kitab'], 1)}% of PÜŞUD's same-finger bigrams pair a vowel with a consonant (books; "
     f"{f(CV['şərh'], 1)}% on comments, {f(CV['vikipediya'], 1)}% on Wikipedia)", "md")
need("Sait–samit payı (aralıq)", f"({f(min(CV.values()), 1)}–{f(max(CV.values()), 1)}% across corpora)", "tex")
for d in ("claude",):
    need("Sait–samit payı", f"{f(CV['kitab'], 1, d)}% (kitab) / {f(CV['şərh'], 1, d)}% (şərh) / {f(CV['vikipediya'], 1, d)}% (viki)", d)
LS, KEY = "lər/lar düyməli", ("kitab", "lər/lar düyməli", "PÜŞUD")
share = float(PO[KEY]["lər/lar ilə yığılan hərf %"])
pk, qa = PO[KEY], PO[("kitab", "adi", "QÜERTY+6")]
need("lər/lar payı", f"{f(share, 2)}% of letters on books", "md", "tex")
need("lər/lar SFB", f"{WIDE[SFB]['PÜŞUD (kitab)']}% → {f(float(pk['SFB %']), 2)}%", "md")
need("lər/lar SFB", f"same-finger rate is {pk['SFB %']}%", "tex")
need("lər/lar xərclər", f"({pk['xərc A']} and {pk['xərc B (ms)']} ms) stay above those of QWERTY+6 without the keys "
     f"({qa['xərc A']} and {qa['xərc B (ms)']} ms)", "md")
need("lər/lar xərclər", f"({pk['xərc A']}, {pk['xərc B (ms)']} ms) stay above", "tex")
need("lər/lar xərclər", f"({qa['xərc A']}, {qa['xərc B (ms)']} ms) on all corpora", "tex")
need("lər/lar (CLAUDE)", f"PÜŞUD SFB {f(pk['SFB %'], 2, 'claude')}%, xərc A {f(pk['xərc A'], 3, 'claude')}, "
     f"B {f(pk['xərc B (ms)'], 1, 'claude')} ms", "claude")
need("lər/lar payı (CLAUDE)", f"hərflərin {f(share, 2, 'claude')}%-i", "claude")
fact("lər/lar düyməli PÜŞUD hər korpusda adi QÜERTY+6-dan pisdir (SFB, A, B)", all(
    float(PO[(c, LS, "PÜŞUD")][m]) > float(PO[(c, "adi", "QÜERTY+6")][m])
    for c in CORP for m in ("SFB %", "xərc A", "xərc B (ms)")))
ORD = ["Optimal", "QÜERTY+6", "PÜŞUD", "QÜERTY-Az"]
fact("lər/lar hamıya verilsə də sıralama dəyişmir", all(
    [float(PO[(c, LS, x)][m]) for x in ORD] == sorted(float(PO[(c, LS, x)][m]) for x in ORD)
    for c in CORP for m in ("xərc A", "xərc B (ms)")))
gain = 100 * (float(PO[("kitab", "adi", "QÜERTY-Az")]["xərc B (ms)"]) - float(PO[("kitab", "adi", "PÜŞUD")]["xərc B (ms)"])) \
    / float(PO[("kitab", "adi", "QÜERTY-Az")]["xərc B (ms)"])
need("PÜŞUD-un QÜERTY-Az-a qarşı qazancı (B)", f"gain over QWERTY-Az at {f(gain, 1)}%", "md", "tex")
need("PÜŞUD-un QÜERTY-Az-a qarşı qazancı (B)", f"qazancı {f(gain, 1, 'claude')}%-dir", "claude")

# ---------------------------------------------------------------- 9b. Öyrənmə yükü və eyni əl variantı (learning_burden.py)
LB = {(r["korpus"], r["seriya"], r["k"]): r for r in rows("learning_burden.csv")}
LBROW = {"QWERTY+6": ("acgöz", "6"), "Same-hand +6": ("acgöz, eyni əl", "6"), "PÜŞUD": ("PÜŞUD", ""), "Optimal": ("Optimal", "")}
fl_ = lambda r, k, d: f(float(r[k]), d)  # noqa: E731
for lab, key in LBROW.items():
    r = LB[("kitab", *key)]
    vals = [r["yerini dəyişən hərf"]] + [fl_(r, k, 2) for k in ("basma payı %", "eyni barmaq %", "eyni əl, başqa barmaq %",
            "o biri əl %", "orta yerdəyişmə (düymə)", "SFB %", "alternasiya %")] + [fl_(r, "xərc A", 4), fl_(r, "xərc B (ms)", 2)]
    table("Cədvəl 4 (yük)", "md", "**Table 5.**", "Best found" if lab == "Optimal" else lab, vals)
    table("Cədvəl 3", "tex", r"\label{tab:burden}", lab,
          [fl_(r, k, 2) for k in ("basma payı %", "o biri əl %", "orta yerdəyişmə (düymə)", "SFB %")]
          + [fl_(r, "xərc A", 3), fl_(r, "xərc B (ms)", 1)])
q6b, shb = LB[("kitab", "acgöz", "6")], LB[("kitab", "acgöz, eyni əl", "6")]
fact("QÜERTY+6 = Cədvəl 1 (learning_burden ilə analysis eynidir)",
     abs(float(q6b["xərc A"]) - LONG[("kitab", "QÜERTY+6", COST)]) < 1e-4 and float(q6b["SFB %"]) == round(LONG[("kitab", "QÜERTY+6", SFB)], 2))
fact("QÜERTY+6-nın 4 dəyişməsi hərfi o biri ələ keçirir",
     [f"{a}↔{b}" for a, b in [tuple(x.split("↔")) for x in q6b["dəyişmələr"].split("+")]
      if (LAYOUTS["QÜERTY-Az"][a][1] <= 4) != (LAYOUTS["QÜERTY-Az"][b][1] <= 4)] == ["f↔n", "a↔k", "m↔ü", "e↔y"])
need("Eyni əl dəyişmələri", "gives " + ", ".join(shb["dəyişmələr"].split("+")), "md")
need("Eyni əl dəyişmələri", "(" + ", ".join(shb["dəyişmələr"].split("+")) + ")", "md")
need("Annotasiya: o biri ələ", f"{fl_(q6b, 'o biri əl %', 2)}% of keystrokes move to the other hand", "md")
need("Eyni əl: yerdəyişmə (bölmə 5)", f"more than halves the mean displacement ({fl_(shb, 'orta yerdəyişmə (düymə)', 2)} against "
     f"{fl_(q6b, 'orta yerdəyişmə (düymə)', 2)} keys)", "md")
need("Eyni əl: orta sıra, alternasiya, çeçələ", f"home-row share of {fl_(shb, 'orta sıra %', 2)}%, but hand alternation cannot change "
     f"({fl_(shb, 'alternasiya %', 2)}%) and the little fingers keep {fl_(shb, 'çeçələ %', 2)}%", "md")
fact("Eyni əl alternasiyası QÜERTY-Az ilə eynidir", shb["alternasiya %"] == LB[("kitab", "acgöz", "0")]["alternasiya %"])
need("Eyni əl SFB", f"({fl_(shb, 'SFB %', 2)}% against {fl_(q6b, 'SFB %', 2)}%)", "md")
need("Eyni əl: eyni barmaq payı", f"{fl_(shb, 'eyni barmaq %', 2)}% of keystrokes stay on the same finger", "md")
need("Qazanc müqayisəsi", f"same-hand +6 reaches cost A {fl_(shb, 'xərc A', 4)} and cost B {fl_(shb, 'xərc B (ms)', 2)} ms, "
     f"against {fl_(q6b, 'xərc A', 4)} and {fl_(q6b, 'xərc B (ms)', 2)} ms", "md")
shc, shw = LB[("şərh", "acgöz, eyni əl", "6")], LB[("vikipediya", "acgöz, eyni əl", "6")]
need("Eyni əl, test korpusları", f"cost A {fl_(shc, 'xərc A', 4)} (comments) and {fl_(shw, 'xərc A', 4)} (Wikipedia), and cost B "
     f"{fl_(shc, 'xərc B (ms)', 2)} and {fl_(shw, 'xərc B (ms)', 2)} ms", "md")
fact("Eyni əl +6 hər korpusda A və B üzrə PÜŞUD-dan yaxşıdır, QÜERTY+6-dan pisdir", all(
    float(LB[(c, "acgöz, eyni əl", "6")][m]) < float(LB[(c, "PÜŞUD", "")][m])
    and float(LB[(c, "acgöz, eyni əl", "6")][m]) > float(LB[(c, "acgöz", "6")][m]) for c in CORP for m in ("xərc A", "xərc B (ms)")))
SHR = {r["korpus"]: r for r in rows("samehand_robustness.csv")}
gapb = [float(SHR[c]["B (ms) PÜŞUD"]) - float(SHR[c]["B (ms) eyni əl"]) for c in CORP]
need("Eyni əl: B fərqi", f"margin is small, however ({f(min(gapb), 1)}–{f(max(gapb), 1)} ms)", "md")
w1 = [float(SHR[c]["B σ=0.1: eyni əl < PÜŞUD %"]) for c in CORP]
w2 = [float(SHR[c]["B σ=0.2: eyni əl < PÜŞUD %"]) for c in CORP]
wa = [float(SHR[c]["A σ=1.0: eyni əl < PÜŞUD %"]) for c in CORP]
need("Eyni əl: B səs-küyü", f"{f(min(w1), 1)}–{f(max(w1), 1)}% of draws at σ = 0.10 and {f(min(w2), 1)}–{f(max(w2), 1)}% at σ = 0.20", "md")
need("Eyni əl: A səs-küyü", f"it wins in {f(min(wa), 1)}–{f(max(wa), 1)}% of draws", "md")
fact("Eyni əl: 27/27 çəki və B′", all(SHR[c]["A çəki kombinasiyası: eyni əl < PÜŞUD"] == "27/27"
     and float(SHR[c]["B′ (ms) eyni əl"]) < float(SHR[c]["B′ (ms) PÜŞUD"]) for c in CORP))
need("Eyni əl (tex): o biri əl", f"so {fl_(q6b, 'o biri əl %', 2)}% of keystrokes move to the other hand, with a mean displacement of "
     f"{fl_(q6b, 'orta yerdəyişmə (düymə)', 2)} keys", "tex")
need("Eyni əl (tex): dəyişmələr", "gives " + ", ".join(x.replace("↔", r"$\leftrightarrow$") for x in shb["dəyişmələr"].split("+")), "tex")
need("Eyni əl (tex): məsafə", f"the mean displacement is {fl_(shb, 'orta yerdəyişmə (düymə)', 2)} keys", "tex")
need("Eyni əl (tex): B fərqi və səs-küy", f"margin is only {f(min(gapb), 1)}–{f(max(gapb), 1)} ms, and under noise on T it wins in "
     f"{f(min(w1), 1)}–{f(max(w1), 1)}% of draws at σ=0.10 and {f(min(w2), 1)}–{f(max(w2), 1)}% at σ=0.20", "tex")
fact("Annotasiya: 'yarıdan az' yerdəyişmə", float(shb["orta yerdəyişmə (düymə)"]) < 0.5 * float(q6b["orta yerdəyişmə (düymə)"]))
fact("A σ=0,5: eyni əl hər təkrarda qalib", all(float(SHR[c]["A σ=0.5: eyni əl < PÜŞUD %"]) == 100 for c in CORP))

# ---------------------------------------------------------------- 10. Model qeyri-müəyyənliyi (robustness.py)
RB = {(r["korpus"], r["model"][0], r["σ"]): r for r in rows("robustness.csv")}
q6 = lambda m, s: [float(RB[(c, m, s)]["QÜERTY+6 < PÜŞUD %"]) for c in CORP]  # noqa: E731
full = lambda m, s: [float(RB[(c, m, s)]["tam sıralama %"]) for c in CORP]  # noqa: E731
fact("B, σ=0,1: tam sıralama hər təkrarda", all(v == 100 for v in full("B", "0.1")))
fact("A, σ=0,5: tam sıralama hər təkrarda", all(v == 100 for v in full("A", "0.5")))
need("B, σ=0,2", f"{f(min(q6('B', '0.2')), 1)}–{f(max(q6('B', '0.2')), 1)}% of draws", "md", "tex")
need("A, σ=1,0", f"{f(min(q6('A', '1.0')), 1)}–{f(max(q6('A', '1.0')), 0)}%", "md", "tex")
rho = [float(r["Spearman ρ (C_A, C_B)"]) for r in rows("cost_agreement.csv")]
need("Model uyğunluğu", f"ρ = {f(min(rho), 2)}–{f(max(rho), 2)}", "md", "tex")
MV = {(r["korpus"], r["düzülüş"]): float(r["basmaların %-i"]) for r in rows("moved_letters.csv")}
need("Yerini dəyişən hərflərin payı (kitab)", f"{f(MV[('kitab', 'QÜERTY+6')], 2)}% of keystrokes", "md", "tex")
need("Yerini dəyişən hərflərin payı (şərh, viki)",
     f"{f(MV[('şərh', 'QÜERTY+6')], 2)}% on comments, {f(MV[('vikipediya', 'QÜERTY+6')], 2)}% on Wikipedia", "md")
need("PÜŞUD-un yerini dəyişən hərfləri", f"{f(MV[('kitab', 'PÜŞUD')], 2)}%", "md", "tex")
need("Annotasiya: 52% / 96%", f"account for {f(MV[('kitab', 'QÜERTY+6')], 0)}% of keystrokes (PÜŞUD", "tex")
need("Annotasiya: 52% / 96% (md)", f"carrying {f(MV[('kitab', 'QÜERTY+6')], 0)}% of keystrokes (PÜŞUD", "md")
need("Annotasiya: 96%", f"{f(MV[('kitab', 'PÜŞUD')], 0)}%)", "md", "tex")
rel = [-100 * float(MC[(c, VA, "QÜERTY+6 − PÜŞUD")]["ms"]) / ms(c, "PÜŞUD") for c in CORP]
need("Nisbi fərq (B)", f"{f(min(rel), 1)}–{f(max(rel), 1)}%", "md", "tex")
need("Çeçələ yükü (müzakirə)", f"{WIDE['Çeçələ barmaqlar %']['PÜŞUD (kitab)']}% against {WIDE['Çeçələ barmaqlar %']['QÜERTY+6 (kitab)']}%", "md")
need("Çeçələ yükü (müzakirə)", f"{WIDE['Çeçələ barmaqlar %']['PÜŞUD (kitab)']}% vs {WIDE['Çeçələ barmaqlar %']['QÜERTY+6 (kitab)']}%", "tex")

# ---------------------------------------------------------------- 11. İstifadəçi testi
pw = next(float(x["güc hədəfi"]) for x in POW if x["dizayn"] == "cütləşmiş (güc)" and x["effekt"] == "0.6" and x["n"] == "25")
js = [float(x["JS (bigram, bit)"]) for x in STIM]
sa_ = [float(x["SFB % QÜERTY-Az"]) for x in STIM]
s6_ = [float(x["SFB % QÜERTY+6"]) for x in STIM]
na = [int(x["A bigram sayı"]) for x in STIM]
nb = [int(x["B bigram sayı"]) for x in STIM]
for d in ("plan", "prereg"):
    need("Stimul JS", f"{f(min(js), 3, d)}–{f(max(js), 3, d)} bit", d)
    need("Stimul SFB QÜERTY-Az", f"{f(min(sa_), 2, d)}–{f(max(sa_), 2, d)}%", d)
    need("Stimul SFB QÜERTY+6", f"{f(min(s6_), 2, d)}–{f(max(s6_), 2, d)}%", d)
    need("Stimul A/B sayları", f"{min(na)}–{max(na)}", d)
    need("Stimul A/B sayları", f"{min(nb)}–{max(nb)}", d)
st = log("make_stimuli_log.txt")
n_form, n_pool = (int(v.replace(",", "")) for v in re.search(r"Forma süzgəcindən keçən: ([\d,]+); .*?: ([\d,]+)", st).groups())
need("Süzgəc sayları", f"{n_pool:,} of {n_form:,} sentences", "prereg")
need("Süzgəc sayları", f"{n_form:,}".replace(",", " ") + " cümlədən", "plan")
need("Süzgəc sayları", f"{n_pool:,}".replace(",", " ") + "-dür", "plan")
for lab, pat in [("xüsusi ad", r"xüsusi ad.*?: ([\d,]+)"), ("lüğət", r"lüğətdə yoxdur.*?: ([\d,]+)"),
                 ("həssas", r"həssas mövzu: ([\d,]+)"), ("türkcə", r"türkcə söz: ([\d,]+)")]:
    v = int(re.search(pat, st).group(1).replace(",", ""))
    need(f"Süzgəc: {lab}", "— " + f"{v:,}".replace(",", " ") + (";" if lab != "türkcə" else "."), "plan")

# ---------------------------------------------------------------- 12. Trigramlar (trigram_metrics.py)
TG = {(r["korpus"], r["düzülüş"]): r for r in rows("trigram_metrics.csv")}
TGLAB = {"QWERTY-Az": "QÜERTY-Az", "PÜŞUD": "PÜŞUD", "QWERTY+6": "QÜERTY+6", "Same-hand +6": "Eyni əl +6", "Best found": "Optimal"}
for lab, nm in TGLAB.items():
    r = TG[("kitab", nm)]
    table("Cədvəl 3 (trigram)", "md", "**Table 4.**", lab, [f(float(r[k]), 2) for k in
          ("SFS", "SFS, SFB-siz", "2-roll", "alternasiya", "bir əl rollu", "redirect")])
tq, ta, tp = TG[("kitab", "QÜERTY+6")], TG[("kitab", "QÜERTY-Az")], TG[("kitab", "PÜŞUD")]
fact("QÜERTY+6-nın SFS-i Cədvəl 4-dəki düzülüşlərin ən yükseyidir (kitab)",
     float(tq["SFS"]) == max(float(TG[("kitab", nm)]["SFS"]) for nm in TGLAB.values()))
fact("QÜERTY+6 SFS > QÜERTY-Az və PÜŞUD hər korpusda",
     all(float(TG[(c, "QÜERTY+6")]["SFS"]) > max(float(TG[(c, x)]["SFS"]) for x in ("QÜERTY-Az", "PÜŞUD")) for c in CORP))
need("SFS (md)", f"Its SFS rate ({f(float(tq['SFS']), 2)}%) is the highest of all layouts, against {f(float(ta['SFS']), 2)}% for "
     f"QWERTY-Az and {f(float(tp['SFS']), 2)}% for PÜŞUD", "md")
need("Redirect (md)", f"cuts redirects from {f(float(ta['redirect']), 2)}% to {f(float(tq['redirect']), 2)}%, because more trigrams "
     f"alternate hands ({f(float(tq['alternasiya']), 2)}% against {f(float(ta['alternasiya']), 2)}%)", "md")
need("SFS (tex)", f"SFS rate on books is {f(float(tq['SFS']), 2)}%, against {f(float(ta['SFS']), 2)}% for QWERTY-Az and "
     f"{f(float(tp['SFS']), 2)}% for PÜŞUD, while redirects fall from {f(float(ta['redirect']), 2)}% to {f(float(tq['redirect']), 2)}%", "tex")
fact("SFS cəzası (w = 0,25/0,5/1): QÜERTY+6 < PÜŞUD hər korpusda", all(
    float(TG[(c, "QÜERTY+6")][f"xərc A + SFS, w={w}"]) < float(TG[(c, "PÜŞUD")][f"xərc A + SFS, w={w}"])
    for c in CORP for w in ("0.25", "0.5", "1.0")))

# ---------------------------------------------------------------- 13. Xərc C (dhakal_cost.py)
CC = {(r["korpus"], r["düzülüş"]): r for r in rows("cost_c.csv")}
CLAB = {"QWERTY-Az": "QÜERTY-Az", "PÜŞUD": "PÜŞUD", "QWERTY+6": "QÜERTY+6", "Same-hand +6": "Eyni əl +6",
        "Optimal (cost A)": "Optimal", "Optimal (cost B)": "Optimal (B)"}
CRAW, ADJ = "C (ms)", "C məşqsiz, n_min=100 (ms)"
for lab, nm in CLAB.items():
    table("Cədvəl 6 (C)", "md", "**Table 9.**", lab.replace("Optimal", "Best found"), [f(float(CC[(c, nm)][k]), 2) for k in (CRAW, ADJ) for c in CORP])
    table("Cədvəl C (tex)", "tex", r"\label{tab:costC}", lab, [f(float(CC[("kitab", nm)][k]), 2) for k in (CRAW, ADJ)])
dl = log("dhakal_cost_log.txt")
pid, npair = re.search(r"seçilmiş ([\d,]+), məlumat verən [\d,]+; düymə cütü \(IKI\) sayı ([\d,]+)", dl).groups()
need("C: iştirakçılar", f"{pid} participants", "md")
need("C: iştirakçılar (annotasiya)", f"inter-key times of {pid} English typists", "md", "tex")
need("C: cüt sayı", f"This gives {npair} key pairs", "md")
need("C: cüt sayı", f"{npair} consecutive key pairs", "tex")
sparse = re.search(r"n < 100: (\d+) xana", dl).group(1)
need("C: seyrək xanalar", f"{sparse} of the 1,024 cells have fewer than 100 observations", "md", "tex")
mae, rho_c = re.search(r"median \|model − müşahidə\| = ([\d.]+) ms.*Spearman ρ = ([\d.]+)", dl).groups()
need("C: model uyğunluğu", f"median absolute error on the observed cells is {mae} ms (Spearman ρ = {rho_c})", "md")
PR = {r["n_min"]: r for r in rows("cost_c_practice.csv")}
pr = PR["100"]
need("C: məşq effekti", f"multiplies the inter-key time by {f(float(pr['IKI nisbəti, n × 10']), 3)} (95% CI "
     f"[{f(float(pr['95% CI aşağı']), 3)}, {f(float(pr['95% CI yuxarı']), 3)}])", "md")
need("C: məşq effekti", f"multiplies the time by {f(float(pr['IKI nisbəti, n × 10']), 3)} (95% CI "
     f"[{f(float(pr['95% CI aşağı']), 3)},{f(float(pr['95% CI yuxarı']), 3)}])", "tex")
dr = [float(CC[(c, "PÜŞUD")][CRAW]) - float(CC[(c, "QÜERTY+6")][CRAW]) for c in CORP]
fact("Xam C: PÜŞUD kitab və vikidə, QÜERTY+6 şərhdə qabaqdadır", dr[0] < 0 and dr[1] > 0 and dr[2] < 0)
need("Xam C: fərq", f"the differences are within {f(max(abs(x) for x in dr), 2)} ms", "md")
fact("Xam C: QÜERTY+6 hər korpusda QÜERTY-Az-dan yaxşıdır",
     all(float(CC[(c, "QÜERTY+6")][CRAW]) < float(CC[(c, "QÜERTY-Az")][CRAW]) for c in CORP))
fact("Xam C: optimumlar ən yaxşıdır", all(max(float(CC[(c, o)][CRAW]) for o in ("Optimal", "Optimal (B)")) <
     min(float(CC[(c, x)][CRAW]) for x in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+6", "Eyni əl +6")) for c in CORP))
imp = {nm: f(float(CC[("kitab", nm)]["model xanalarına düşən bigram %"]), 2) for nm in ("QÜERTY+6", "PÜŞUD", "QÜERTY-Az")}
need("C: doldurulmuş pay", f"Filled cells carry {imp['QÜERTY+6']}% of QWERTY+6's bigram mass on books, against {imp['PÜŞUD']}% "
     f"for PÜŞUD and {imp['QÜERTY-Az']}% for QWERTY-Az", "md")
need("C: doldurulmuş pay", f"filled cells carry {imp['QÜERTY+6']}% of \\qsix{{}}'s bigram mass on books", "tex")
IMPK = [k for k in rows("cost_c.csv")[0] if k.startswith("C, doldurma")]
dif = [float(CC[(c, "PÜŞUD")][k]) - float(CC[(c, "QÜERTY+6")][k]) for c in CORP for k in IMPK]
fact("C: dörd başqa doldurma qaydasında QÜERTY+6 hər korpusda qabaqdadır",
     all(float(CC[(c, "PÜŞUD")][k]) > float(CC[(c, "QÜERTY+6")][k]) for c in CORP for k in IMPK if "reqressiya" not in k))
need("C: doldurma xülasəsi", f"it is ahead in {sum(d > 0 for d in dif)} of {len(dif)} cases, with differences between "
     f"{f(min(dif), 2)} and {f(max(dif), 2)} ms", "md")
st = "strata yoxlaması: nisbi IKI"
fact("Strata: PÜŞUD kitab və vikidə, QÜERTY+6 şərhdə qabaqdadır",
     float(CC[("kitab", "PÜŞUD")][st]) < float(CC[("kitab", "QÜERTY+6")][st]) and
     float(CC[("vikipediya", "PÜŞUD")][st]) < float(CC[("vikipediya", "QÜERTY+6")][st]) and
     float(CC[("şərh", "QÜERTY+6")][st]) < float(CC[("şərh", "PÜŞUD")][st]))
cov = lambda nm: [float(CC[(c, nm)]["strata yoxlaması: əhatə %"]) for c in CORP]  # noqa: E731
need("Strata: əhatə", f"{f(min(cov('QÜERTY+6')), 2)}–{f(max(cov('QÜERTY+6')), 2)}% of QWERTY+6's mass and "
     f"{f(min(cov('PÜŞUD')), 2)}–{f(max(cov('PÜŞUD')), 2)}% of PÜŞUD's", "md")
fact("Təmizlənmiş C: Optimal < QÜERTY+6 < PÜŞUD < QÜERTY-Az hər korpusda", all(
    max(float(CC[(c, o)][ADJ]) for o in ("Optimal", "Optimal (B)")) < float(CC[(c, "QÜERTY+6")][ADJ])
    < float(CC[(c, "PÜŞUD")][ADJ]) < float(CC[(c, "QÜERTY-Az")][ADJ]) for c in CORP))
da = [float(CC[(c, "PÜŞUD")][ADJ]) - float(CC[(c, "QÜERTY+6")][ADJ]) for c in CORP]
need("Təmizlənmiş C: fərq", f"QWERTY+6 is {f(min(da), 1)}–{f(max(da), 1)} ms faster than PÜŞUD", "md")
need("Təmizlənmiş C: fərq", f"with \\qsix{{}} {f(min(da), 1)}–{f(max(da), 1)} ms faster than PÜŞUD", "tex")
fact("Eyni əl +6 xam C-də və əsas təmizlənmiş C-də PÜŞUD-dan pisdir hər korpusda", all(
    float(CC[(c, "Eyni əl +6")][k]) > float(CC[(c, "PÜŞUD")][k]) for c in CORP for k in (CRAW, ADJ)))
CA = rows("cost_c_agreement.csv")
rca, rcb = [float(r["ρ (C, A)"]) for r in CA], [float(r["ρ (C, B)"]) for r in CA]
need("C uyğunluğu", f"raw C correlates with cost A at ρ = {f(min(rca), 2)}–{f(max(rca), 2)} and with cost B at "
     f"ρ = {f(min(rcb), 2)}–{f(max(rcb), 2)}", "md")
need("C uyğunluğu", f"(ρ={f(min(rca + rcb), 2)}–{f(max(rca + rcb), 2)})", "tex")
need("C uyğunluğu (məhdudiyyət)", f"(C: ρ = {f(min(rca + rcb), 2)}–{f(max(rca + rcb), 2)})", "md")

# ---------------------------------------------------------------- 14. Pareto (pareto.py)
PA = rows("pareto.csv")
q6r = float(LB[("kitab", "acgöz", "6")]["basma payı %"])
for model, label in (("A", "A"), ("B", "B")):
    fr = [r for r in PA if r["model"] == model and r["cəbhədə"] == "True" and float(r["R (yerini dəyişən basma %)"]) <= q6r]
    best = min(fr, key=lambda r: float(r["xərc"]))
    globals()[f"PB_{label}"] = best
need("Pareto (md)", f"reaches cost A {f(float(PB_A['xərc']), 4)} with {f(float(PB_A['R (yerini dəyişən basma %)']), 2)}% of keystrokes "
     f"relocated, against {f(SAMOD[('kitab', 'QÜERTY+6')], 4)} for QWERTY+6, and cost B {f(float(PB_B['xərc']), 2)} ms with "
     f"{f(float(PB_B['R (yerini dəyişən basma %)']), 2)}% relocated, against 153.82 ms", "md")
need("Pareto (md): hərf sayı", f"moving more letters ({PB_A['yerini dəyişən hərf sayı']} and {PB_B['yerini dəyişən hərf sayı']})", "md")
need("Pareto (tex)", f"reaches cost~A {f(float(PB_A['xərc']), 4)} with {f(float(PB_A['R (yerini dəyişən basma %)']), 2)}% of "
     f"keystrokes relocated, by moving {PB_A['yerini dəyişən hərf sayı']} rarer letters", "tex")
PS = {(r["model"], r["düzülüş"]): r for r in rows("pareto_summary.csv")}
fact("QÜERTY+6, eyni əl +6 və PÜŞUD cəbhədə deyil (A və B)", all(PS[(m, n)]["cəbhədədir"] == "False"
     for m in "AB" for n in ("QÜERTY+6", "Eyni əl +6", "PÜŞUD")))
fact("PÜŞUD cəbhədən ən uzaqdır (A və B)", all(float(PS[(m, "PÜŞUD")]["cəbhəyə qədər fərq"]) >
     max(float(PS[(m, n)]["cəbhəyə qədər fərq"]) for n in ("QÜERTY+6", "Eyni əl +6")) for m in "AB"))

# ---------------------------------------------------------------- 15. Güc simulyasiyası (power_sim.py)
PSIM = {(r["β (SFB yavaşlaması)"], r["τ (fərdi fərq SD)"], r["log-IKI küyü"], r["n"]): r for r in rows("power_sim.csv")}
g15, g08, p6 = PSIM[("0.15", "0.1", "0.55", "25")], PSIM[("0.08", "0.1", "0.55", "25")], PSIM[("0.15", "0.1", "0.55", "6")]
AN = {r["istinad"]: float(r["nisbət"]) for r in rows("power_sim_anchor.csv")}
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): β istinadı
CS = {r["korpus"]: r for r in rows("corpus_stats.csv")}
fact("Böyük I: alternativ qayda ilə fərq ≤ 0,09", max(float(r["I → i qaydası ilə maks. fərq (faiz bəndi)"]) for r in CS.values()) <= 0.09)

# ---------------------------------------------------------------- 16. Üçüncü rəy: skipgram, Pareto ədaləti, model əsaslı güc
SKC = rows("skipgram_c.csv")[0]
fact("Ölçülmüş skipgram: eyni barmaq yavaş deyil (median və hər iki əmsal ≤ 1)",
     float(SKC["median SFS (ms)"]) < float(SKC["median qeyri-SFS (ms)"]) and float(SKC["eyni barmaq əmsalı exp(γ)"]) < 1
     and float(SKC["eyni barmaq əmsalı, log n ilə"]) < 1)
need("Skipgram (md)", f"{int(SKC['skipgram sayı']):,} key triples", "md")
need("Skipgram (md)", f"their median is {SKC['median SFS (ms)']} ms, against {SKC['median qeyri-SFS (ms)']} ms for other skipgrams", "md")
need("Skipgram (md)", f"the same-finger factor is {f(float(SKC['eyni barmaq əmsalı exp(γ)']), 3)} "
     f"({f(float(SKC['eyni barmaq əmsalı, log n ilə']), 3)} with the frequency term)", "md")
need("Skipgram (tex)", f"(median {SKC['median SFS (ms)']} vs {SKC['median qeyri-SFS (ms)']} ms; adjusted factor "
     f"{f(float(SKC['eyni barmaq əmsalı exp(γ)']), 3)})", "tex")
tqs, tas = TG[("kitab", "QÜERTY+6")]["SFS"], TG[("kitab", "QÜERTY-Az")]["SFS"]
need("Annotasiya: SFS", f"raises same-finger skipgrams from {f(float(tas), 1)}% to {f(float(tqs), 1)}%", "tex")
need("Annotasiya: SFS (md)", f"raise same-finger skipgrams from {f(float(tas), 1)}% to {f(float(tqs), 1)}%", "md")

PEV = {(r["korpus"], r["düzülüş"]): r for r in rows("pareto_eval.csv")}
FA = next(k for c, k in PEV if c == "kitab" and k.startswith("cəbhə A"))
FB = next(k for c, k in PEV if c == "kitab" and k.startswith("cəbhə B"))
dif = lambda a, b, k: [float(PEV[(c, a)][k]) - float(PEV[(c, b)][k]) for c in CORP]  # noqa: E731
dB_, dCr_, dCa_ = dif("QÜERTY+6", FA, "xərc B (ms)"), dif("QÜERTY+6", FA, "C xam (ms)"), dif(FA, "QÜERTY+6", "C məşqsiz (ms)")
fact("Cəbhə A: A, B və xam C-də QÜERTY+6-dan yaxşı, təmizlənmiş C-də pis (hər korpus)",
     all(x > 0 for x in dB_ + dCr_ + dCa_) and all(x < 0 for x in dif(FA, "QÜERTY+6", "xərc A")))
need("Pareto ədaləti", f"with {PEV[('kitab', FA)]['dəyişmə sayı (Cayley)']} swaps rather than six", "md")
need("Pareto ədaləti", f"under cost B ({f(min(dB_), 1)}–{f(max(dB_), 1)} ms) and raw cost C ({f(min(dCr_), 1)}–{f(max(dCr_), 1)} ms)", "md")
need("Pareto ədaləti", f"slightly worse under frequency-standardised C ({f(min(dCa_), 1)}–{f(max(dCa_), 1)} ms)", "md")
need("Pareto ədaləti", f"The cost-B front point ({PEV[('kitab', FB)]['yerini dəyişən hərf']} letters, "
     f"{PEV[('kitab', FB)]['dəyişmə sayı (Cayley)']} swaps)", "md")
need("Pareto ədaləti (tex)", f"which takes {PEV[('kitab', FA)]['dəyişmə sayı (Cayley)']} swaps", "tex")
fact("Cəbhə B və acgöz B +6: A-da QÜERTY+6-dan pis; cəbhə B təmizlənmiş C-də də pis (hər korpus)",
     all(x > 0 for x in dif(FB, "QÜERTY+6", "xərc A") + dif("acgöz B +6", "QÜERTY+6", "xərc A")
         + dif(FB, "QÜERTY+6", "C məşqsiz (ms)")))
fact("QÜERTY+6 dəyişmə sayı 6", PEV[("kitab", "QÜERTY+6")]["dəyişmə sayı (Cayley)"] == "6")

PMP = {r["matris"]: r for r in rows("power_model_pred.csv")}
PMS = {(r["τ_γ"], r["n"]): r for r in rows("power_model_sim.csv")}
dpred = lambda m: f(float(PMP[m]["Δ proqnozu (set 0 → set 5)"]), 3)  # noqa: E731
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Model proqnozu
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Model proqnozu
need("Model proqnozu (tex)", f"predicts a change of {dpred('C məşqsiz')} in the median class-A/class-M log-ratio", "tex")
m25 = [PMS[("0.5", "25")], PMS[("0.0", "25")]]
m6 = [PMS[("0.5", "6")], PMS[("0.0", "6")]]
absent("Köhnə ifadə: təsdiqlənmiş sərhədlər", "verified optimisation bounds", "md", "tex")

# ---------------------------------------------------------------- 17. Dördüncü rəy: ən kiçik effekt, SFS izahı
MEF = rows("power_min_effect.csv")
pwr = lambda nn, d: f"{f(min(float(r['güc']) for r in MEF if r['n'] == nn), 2, d)}–{f(max(float(r['güc']) for r in MEF if r['n'] == nn), 2, d)}"  # noqa: E731
N80, MDE = MEF[0]["0,80 güc üçün n (Δ = hədəf)"], float(MEF[0]["n = 25 ilə MDE |Δ| (güc 0,80)"])
fact("Ən kiçik effekt: müşahidə olunan orta Δ hədəfə yaxındır (±0,005)",
     all(abs(float(r["orta Δ"]) - float(r["hədəf orta Δ"])) <= 0.005 for r in MEF if r["τ_γ"] == "0.0"))
fact("Ən kiçik effekt üçün n = 25 gücü < 0,80 (mətn: yetərli deyil)", all(float(r["güc"]) < 0.8 for r in MEF if r["n"] == "25"))
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Ən kiçik effekt (md, köhnə test)
need("Ən kiçik effekt (tex, köhnə test)", f"had power of only {pwr('25', 'md')} at n=25 for a median change of -0.05 (test sentences only)", "tex")
need("Ən kiçik effekt (plan, köhnə test)", f"n = 25 ilə güc {pwr('25', 'plan')}, n = 40 ilə {pwr('40', 'plan')}; 0,80 güc üçün təxminən {N80} iştirakçı lazım idi", "plan")
need("Ən kiçik effekt (CLAUDE)", f"0,80 güc üçün n ≈ {N80}. n = 25 ilə MDE |Δ| ≈ {f(MDE, 3, 'claude')}", "claude")
mq = f(float(TG[("kitab", "QÜERTY+6")]["SFS-lərin orta hərfi o biri əldə (SFS-in %-i)"]), 2)
ma = f(float(TG[("kitab", "QÜERTY-Az")]["SFS-lərin orta hərfi o biri əldə (SFS-in %-i)"]), 2)
mp = f(float(TG[("kitab", "PÜŞUD")]["SFS-lərin orta hərfi o biri əldə (SFS-in %-i)"]), 2)
need("SFS orta hərf (md)", f"In QWERTY+6, {mq}% of same-finger skipgrams have their middle letter on the other hand (QWERTY-Az {ma}%, PÜŞUD {mp}%)", "md")
need("SFS orta hərf (tex)", f"In \\qsix{{}}, {mq}% of them have the middle letter on the other hand", "tex")
for key, txt in (("orta düymə o biri əldə əmsalı", "its factor is"), ("eyni barmaq əmsalı, orta düymənin əli nəzarətdə", ""),
                 ("eyni barmaq əmsalı, yalnız orta o biri əldə", ""), ("eyni barmaq əmsalı, yalnız orta eyni əldə", "")):
    need(f"SFS nəzarət ({key})", f"{txt} {f(float(SKC[key]), 3)}".strip(), "md")
need("SFS nəzarət (tex)", f"(factor {f(float(SKC['orta düymə o biri əldə əmsalı']), 3)}), while the same-finger factor stays near 1 when the "
     f"middle hand is controlled ({f(float(SKC['eyni barmaq əmsalı, orta düymənin əli nəzarətdə']), 3)})", "tex")
fact("Orta düymənin əli nəzarətdə: eyni barmaq əmsalları 0,9–1,05 aralığında (≈ 1)", all(0.9 <= float(SKC[k]) <= 1.05 for k in (
    "eyni barmaq əmsalı, orta düymənin əli nəzarətdə", "eyni barmaq əmsalı, yalnız orta o biri əldə", "eyni barmaq əmsalı, yalnız orta eyni əldə")))
fact("Orta düymə o biri əldə skipgramı sürətləndirir", float(SKC["orta düymə o biri əldə əmsalı"]) < 1)
fact("O biri əllə körpülənən SFS ən sürətli növdür", int(SKC["median SFS, orta düymə o biri əldə (ms)"]) < min(
    int(SKC["median SFS, orta düymə eyni əldə (ms)"]), int(SKC["median qeyri-SFS, orta düymə o biri əldə (ms)"]),
    int(SKC["median qeyri-SFS, orta düymə eyni əldə (ms)"])))
need("SFS izahı (CLAUDE)", f"{f(float(mq), 2, 'claude')}%-ində orta hərf o biri əldədir (QÜERTY-Az {f(float(ma), 2, 'claude')}%)", "claude")

# ---------------------------------------------------------------- 18. Beşinci rəy: zənginləşdirilmiş setlər
ENR = rows("power_enriched.csv")


def enr(names, key, nn=None, d=2, doc="md", absval=False):
    v = [abs(float(r[key])) if absval else float(r[key]) for r in ENR if r["dizayn"] in names and (nn is None or r["n"] == nn)]
    a, b = f(min(v), d, doc), f(max(v), d, doc)
    return a if a == b else f"{a}–{b}"


E15 = {"15 cümlə, cümlədə A ≥ 3", "15 cümlə, cümlədə A ≥ 4"}
E30 = {"30 cümlə, cümlədə A ≥ 2", "30 cümlə, cümlədə A ≥ 3", "30 cümlə, cümlədə A ≥ 4"}
R15, R30 = {"15 cümlə, cümlədə A ≥ 0"}, {"30 cümlə, cümlədə A ≥ 0"}
fact("Zənginləşdirmə: cari setlər power_min_effect ilə eyni gücü verir",
     sorted(r["güc"] for r in ENR if r["dizayn"].startswith("cari") and r["n"] == "25") == sorted(r["güc"] for r in MEF if r["n"] == "25"))
fact("Zənginləşdirmə: n = 25 ilə |Δ| ≈ 0,05 olan heç bir dizayn 0,80-ə çatmır",
     all(float(r["güc"]) < 0.8 for r in ENR if r["n"] == "25" and abs(abs(float(r["orta Δ"])) - 0.05) <= 0.01))
fact("Zənginləşdirmə: 30 cümlə + n = 40 ilə güc ≥ 0,80", all(float(r["güc"]) >= 0.8 for r in ENR if r["dizayn"] in E30 and r["n"] == "40"))
need("Zənginləşdirmə (plan)", lambda d: f"(|Δ| = {enr(E15, 'orta Δ', d=3, doc=d, absval=True)}) güc n = 25 ilə {enr(E15, 'güc', '25', doc=d)}, n = 40 ilə {enr(E15, 'güc', '40', doc=d)} olur", "plan")
need("Zənginləşdirmə (plan)", lambda d: f"(|Δ| = {enr(E30, 'orta Δ', d=3, doc=d, absval=True)}) güc n = 25 ilə {enr(E30, 'güc', '25', doc=d)}, n = 40 ilə {enr(E30, 'güc', '40', doc=d)} olur", "plan")
need("Zənginləşdirmə (plan)", lambda d: f"({enr(R15, 'orta Δ', d=3, doc=d, absval=True)} 15 cümlə ilə, {enr(R30, 'orta Δ', d=3, doc=d, absval=True)} 30 cümlə ilə)", "plan")
need("Zənginləşdirmə (CLAUDE)", lambda d: f"n = 25 güc {enr(E15, 'güc', '25', doc=d)}, n = 40 {enr(E15, 'güc', '40', doc=d)}; "
     f"30 cümlə, A ≥ 2–4 → {enr(E30, 'güc', '25', doc=d)} və {enr(E30, 'güc', '40', doc=d)}", "claude")

# ---------------------------------------------------------------- 19. Altıncı rəy: qarışıq model, məşq cümlələri, baza bloku, −0,05-in əsası
H1M, SSM, H1P = rows("power_h1_models.csv"), rows("stimulus_sampling.csv"), rows("power_h1_predicted.csv")
MEB = rows("min_effect_basis.csv")[0]
BB = rows("baseline_block_summary.csv")[0]
TP, TR, ZR, MR = "LMM t(n−1): güc", "LMM t(n−1): rədd (iki tərəfli)", "LMM z: rədd (iki tərəfli)", "median: rədd (iki tərəfli)"
ALLD = "test + məşq S5 + blok S0"


def rng(vals, d, doc="md", dash="–"):
    a, b = f(min(vals), d, doc), f(max(vals), d, doc)
    return a if a == b else f"{a}{dash}{b}"


def h1p(sub, col, nn, doc="md", dash="–"):
    return rng([float(r[col]) for r in H1M if r["dizayn"] == "cari setlər" and r["məlumat"] == sub and r["n"] == nn], 2, doc, dash)


def h0(sub, col, doc="md"):
    return f(next(float(r[col]) for r in H1M if r["dizayn"] == "H0 (Δ = 0): cari setlər" and r["məlumat"] == sub), 3, doc)


def ssv(size, lay, col):
    return float(next(r for r in SSM if r["cümlə/set"] == size and r["sessiya 5 düzülüşü"] == lay and r["statistika"] == "median nisbəti")[col])


def predp(sub, doc="md"):
    return rng([float(r[TP]) for r in H1P if r["məlumat"] == sub], 2, doc)


NULLS = [r for r in H1M if r["dizayn"].startswith("H0")]
nmed, nt, nz = ([float(r[c]) for r in NULLS] for c in (MR, TR, ZR))
fact("Qarışıq model t(n−1): H0-da rədd ≤ 0,055 (bütün dizaynlar; 400 təkrarda SE ≈ 0,011)", max(nt) <= 0.055, str(nt))
fact("Qarışıq model z: ən azı bir dizaynda H0 rəddi > 0,055 (t seçiminin səbəbi)", max(nz) > 0.055, str(nz))
fact("Median testi: ən azı bir təsadüfi set cütündə H0 rəddi > 0,2", max(nmed) > 0.2, str(nmed))
fact("Küysüz orta Δ 15 və 30 cümlə ilə ±0,002 daxilində (ölçü sürüşməsi yoxdur)",
     abs(ssv("15", "QÜERTY+6", "orta Δ") - ssv("30", "QÜERTY+6", "orta Δ")) <= 0.002)
for a_, b_ in (("test + məşq S5", "test"), (ALLD, "test + məşq S5")):
    fact(f"Güc artır: {a_} > {b_} (hər τ_γ, n; t(n−1))",
         all(float(x[TP]) > float(y[TP]) for x in H1M for y in H1M if x["dizayn"] == y["dizayn"] == "cari setlər"
             and x["məlumat"] == a_ and y["məlumat"] == b_ and x["τ_γ"] == y["τ_γ"] and x["n"] == y["n"]))
fact("n = 25 ilə heç bir variant |Δ| = 0,05-də 0,80-ə çatmır; tam məlumatla n = 40 ≥ 0,80",
     all(float(r[TP]) < 0.8 for r in H1M if r["dizayn"] == "cari setlər" and r["n"] == "25")
     and all(float(r[TP]) >= 0.8 for r in H1M if r["dizayn"] == "cari setlər" and r["n"] == "40" and r["məlumat"] == ALLD))
fact("−0,05 proqnozun yarısıdır (0,45–0,55)", 0.45 <= float(MEB["Δ / proqnoz"]) <= 0.55)
fact("min_effect_basis: proqnoz power_model_pred ilə eyni", MEB["proqnozlaşdırılan Δ (təmizlənmiş C)"] == next(
    r for r in rows("power_model_pred.csv") if r["matris"] == "C məşqsiz")["Δ proqnozu (set 0 → set 5)"])
LAB = {"test": "yalnız test cümlələri", "test + məşq S5": "+ sessiya 5 məşqinin ilk 25 cümləsi", ALLD: "+ sessiya 0 baza bloku (25 cümlə)"}
for sub, lab in LAB.items():
    need(f"H1 cədvəli median ({sub})", lambda d, sub=sub, lab=lab: f"| {lab} | median | {h1p(sub, 'median: güc', '25', d)} | "
         f"{h1p(sub, 'median: güc', '40', d)} | {h0(sub, MR, d)} |", "plan")
    need(f"H1 cədvəli LMM ({sub})", lambda d, sub=sub: f"| | qarışıq model, t(n − 1) | {h1p(sub, TP, '25', d)} | {h1p(sub, TP, '40', d)} | {h0(sub, TR, d)} |", "plan")
need("Stimul seçimi (plan)", lambda d: f"({f(ssv('15', 'QÜERTY+6', 'orta Δ'), 4, d).replace('-', '−')} və {f(ssv('30', 'QÜERTY+6', 'orta Δ'), 4, d).replace('-', '−')})", "plan")
need("Stimul seçimi (plan)", lambda d: f"set cütləri arasında SD {rng([ssv(z, 'QÜERTY+6', 'SD') for z in ('15', '30')], 3, d)}-dir", "plan")
need("Stimul seçimi (plan)", lambda d: f"SD {rng([ssv(z, 'QÜERTY-Az', 'SD') for z in ('15', '30')], 3, d)} verir", "plan")
need("H0 rəddi (plan)", lambda d: f"median testi H0-ı {rng(nmed, 3, d)} tezliklə rədd edir (bir təsadüfi 30 cümləlik set cütündə {f(max(nmed), 3, d)}), qarışıq model isə {rng(nt, 3, d)}", "plan")
need("H0 rəddi z (plan)", lambda d: f"(z) H0-da {rng(nz, 3, d)} rədd edir, baza bloku ilə {h0(ALLD, ZR, d)}-ə qədər", "plan")
need("H0 rəddi (CLAUDE)", lambda d: f"median testi H0-ı {rng(nmed, 3, d)} rədd edir, qarışıq model (`lmm.py`, çarpaz iştirakçı + bigram effektləri) t(n − 1) ilə {rng(nt, 3, d)} (normal z ilə {rng(nz, 3, d)}", "claude")
need("H0 rəddi (prereg)", f"this test rejected at {rng(nt, 3)}; a normal reference distribution rejected at up to {f(max(nz), 3)}, and the participant-level median test at {rng(nmed, 3)}", "prereg")
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): H0 rəddi (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): H0 rəddi (md)
need("H0 rəddi (tex)", f"(false-positive rate up to {f(100 * max(nmed), 1)}\\%)", "tex")
need("LMM gücü (CLAUDE)", lambda d: f"n = 25 ilə {h1p(ALLD, TP, '25', d)}, n = 40 ilə {h1p(ALLD, TP, '40', d)} (bloksuz {h1p('test + məşq S5', TP, '25', d)} / {h1p('test + məşq S5', TP, '40', d)})", "claude")
need("LMM proqnoz gücü (plan)", lambda d: f"n = 25 ilə {predp('test', d)} (yalnız test), {predp('test + məşq S5', d)} (+ məşq) və {predp(ALLD, d)} (+ məşq + blok)", "plan")
need("LMM proqnoz gücü (CLAUDE)", lambda d: f"proqnozda {predp(ALLD, d)}", "claude")
need("−0,05 əsası (prereg)", f"becoming {MEB['Δ-ya uyğun A bigramı qazancı (ms)']} ms faster relative to class M (median class-A interval {MEB['A bigramlarının median IKI-si, set 0, QÜERTY-Az (ms)']} ms)", "prereg")
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): −0,05 əsası (md)
need("−0,05 əsası (CLAUDE)", lambda d: f"(3) −0,05: A bigramı başına {f(MEB['Δ-ya uyğun A bigramı qazancı (ms)'], 1, d)} ms, orta bigram başına "
     f"{f(MEB['Δ-ya uyğun qazanc, orta bigram başına (ms)'], 2, d)} ms", "claude")
need("Baza bloku (CLAUDE)", lambda d: f"JS(A)+JS(M) {f(BB['JS(A)+JS(M), yalnız set 0 (bit)'], 4, d)} → {f(BB['JS(A)+JS(M), set 0 + seçilmiş blok (bit)'], 4, d)} bit", "claude")

# ---------------------------------------------------------------- 20. Altıncı rəy (2): sessiya 0 baza bloku
BLK = list(csv.DictReader(open(os.path.join(ROOT, "docs", "stimuli", "baseline_block.csv"), encoding="utf-8-sig")))
fact("Baza bloku: 25 cümlə, hissələr 13 + 12", len(BLK) == 25 and sum(r["hissə"] == "1" for r in BLK) == 13)
fact("Baza bloku seçilmiş JS < təsadüfi blokların 2,5%-i", float(BB["JS(A)+JS(M), set 0 + seçilmiş blok (bit)"]) < float(BB["təsadüfi blok: 2,5%"]))
need("Baza bloku (plan)", lambda d: f"JS(A) + JS(M) yalnız set 0 ilə {f(BB['JS(A)+JS(M), yalnız set 0 (bit)'], 4, d)} bitdir, seçilmiş blokla {f(BB['JS(A)+JS(M), set 0 + seçilmiş blok (bit)'], 4, d)} bit", "plan")
need("Baza bloku (plan)", lambda d: f"median {f(BB['JS(A)+JS(M), set 0 + təsadüfi blok: median (bit)'], 4, d)} bit olardı (1000 blokun 2,5%-i: {f(BB['təsadüfi blok: 2,5%'], 4, d)})", "plan")
need("Baza bloku (plan)", f"A tokenləri: sessiya 0 {BB['A token, sessiya 0 (set 0 / + blok)'].split(' / ')[1]}, sessiya 5 {BB['A token, sessiya 5 (set 5 + məşq)']}", "plan")
need("Baza bloku (plan)", f"(A tokenləri {BB['A token, hissə 1 / hissə 2']})", "plan")
need("Baza bloku (plan)", lambda d: f"test {f(BB['yazı vaxtı 25 WPM ilə: test (dəq)'], 1, d)} dəqiqə, blok {f(BB['yazı vaxtı 25 WPM ilə: blok (dəq)'], 1, d)} dəqiqə", "plan")
need("Baza bloku (plan)", f"({BB['hovuz (sessiya 5 ilə ≥4 hərfli ortaq sözsüz)']} namizəd qalır)", "plan")
need("Baza bloku (prereg)", f"{BB['JS(A)+JS(M), yalnız set 0 (bit)']} bits for set 0 alone and {BB['JS(A)+JS(M), set 0 + seçilmiş blok (bit)']} bits with the block "
     f"(median for random blocks: {BB['JS(A)+JS(M), set 0 + təsadüfi blok: median (bit)']})", "prereg")

# ---------------------------------------------------------------- 21. Yeddinci rəy: ardıcıl dizayn və üç ssenari
SEQ = rows("power_sequential.csv")
import analyze_study as _AS  # noqa: E402
_zb, _pb, _sp = _AS.obf_bounds([25 / 40, 1.0])
fact("Ardıcıl dizayn: CSV-dəki hədlər obf_bounds ilə eyni", round(_pb[0], 4) == float(SEQ[0]["nominal p sərhədi (aralıq)"]) and round(_pb[1], 4) == float(SEQ[0]["nominal p sərhədi (yekun)"]))
SH0 = next(r for r in SEQ if r["ssenari"].startswith("H0"))
fact("Ardıcıl dizayn: H0-da ümumi rədd ≤ 0,055", float(SH0["rədd (iki tərəfli, cəmi)"]) <= 0.055)
fact("Ardıcıl dizayn: SESOI-də gözlənilən n < 40", all(float(r["gözlənilən n"]) < 40 for r in SEQ if r["ssenari"].startswith("SESOI")))
fact("Ardıcıl dizayn: proqnozda 25-də dayanma ≥ 0,95", all(float(r["25-də dayanma"]) >= 0.95 for r in SEQ if r["ssenari"].startswith("proqnoz")))
sq = lambda sc, c, d=3, doc="md": rng([float(r[c]) for r in SEQ if r["ssenari"].startswith(sc)], d, doc)  # noqa: E731
for lab, sc in (("H0 (Δ = 0)", "H0"), ("SESOI (əmsal = −0,05)", "SESOI"), ("proqnoz (k = 1)", "proqnoz")):
    need(f"Ardıcıl cədvəl ({sc})", lambda d, lab=lab, sc=sc: f"| {lab} | {sq(sc, '25-də dayanma', doc=d)} | {sq(sc, 'gözlənilən n', 1, d)} | {sq(sc, 'dəstəklənir', doc=d)} | "
         f"{sq(sc, 'qeyri-müəyyən', doc=d)} | {sq(sc, 'maraq doğuran effekt yoxdur', doc=d)} | {sq(sc, 'sabit n = 25 (α = 0,05)', doc=d)} | {sq(sc, 'sabit n = 40 (α = 0,05)', doc=d)} |", "plan")
need("Ardıcıl hədlər (plan)", lambda d: f"nominal iki tərəfli p həddi aralıqda {f(SEQ[0]['nominal p sərhədi (aralıq)'], 4, d)}, yekunda {f(SEQ[0]['nominal p sərhədi (yekun)'], 4, d)}", "plan")
need("Ardıcıl H0 (plan)", lambda d: f"iki tərəfli ümumi rədd {f(SH0['rədd (iki tərəfli, cəmi)'], 3, d)}-dür, yəni α qorunur", "plan")
need("Ardıcıl hədlər (prereg)", f"the nominal two-sided p thresholds are {f(SEQ[0]['nominal p sərhədi (aralıq)'], 4)} (interim) and {f(SEQ[0]['nominal p sərhədi (yekun)'], 4)} (final)", "prereg")
need("Üç ssenari (prereg)", f"the simulated design ends in category 3 in {f(SH0['maraq doğuran effekt yoxdur'], 3)} of replications; at the smallest effect of interest it is inconclusive in {sq('SESOI', 'qeyri-müəyyən')}", "prereg")
need("Ardıcıl (CLAUDE)", lambda d: f"nominal p həddi {f(SEQ[0]['nominal p sərhədi (aralıq)'], 4, d)} / {f(SEQ[0]['nominal p sərhədi (yekun)'], 4, d)}", "claude")
need("Ardıcıl (CLAUDE)", lambda d: f"H0-da ümumi rədd {f(SH0['rədd (iki tərəfli, cəmi)'], 3, d)}; SESOI-də güc {sq('SESOI', 'dəstəklənir', doc=d)}, gözlənilən n {sq('SESOI', 'gözlənilən n', 1, d)}; proqnozda 25-də dayanma {sq('proqnoz', '25-də dayanma', doc=d)}", "claude")
need("Üç ssenari (CLAUDE)", lambda d: f"H0-da 3-cü ssenari {f(SH0['maraq doğuran effekt yoxdur'], 3, d)}, SESOI-də qeyri-müəyyən {sq('SESOI', 'qeyri-müəyyən', doc=d)}", "claude")

# ---------------------------------------------------------------- 22. Ardıcıl dizayn draft-da (bərpadan sonra, 24.11.2026)
_st = [float(r["25-də dayanma"]) for r in SEQ if r["ssenari"].startswith("proqnoz")]
absent("Köhnə başlıq (md)", "# Six Swaps: A Minimal-Change Revision of the Azerbaijani QWERTY Keyboard", "md")
need("Draft versiyası (md)", "*Draft v0.8 (target: International Journal of Industrial Ergonomics)", "md")

# ---------------------------------------------------------------- 23. Doqquzuncu mərhələ: SESOI əmsal miqyasında, düzəldilmiş hədd, yenilənmiş mətnlər
CALS = rows("sesoi_calibration.csv")[0]
fact("SESOI kalibrasiyası: orta əmsal −0,05 ± 0,003", abs(float(CALS["kalibrasiyada orta əmsal"]) + 0.05) <= 0.003, CALS["kalibrasiyada orta əmsal"])
fact("SESOI kalibrasiyası: əmsal üzrə k köhnə (median üzrə) k-dan kiçikdir", float(CALS["k (əmsal üzrə)"]) < float(CALS["k (köhnə, median Δ üzrə)"]))
fact("Ardıcıl SESOI ssenarisi: yekun n-də orta əmsal −0,05 ± 0,006",
     all(abs(float(r["orta β (yekun n)"]) + 0.05) <= 0.006 for r in SEQ if r["ssenari"].startswith("SESOI")))
fact("SESOI / proqnoz nisbəti CSV-də düzgün hesablanıb",
     abs(float(CALS["SESOI / proqnoz (əmsal miqyası)"]) - (-0.05) / float(CALS["proqnozda orta əmsal (k = 1, yekun n)"])) < 0.002)
_p30 = _AS.seq_p_bound("yekun", 30)
fact("Yekun hədd: n = 40-da obf_bounds ilə eyni, n = 30-da daha yumşaq", abs(_AS.seq_p_bound("yekun", 40) - _pb[1]) < 1e-6 and _p30 > _pb[1])
PB = f(CALS["proqnozda orta əmsal (k = 1, yekun n)"], 3)
RAT = CALS["SESOI / proqnoz (əmsal miqyası)"]
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Proqnoz əmsalı (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): SESOI nisbəti (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): z liberal (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Ardıcıl (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Ardıcıl (md)
need("Ardıcıl (tex)", f"the design has power {sq('SESOI', 'dəstəklənir')} at a coefficient of -0.05 (expected n {sq('SESOI', 'gözlənilən n', 1)}) "
     f"and stops at n=25 in {f(100 * min(_st), 1)}–{f(100 * max(_st), 1)}% of runs at the predicted effect", "tex")
need("Proqnoz əmsalı (prereg)", f"this corresponds to a mean coefficient of {PB} in the primary model", "prereg")
need("SESOI nisbəti (prereg)", f"about {f(RAT, 2)} of the simulated prediction on the same scale", "prereg")
need("Ardıcıl OC (prereg)", f"power {sq('SESOI', 'dəstəklənir')} with expected n {sq('SESOI', 'gözlənilən n', 1)}; at fixed n = 25 and n = 40 (α = .05) the power would be "
     f"{sq('SESOI', 'sabit n = 25 (α = 0,05)')} and {sq('SESOI', 'sabit n = 40 (α = 0,05)')}; at the predicted effect the study stops at the interim analysis in "
     f"{sq('proqnoz', '25-də dayanma')} of replications; under the null the overall two-sided rejection rate is {f(SH0['rədd (iki tərəfli, cəmi)'], 3)}", "prereg")
need("Yekun hədd n = 30 (prereg)", f"for example {f(_p30, 4)} for n = 30", "prereg")
need("Analiz hədləri (prereg)", f"({f(SEQ[0]['nominal p sərhədi (aralıq)'], 4)} at the interim analysis, {f(SEQ[0]['nominal p sərhədi (yekun)'], 4)} at the final analysis; see Sample size)", "prereg")
need("Köhnə test (prereg)", f"had power {pwr('25', 'md')} at n = 25 for a median change of −0.05 and would have needed about {N80} participants", "prereg")
need("H1b əsas (prereg)", "**H1b (primary, directional).**", "prereg")
for bad in ("**H1b (secondary, directional).**", "It is tested at α = .05 without correction, because it is a secondary confirmation of the same mechanism.",
            "The study is therefore powered for the predicted effect, not for the smallest effect of interest.", "A pilot (6 participants",
            "half of the prediction (0.494", "stimulus sets enriched with class-A bigrams, or longer sets, are used", "(two-sided, α = .05). The by-bigram"):
    absent(f"Köhnə ifadə (prereg): {bad[:40]}", bad, "prereg")
for bad in ("The planned study is therefore adequately powered for the predicted effect but not for the smallest effect of interest",
            "We pre-specify a within-subject protocol: 25 touch typists", "will estimate the effect before the main study", "The smallest effect of interest is half of the prediction",
            "Together they give power", "full run takes about 40 minutes"):
    absent(f"Köhnə ifadə (md): {bad[:40]}", bad, "md")
for bad in ("A pilot with six participants will estimate the effect", "25 touch typists and seven sessions", "A preregistered within-subject protocol is prepared"):
    absent(f"Köhnə ifadə (tex): {bad[:40]}", bad, "tex")
need("Proqnoz (plan)", lambda d: f"küysüz proqnozu sessiya 0 → 5 üçün {dpred('C məşqsiz').replace('.', ',')}-dir", "plan")
need("Proqnoz əmsalı (plan)", lambda d: f"əmsalının ortasına uyğundur: {f(CALS['proqnozda orta əmsal (k = 1, yekun n)'], 3, d)}", "plan")
need("SESOI ms (plan)", lambda d: f"A bigramı M-ə nisbətən {f(MEB['Δ-ya uyğun A bigramı qazancı (ms)'], 1, d)} ms sürətlənir (A sinfinin median IKI-si "
     f"{f(MEB['A bigramlarının median IKI-si, set 0, QÜERTY-Az (ms)'], 1, d)} ms; küysüz median proqnozu −0,1012-yə uyğun {f(MEB['proqnoza uyğun A bigramı qazancı (ms)'], 1, d)} ms başqa miqyasdadır və SESOI ilə müqayisə üçün istifadə olunmur), "
     f"orta bigram başına {f(MEB['Δ-ya uyğun qazanc, orta bigram başına (ms)'], 2, d)} ms", "plan")
need("SESOI nisbəti (plan)", lambda d: f"simulyasiya olunmuş proqnozun {f(RAT, 2, d)} qatıdır", "plan")
need("SESOI k (plan)", lambda d: f"(k = {f(CALS['k (əmsal üzrə)'], 4, d)}; köhnə, median göstəricisi üzrə kalibrasiya: k = {f(CALS['k (köhnə, median Δ üzrə)'], 4, d)}", "plan")
need("Yekun hədd n = 30 (plan)", lambda d: f"məs. n = 30-da {f(_p30, 4, d)}", "plan")
for bad in ("BDU tələbələri, **n = 25** (hədəf)", "0,494 qatıdır, yəni onun yarısıdır", "pilot test üçün yox, effekt ölçüsünü qiymətləndirmək üçündür",
            "Güc analizindəki d_z = 0,6 fərziyyədir, pilot onu real rəqəmlə əvəz edir", "iki tərəfli α = 0,05 (H0-da kalibrlənib, §3);",
            "Ekvivalentlik sərhədi ön qeydiyyatda müəyyən edilməlidir", "`analyze_study.py` dəyişmədən"):
    absent(f"Köhnə ifadə (plan): {bad[:40]}", bad, "plan")
need("Ardıcıl (CLAUDE 32)", lambda d: f"Ardıcıl dizayn yeni kalibrasiya ilə: güc {sq('SESOI', 'dəstəklənir', doc=d)}, gözlənilən n {sq('SESOI', 'gözlənilən n', 1, d)}, "
     f"sabit n = 25 / 40: {sq('SESOI', 'sabit n = 25 (α = 0,05)', doc=d)} / {sq('SESOI', 'sabit n = 40 (α = 0,05)', doc=d)}; H0-da ümumi rədd {f(SH0['rədd (iki tərəfli, cəmi)'], 3, d)}", "claude")
need("SESOI k (CLAUDE 32)", lambda d: f"k = {f(CALS['k (əmsal üzrə)'], 4, d)}; köhnə median üzrə k = {f(CALS['k (köhnə, median Δ üzrə)'], 4, d)}); eyni miqyasda SESOI proqnozun {f(RAT, 2, d)} qatıdır", "claude")
need("Yekun hədd (CLAUDE 32)", lambda d: f"n = 30-da indi {f(_p30, 4, d)}", "claude")

# ---------------------------------------------------------------- beşli rəy (06.12.2026): təkrarlar və yeni yoxlamalar
dp = log("data_prep_log.txt")
_bk = re.search(r"book\.txt: ([\d,]+) sətir \(([\d,]+) təkrar silindi, ([\d,]+) sətirdən; sətirlərin ([\d.]+)%-i, simvolların ([\d.]+)%-i\)", dp).groups()
_cm = re.search(r"comments\.txt: ([\d,]+) şərh \(([\d,]+) təkrar silindi\)", dp).groups()
_wk = re.search(r"wiki\.txt: ([\d,]+) məqalə .*?, ([\d,]+) təkrar sətir silindi", dp).groups()
need("Təkrarlar (md)", f"In the book corpus, {_bk[1]} of {_bk[2]} lines ({_bk[3]}%; {_bk[4]}% of characters) were repeats", "md")
need("Təkrarlar (md)", f"the comments lost {_cm[1]} lines and Wikipedia {_wk[1]}", "md")
need("Təkrarlar (tex)", f"In the book corpus {_bk[1]} of {_bk[2]} lines ({_bk[3]}%) were repeats", "tex")
need("Təkrarlar (tex)", f"comments lost {_cm[1]} lines and Wikipedia {_wk[1]}", "tex")
need("Təkrarlar (CLAUDE)", f"Kitabda {_bk[2].replace(',', ' ')} sətirdən {_bk[1].replace(',', ' ')}-si təkrar idi ({f(_bk[3], 1, 'claude')}% sətir, {f(_bk[4], 1, 'claude')}% simvol", "claude")
for c, unit in (("kitab", "sentences"), ("şərh", "comments"), ("vikipediya", "articles")):
    cnt = {"kitab": _bk[0], "şərh": _cm[0], "vikipediya": _wk[0]}[c]
    need(f"Korpus cədvəli (md): {c}", f"| {cnt} {unit} | {int(CS[c]['hərf']):,} | {int(CS[c]['bigram']):,} |", "md")

GCA = {r["korpus"]: r for r in rows("gap_closed_all.csv")}
_gk = "A: acgöz +6 ən yaxşı 6 (A) qazancının %-i"
need("Acgöz +6 test korpuslarında", f"QWERTY+6 attains {GCA['şərh'][_gk]}% (comments) and {GCA['vikipediya'][_gk]}% (Wikipedia)", "md")
need("Acgöz +6 test korpuslarında", f"attains {GCA['şərh'][_gk]}% (comments) and {GCA['vikipediya'][_gk]}% (Wikipedia)", "tex")
_gcols = [("A: bağlanan fərq % (ən yaxşı A düzülüşünə qədər)", "under cost A"),
          ("B: bağlanan fərq % (ən yaxşı B düzülüşünə qədər)", "under cost B"),
          ("xam C: bağlanan fərq % (Optimal və Optimal (B)-nin yaxşısına qədər)", "under raw C"),
          ("məşqsiz C (model): bağlanan fərq % (Optimal və Optimal (B)-nin yaxşısına qədər)", "under frequency-standardised C")]
for col, txt in _gcols:
    need(f"Bağlanan fərq ({txt})", " / ".join(f(GCA[c][col], 1) for c in CORP) + "%" + (" of the gap " if "A" == txt[-1] else " ") + txt, "md")

SSUM = {r["düzülüş"]: r for r in rows("sfs_summary.csv")}
_vcv = "sait–samit–sait (SFS-in %-i)"
need("SFS sait harmoniyası", f"so {SSUM['QÜERTY+6'][_vcv]}% of its same-finger skipgrams are vowel–consonant–vowel sequences", "md")
need("SFS sait harmoniyası", f"against {SSUM['QÜERTY-Az'][_vcv]}% for QWERTY-Az and {SSUM['PÜŞUD'][_vcv]}% for PÜŞUD; the right index finger carries "
     f"{SSUM['QÜERTY+6']['həmin barmağın payı (SFS-in %-i)']}% of them", "md")
need("SFS sait harmoniyası (tex)", f"{SSUM['QÜERTY+6'][_vcv]}% of its same-finger skipgrams are vowel–consonant–vowel sequences", "tex")
need("SFS sait harmoniyası (tex)", f"(QWERTY-Az {SSUM['QÜERTY-Az'][_vcv]}%, PÜŞUD {SSUM['PÜŞUD'][_vcv]}%)", "tex")
fact("SFS: sağ şəhadət (barmaq 4) ən çox SFS daşıyır", SSUM["QÜERTY+6"]["ən çox SFS olan barmaq"] == "4")

LMX = {(r["korpus"], r["düzülüş"]): r for r in rows("layout_metrics_extra.csv")}
_cf = "ABŞ QWERTY ilə ziddiyyət: basma %"
need("ABŞ QWERTY ziddiyyəti", f"QWERTY+6 moves {LMX[('kitab', 'QÜERTY+6')]['ABŞ QWERTY ilə ziddiyyət: hərf sayı']} of them "
     f"({', '.join(LMX[('kitab', 'QÜERTY+6')]['ziddiyyətli hərflər'])}), which carry {LMX[('kitab', 'QÜERTY+6')][_cf]}% of keystrokes on books; "
     f"PÜŞUD moves {LMX[('kitab', 'PÜŞUD')]['ABŞ QWERTY ilə ziddiyyət: hərf sayı']} ({LMX[('kitab', 'PÜŞUD')][_cf]}%) and the best-found layout "
     f"{LMX[('kitab', 'Optimal')]['ABŞ QWERTY ilə ziddiyyət: hərf sayı']} ({f(LMX[('kitab', 'Optimal')][_cf], 2)}%)", "md")
fact("QÜERTY-Az ABŞ QWERTY ilə ziddiyyətsizdir", float(LMX[("kitab", "QÜERTY-Az")][_cf]) == 0.0)
_h8 = "ev mövqeyi (8 düymə) %"
need("Ev mövqeyi (8)", f"carry {LMX[('kitab', 'QÜERTY-Az')][_h8]}% of keystrokes in QWERTY-Az, {LMX[('kitab', 'PÜŞUD')][_h8]}% in PÜŞUD, "
     f"{LMX[('kitab', 'QÜERTY+6')][_h8]}% in QWERTY+6 and {LMX[('kitab', 'Optimal')][_h8]}% in the best-found layout", "md")
need("LSB", f"fall from {f(LMX[('kitab', 'QÜERTY-Az')]['LSB %'], 2)}% to {LMX[('kitab', 'QÜERTY+6')]['LSB %']}% with QWERTY+6 (PÜŞUD {LMX[('kitab', 'PÜŞUD')]['LSB %']}%)", "md")
_sd = "məsafə ilə çəkilmiş SFB (pay × məsafə)"
need("Məsafə ilə SFB", f"gives {LMX[('kitab', 'QÜERTY-Az')][_sd]} for QWERTY-Az, {LMX[('kitab', 'PÜŞUD')][_sd]} for PÜŞUD and {LMX[('kitab', 'QÜERTY+6')][_sd]} for QWERTY+6", "md")
_cc = "mərkəz sütunlar (T G B Y H N) %"
need("Mərkəz sütunlar", f"PÜŞUD concentrates {LMX[('kitab', 'PÜŞUD')][_cc]}% of keystrokes on the two centre columns", "md")
need("Mərkəz sütunlar", f"against {LMX[('kitab', 'QÜERTY+6')][_cc]}% for QWERTY+6", "md")

CBA = {r["korpus"]: r for r in rows("cost_b_alternation.csv")}
_kb = CBA["kitab"]
need("B alternasiya (md)", f"the measured same-hand cells contribute +{f(_kb['eyni əl xanalarından (ölçülmüş)'], 1)} ms and the derived alternation cells "
     f"{f(_kb['alternasiya xanalarından (törədilmiş)'], 1)} ms, because QWERTY+6 has {f(_kb['alternasiya kütləsi: QÜERTY+6 − PÜŞUD (faiz bəndi)'], 1)} percentage points more", "md")
_dl = "bərabərləşmə: alternasiya xanalarına + δ (ms)"
_lm = [float(CBA[c]["bərabərləşmə: alternasiya xanaları × λ"]) for c in CORP]
need("B alternasiya δ (md)", f"{CBA['kitab'][_dl]} ms (books), {CBA['şərh'][_dl]} ms (comments) or {CBA['vikipediya'][_dl]} ms (Wikipedia), or "
     f"when every alternation cell is scaled by {f(min(_lm), 2)}–{f(max(_lm), 2)}", "md")
need("B alternasiya: bərabərləşmə yalnız bərabər sürüşmə ssenarisinə aiddir", "This break-even refers to that uniform-shift scenario only", "md")
absent("Köhnə iddia: alternasiya mütləq sürətlidir", "which contradicts the usual finding that hand alternation is fast", "md")
_dls = [float(CBA[c][_dl]) for c in CORP]
need("B alternasiya (tex)", f"the same-hand cells contribute +{f(_kb['eyni əl xanalarından (ölçülmüş)'], 1)} ms", "tex")
need("B alternasiya (tex)", f"every alternation cell were {f(min(_dls), 1)}–{f(max(_dls), 1)} ms slower ({f(min(_lm), 2)}–{f(max(_lm), 2)} times its value)", "tex")
fact("B alternasiya: λ ilə orta alternasiya xanası ≥ orta eyni əl xanası",
     all(float(CBA[c]["orta alternasiya xanası (ms)"]) * float(CBA[c]["bərabərləşmə: alternasiya xanaları × λ"]) >= float(CBA[c]["orta eyni əl xanası, i ≠ j (ms)"]) for c in CORP))

CCX = rows("cost_c_extra.csv")
def _cx(variant, nmins):
    return [float(r["PÜŞUD − QÜERTY+6 (ms)"]) for r in CCX if r["variant"] == variant and int(r["n_min"]) in nmins]
_r1 = _cx("xam C", (50, 100))
_r5 = _cx("xam C", (500,))
_ro = _cx("məşqsiz C (müşahidə xanaları + model)", (50, 100, 500))
_rk = _cx("məşqsiz C (düymə tezliyi də)", (50, 100, 500))
_ra = _cx("məşqsiz C (model)", (50, 100, 500)) + _ro + _rk
need("C: n_min 50/100", f"ranges from {f(min(_r1), 2)} to {f(max(_r1), 2)} ms; with *n*_min = 500, raw C also favours QWERTY+6 over PÜŞUD by {f(min(_r5), 2)}–{f(max(_r5), 2)} ms", "md")
need("C: müşahidə xanaları", f"but with a smaller margin ({f(min(_ro), 2)}–{f(max(_ro), 2)} ms)", "md")
need("C: düymə tezliyi", f"leaves QWERTY+6 ahead by {f(min(_rk), 2)}–{f(max(_rk), 2)} ms", "md")
fact("C: bütün məşqsiz variantlarda QÜERTY+6 qabaqdadır", min(_ra) > 0)
_bt = {r["korpus"]: r for r in CCX if "bootstrap" in r["variant"]}
need("C: bootstrap (md)", f"[{_bt['kitab']['2,5%']}, {_bt['kitab']['97,5%']}] ms (books), [{f(_bt['şərh']['2,5%'], 2)}, {_bt['şərh']['97,5%']}] ms (comments) and "
     f"[{_bt['vikipediya']['2,5%']}, {_bt['vikipediya']['97,5%']}] ms (Wikipedia); PÜŞUD is faster in "
     f"{f(100 * float(_bt['kitab']['PÜŞUD daha sürətli olan təkrarların payı']), 1)}%, {f(100 * float(_bt['şərh']['PÜŞUD daha sürətli olan təkrarların payı']), 1)}% and "
     f"{f(100 * float(_bt['vikipediya']['PÜŞUD daha sürətli olan təkrarların payı']), 1)}% of the replicates", "md")
need("C: (tex)", f"raw C favours \\qsix{{}} by {f(min(_r5), 1)}–{f(max(_r5), 1)} ms when cells with fewer than 500 observations", "tex")
need("C: (tex)", f"keep \\qsix{{}} ahead by {f(min(_ra), 1)}–{f(max(_ra), 1)} ms", "tex")
need("C: bootstrap (tex)", f"[{f(_bt['kitab']['2,5%'], 1)}, {f(_bt['kitab']['97,5%'], 1)}], [{f(_bt['şərh']['2,5%'], 1)}, {f(_bt['şərh']['97,5%'], 1)}] and "
     f"[{f(_bt['vikipediya']['2,5%'], 1)}, {f(_bt['vikipediya']['97,5%'], 1)}] ms", "tex")

CAD = {(r["korpus"], r["düzülüş"]): r for r in rows("cost_a_decomposition.csv")}
_sh = [CAD[(c, "PÜŞUD − QÜERTY+6")]["SFB payı fərqdə %"] for c in CORP]
need("A parçalanması (md)", f"the same-finger term makes up {_sh[0]}% (books), {_sh[1]}% (comments) and {_sh[2]}% (Wikipedia) of PÜŞUD − QWERTY+6", "md")
_be = [-float(CAD[(c, "PÜŞUD − QÜERTY+6")]["baza səy"]) for c in CORP]
need("A parçalanması: baza səy", f"the base effort favours PÜŞUD by {f(min(_be), 3)}–{f(max(_be), 3)}", "md")
fact("A parçalanması: baza səy PÜŞUD-un xeyrinədir", min(_be) > 0)
need("A parçalanması (tex)", f"the same-finger term makes up {min(float(x) for x in _sh)}–{max(float(x) for x in _sh)}% of the margin", "tex")
CBE = rows("cost_a_breakeven.csv")
_b00 = [float(r["bərabərləşmə SFB_PEN (QÜERTY+6 = PÜŞUD)"]) for r in CBE if r["SAME_HAND_PEN"] == "0.0" and r["ROW_JUMP_PEN"] == "0.0"]
need("A bərabərləşmə", f"only if the same-finger penalty falls below {f(min(_b00), 2)}–{f(max(_b00), 2)}, against 3.0", "md")
need("A bərabərləşmə (tex)", f"only below a same-finger penalty of {f(min(_b00), 2)}–{f(max(_b00), 2)}", "tex")
fact("A bərabərləşmə: SH = 0,3-də SFB cəzası olmadan da QÜERTY+6 qabaqdadır",
     all(float(r["bərabərləşmə SFB_PEN (QÜERTY+6 = PÜŞUD)"]) < 0 for r in CBE if r["SAME_HAND_PEN"] == "0.3"))
GRD = rows("greedy_rederived.csv")
_sharedv = [int(r["QÜERTY+6 ilə ortaq"]) for r in GRD]
need("Acgöz yenidən seçimi", f"sharing {min(_sharedv)}–{max(_sharedv)} swaps with QWERTY+6", "md")
need("Acgöz yenidən seçimi (tex)", f"({min(_sharedv)}–{max(_sharedv)} swaps shared with \\qsix{{}})", "tex")
fact(f"Acgöz yenidən seçimi: {len(GRD)} çəkinin hamısında A və B-də PÜŞUD-u keçir",
     len(GRD) == 27 and all(r[k] == "True" for r in GRD for k in r if k.endswith("< PÜŞUD") or k.endswith("(A, bu çəkilərlə)")))

QB = {r["xərc"]: r for r in rows("qap_bounds.csv")}
need("QAP (md)", f"{f(QB['A (model)']['Gilmore–Lawler aşağı sərhədi'], 4)} for cost A and {f(QB['B (ms)']['Gilmore–Lawler aşağı sərhədi'], 2)} ms for cost B. Because the optimum lies at or above the bound, "
     f"the best-found layouts exceed the optimum by at most {QB['A (model)']['boşluq % (ən çox)']}% (cost A) and {QB['B (ms)']['boşluq % (ən çox)']}% (cost B), "
     f"computed as best found / bound − 1", "md")
fact("QAP: boşluq = ən yaxşı / sərhəd − 1 (məxrəc sərhəddir)", all(
    f(100 * (float(QB[k]["tapılmış ən yaxşı"]) / float(QB[k]["Gilmore–Lawler aşağı sərhədi"]) - 1), 2) == f(QB[k]["boşluq % (ən çox)"], 2) for k in QB))
need("QAP (tex)", f"at most {QB['A (model)']['boşluq % (ən çox)']}% (cost~A) and {QB['B (ms)']['boşluq % (ən çox)']}% (cost~B) above the optimum", "tex")
from kbd_eval import hand as hand_of  # noqa: E402
VOW = "aeəıioöuü"
fact("QÜERTY+6-da 9 saitin hamısı sağ əldədir", all(hand_of(LAYOUTS["QÜERTY+6"][v]) == 1 for v in VOW))
FL = {r["düzülüş"]: r for r in rows("finger_load.csv")}
_idx = lambda n: float(FL[n]["L index"]) + float(FL[n]["R index"])  # noqa: E731
need("Barmaq yükü: QÜERTY+6 sağ şəhadət və şəhadətlər cəmi (md)",
     f"the right index finger types {f(FL['QÜERTY+6']['R index'], 1)}% of letters, nearly as much as in PÜŞUD, yet its same-finger rate is "
     f"{WIDE[SFB]['QÜERTY+6 (kitab)']}%. The two index fingers together, however, carry {f(_idx('QÜERTY+6'), 1)}% of letters in QWERTY+6 "
     f"against {f(_idx('PÜŞUD'), 1)}% in PÜŞUD", "md")
fact("Klaviş etiketləri: 32 − 12 = 20 hərf yerində qalır", sum(LAYOUTS["QÜERTY-Az"][c] == LAYOUTS["QÜERTY+6"][c] for c in LAYOUTS["QÜERTY-Az"]) == 20)
need("Etiketlər (md)", "remain correct for 20 of the 32 letters", "md")
need("Alternasiya kitab (md)", f"hand alternation rises from {WIDE['Əl alternasiyası %']['QÜERTY-Az (kitab)']}% to {WIDE['Əl alternasiyası %']['QÜERTY+6 (kitab)']}% (books)", "md")
fact("QAP: tapılmış ən yaxşı = Optimal xərcləri", f(QB["A (model)"]["tapılmış ən yaxşı"], 5) == f(SAMOD[("kitab", "Optimal (model, SA v3)")], 5))

# ---- H1-in qarışıqlığı: sinif alternasiyası və real sıfır simulyasiyası (beşli rəy, study_design_checks.py)
CALT = {r["sinif"]: r for r in rows("class_alternation.csv")}
_aA0, _aA6 = CALT["A"]["alternasiya % (QÜERTY-Az)"], CALT["A"]["alternasiya % (QÜERTY+6)"]
_aM0, _aM6 = CALT["M"]["alternasiya % (QÜERTY-Az)"], CALT["M"]["alternasiya % (QÜERTY+6)"]
fact("A sinfi QÜERTY-Az-da alternasiyasızdır (SFB)", float(_aA0) == 0.0)
# (çıxarıldı: istifadəçi testi detalları 2-ci məqaləyə köçürüldü; plan/ön qeydiyyatda yoxlanılır) need("Sinif alternasiyası (md)", f"rises from 0% under QWERTY-Az to {f(_aA6, 2)}% under QWERTY+6, against {f(_aM0, 2)}% to {f(_aM6, 2)}% for class M", "md")
need("Sinif alternasiyası (tex)", f"(0% to {f(_aA6, 2)}%, class M {f(_aM0, 2)}% to {f(_aM6, 2)}%)", "tex")
need("Sinif alternasiyası (prereg)", f"(0% → {f(_aA6, 2)}% on books, class M {f(_aM0, 2)}% → {f(_aM6, 2)}%", "prereg")
need("Sinif alternasiyası (plan §2)", lambda d: f"0%-dən {f(_aA6, 2, d)}%-ə, M-də isə {f(_aM0, 2, d)}%-dən {f(_aM6, 2, d)}%-ə", "plan")
need("Sinif alternasiyası (plan §3e)", lambda d: f"QÜERTY+6-da {f(_aA6, 2, d)}%. M sinfində alternasiya {f(_aM0, 2, d)}%-dən {f(_aM6, 2, d)}%-ə qalxır, "
     f"B sinfində {f(CALT['B']['alternasiya % (QÜERTY-Az)'], 1, d)}%-dən 0%-ə", "plan")

SDC = {(r["ssenari"], r["n"], r["model"]): r for r in rows("study_design_checks.csv")}
_N0 = [k for k in SDC if k[0].startswith("real sıfır")]
_rej = lambda ks: [float(SDC[k]["rədd (p < 0,05, əmsal < 0)"]) for k in ks]  # noqa: E731
_coef = lambda ks: [float(SDC[k]["orta əmsal"]) for k in ks]  # noqa: E731
_b0 = [k for k in _N0 if k[2] == "əsas model"]
_c0 = [k for k in _N0 if k[2] == "kovariatlı model"]
_b25 = [k for k in _b0 if k[1] == "25"]
_b40 = [k for k in _b0 if k[1] == "40"]
_cS = [k for k in SDC if k[0] == "SESOI" and k[2] == "kovariatlı model"]
_cP = [k for k in SDC if k[0].startswith("proqnoz") and k[2] == "kovariatlı model"]
fact("study_design_checks: 16 sətir, hər biri 1000 təkrar", len(SDC) == 16 and all(r["təkrar"] == "1000" for r in SDC.values()))
fact("Real sıfır: kovariatlı model heç vaxt rədd etmir", max(_rej(_c0)) == 0.0)
_r = lambda xs, d=1: (f(100 * min(xs), d), f(100 * max(xs), d))  # noqa: E731
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Real sıfır: əsas model (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Real sıfır: kovariatlı (md)
# PLOS versiyası (06.12.2026): bu paraqraf draft-dan çıxarıldı (istifadəçi testi 2-ci məqalədədir; rəqəmlər plan/ön qeydiyyatda yoxlanılır): Kovariatlı güc (md)
need("Real sıfır (tex)", f"rejects in {_r(_rej(_b0))[0]}–{_r(_rej(_b0))[1]}% of runs", "tex")
need("Kovariatlı güc (tex)", f"has power {f(min(_rej(_cS)), 2)}–{f(max(_rej(_cP)), 2)}", "tex")
need("Real sıfır (prereg)", f"rejected in {_r(_rej(_b0))[0]}–{_r(_rej(_b0))[1]}% of replications", "prereg")
for k, r in SDC.items():
    lab = {"real sıfır": "real sıfır (tanışsızlıq: say)", "real sıfır (ikili tanışsızlıq)": "real sıfır (tanışsızlıq: ikili)"}.get(k[0], k[0])
    mod = "əsas" if k[2] == "əsas model" else "kovariatlı"
    need(f"Plan §3e cədvəli: {k}", lambda d, r=r, mod=mod: f"| {k[1]} | {mod} | {f(r['orta əmsal'], 4, d)} | {f(r['rədd (p < 0,05, əmsal < 0)'], 3, d)} |", "plan")
    if k[1] == "25" and mod == "əsas":
        need(f"Plan §3e ssenari adı: {lab}", f"| {lab} | 25 |", "plan")
need("Plan §3e: kovariatlı güc", lambda d: f"güc SESOI-də {f(min(_rej(_cS)), 2, d)}–{f(max(_rej(_cS)), 2, d)}, proqnozda {f(min(_rej(_cP)), 2, d)}–{f(max(_rej(_cP)), 2, d)}-dur", "plan")
need("Plan §3e: real sıfırda rədd", lambda d: f"sıfırı {f(100 * min(_rej(_b0)), 0, d)}–{f(100 * max(_rej(_b0)), 0, d)}% hallarda rədd edir", "plan")
# PLOS versiyasının qısa "Next step: a user study" paraqrafı
# (çıxarıldı: istifadəçi testi detalları 2-ci məqaləyə köçürüldü; plan/ön qeydiyyatda yoxlanılır) need("İstifadəçi testi (md, qısa): proqnoz", f"predicts a change of {dpred('C məşqsiz')} in the median log-ratio", "md")
# (çıxarıldı: istifadəçi testi detalları 2-ci məqaləyə köçürüldü; plan/ön qeydiyyatda yoxlanılır) need("İstifadəçi testi (md, qısa): real sıfır", f"rejected the null in {_r(_rej(_b0))[0]}–{_r(_rej(_b0))[1]}% of simulated studies", "md")
# (çıxarıldı: istifadəçi testi detalları 2-ci məqaləyə köçürüldü; plan/ön qeydiyyatda yoxlanılır) need("İstifadəçi testi (md, qısa): kovariatlı güc", f"has little power ({f(min(_rej(_cS)), 2)}–{f(max(_rej(_cP)), 2)})", "md")

# ---------------------------------------------------------------- 36. İkinci beşli rəy (revision_checks.py)
CAND = {(r["korpus"], r["düzülüş"]): r for r in rows("candidates.csv")}
_FAK = next(k for c, k in CAND if c == "kitab" and k.startswith("cəbhə A"))
for lab, nm in [("QWERTY+2", "QÜERTY+2"), ("QWERTY+3", "QÜERTY+3"), ("QWERTY+6", "QÜERTY+6"), ("Same-hand +6", "Eyni əl +6"),
                ("Pareto front (cost A)", _FAK), ("PÜŞUD", "PÜŞUD")]:
    r = CAND[("kitab", nm)]
    vals = [r["dəyişmə sayı (Cayley)"], r["yerini dəyişən hərf"], f(r["R %"], 2), f(r["SFB %"], 2), f(r["xərc A"], 4),
            f(r["xərc B (ms)"], 2), f(r["C xam (ms)"], 2), f(r["C standartlaşdırılmış (ms)"], 2)]
    table("Cədvəl 6 (namizədlər)", "md", "**Table 6.**", lab, vals)
_q2 = {c: CAND[(c, "QÜERTY+2")] for c in CORP}
_pu = {c: CAND[(c, "PÜŞUD")] for c in CORP}
fact("QÜERTY+2: B, xam C və standart C-də hər korpusda PÜŞUD-dan pis", all(
    float(_q2[c][k]) > float(_pu[c][k]) for c in CORP for k in ("xərc B (ms)", "C xam (ms)", "C standartlaşdırılmış (ms)")))
fact("QÜERTY+2: A-da kitab və vikidə PÜŞUD-dan pis, şərhdə yaxşı",
     float(_q2["kitab"]["xərc A"]) > float(_pu["kitab"]["xərc A"]) and float(_q2["vikipediya"]["xərc A"]) > float(_pu["vikipediya"]["xərc A"])
     and float(_q2["şərh"]["xərc A"]) < float(_pu["şərh"]["xərc A"]))
need("QÜERTY+2 (md)", f"moves {_q2['kitab']['yerini dəyişən hərf']} letters carrying {f(_q2['kitab']['R %'], 2)}% of keystrokes and lowers SFB from "
     f"{WIDE[SFB]['QÜERTY-Az (kitab)']}% to {f(_q2['kitab']['SFB %'], 2)}%", "md")
fact("Cəbhə A: A, B, xam C-də hər korpusda QÜERTY+6-dan yaxşı, standart C-də pis", all(
    float(CAND[(c, _FAK)][k]) < float(CAND[(c, "QÜERTY+6")][k]) for c in CORP for k in ("xərc A", "xərc B (ms)", "C xam (ms)"))
    and all(float(CAND[(c, _FAK)]["C standartlaşdırılmış (ms)"]) > float(CAND[(c, "QÜERTY+6")]["C standartlaşdırılmış (ms)"]) for c in CORP))
need("Cəbhə A: R (md)", f"It relocates fewer keystrokes ({f(CAND[('kitab', _FAK)]['R %'], 2)}% against {f(CAND[('kitab', 'QÜERTY+6')]['R %'], 2)}% on books) "
     f"but needs {CAND[('kitab', _FAK)]['dəyişmə sayı (Cayley)']} swaps and {CAND[('kitab', _FAK)]['yerini dəyişən hərf']} moved letters", "md")
absent("Köhnə iddia: standart C uzunmüddətli istifadəni təsvir edir", "describes long-term use", "md")
absent("Köhnə iddia: xam C keçiddən sonrakı ilk həftələr", "Raw C describes the first weeks after a switch", "md")
absent("Köhnə iddia: məşqdən təmizlənmiş C bərabər məşq", "approximates the motor cost at equal practice", "md")

CONT = {(r["xərc"], r["əlavə dəyişmə"]): r for r in rows("continuations.csv")}
_ca, _cb = CONT[("A", "3")], CONT[("B", "3")]
need("Davamlar: sayılan düzülüş", f"({int(_ca['sayılan düzülüş (hamısı, k ≤ 3)']):,} layouts", "md")
need("Davamlar: A", f"moves the same six letters as QWERTY+6 ({', '.join(_ca['ən yaxşı davamda yerini dəyişən hərflər'].split())}), paired differently, "
     f"and reaches {_ca['ən yaxşı davam']} against {_ca['acgöz QÜERTY+(3+k)']}; QWERTY+6 attains {_ca['acgözün qazanc payı % (QÜERTY+3-dən)']}% of its gain", "md")
fact("Davamlar: A-da ən yaxşı davam QÜERTY+6 ilə eyni 6 hərfi oynadır",
     sorted(_ca["ən yaxşı davamda yerini dəyişən hərflər"].split()) == sorted(ch for s in [("m", "ü"), ("e", "y"), ("h", "i")] for ch in s))
need("Davamlar: B", f"moves other letters ({', '.join(_cb['ən yaxşı davamda yerini dəyişən hərflər'].split())}) and reaches {_cb['ən yaxşı davam']} ms "
     f"against {f(_cb['acgöz QÜERTY+(3+k)'], 2)} ms, so QWERTY+6 attains only {_cb['acgözün qazanc payı % (QÜERTY+3-dən)']}%", "md")

ML = {r["düzülüş"]: r for r in rows("matched_loads.csv")}
_p, _a, _q = ML["PÜŞUD"], ML["QÜERTY-Az"], ML["QÜERTY+6"]
need("Oxşar yüklər: nümunə", f"{int(_p['n']):,} samples from 8 chains, 4 started from the layout and 4 from the lowest-rate layout found", "md")
need("Oxşar yüklər: PÜŞUD", f"With PÜŞUD's loads, the median same-finger rate is {f(_p['təsadüfi: SFB median %'], 2)}% (95% range "
     f"{f(_p['təsadüfi: SFB 2.5%'], 2)}–{f(_p['təsadüfi: SFB 97.5%'], 2)}%; chain medians {f(_p['zəncir medianları: min'], 2)}–"
     f"{f(_p['zəncir medianları: max'], 2)}%), and PÜŞUD's {f(_p['SFB %'], 2)}% is lower than {f(_p['düzülüşdən yüksək SFB payı %'], 2)}% of them", "md")
need("Oxşar yüklər: PÜŞUD alt hədd", f"{f(_p['ən aşağı SFB (SA) %'], 2)}% within ±1 point ({_p['ən aşağıya çatan SA işi (8-dən)']} of 8 runs)", "md")
need("Oxşar yüklər: QÜERTY-Az və QÜERTY+6 medianları", f"With the loads of QWERTY-Az and QWERTY+6 the medians are {f(_a['təsadüfi: SFB median %'], 2)}% and {f(_q['təsadüfi: SFB median %'], 2)}%", "md")
need("Oxşar yüklər: QÜERTY-Az və QÜERTY+6 ən aşağı", f"layouts with {f(_a['ən aşağı SFB (SA) %'], 2)}% and {f(_q['ən aşağı SFB (SA) %'], 2)}% were found", "md")
_mp, _ma = float(_p["təsadüfi: SFB median %"]), float(_a["təsadüfi: SFB median %"])
need("Oxşar yüklər: simmetrik müqayisə", f"PÜŞUD's loads raise the typical same-finger rate by about {f(_mp - _ma, 1)} points ({f(_mp, 2)}% against {f(_ma, 2)}%)", "md")
fact("Oxşar yüklər: yük fərqi PÜŞUD-un bütün artıq SFB-sindən böyükdür", _mp - _ma > float(_p["SFB %"]) - float(_a["SFB %"]))
need("Oxşar yüklər: yerləşmə", f"PÜŞUD lies {f(_mp - float(_p['SFB %']), 1)} points below the median for its loads, whereas QWERTY-Az lies at the median for its own "
     f"({f(_a['düzülüşdən yüksək SFB payı %'], 2)}% of its matched layouts have a higher rate)", "md")
MTOL = {r["tolerantlıq (faiz bəndi)"]: r for r in rows("matched_tolerance.csv")}
need("Oxşar yüklər: tolerantlıq", f"and {f(MTOL['0.5']['ən aşağı SFB (SA, 4 iş) %'], 2)}% within ±0.5 points, but {f(MTOL['2.0']['ən aşağı SFB (SA, 4 iş) %'], 2)}% within ±2 points, "
     f"where the median is {f(MTOL['2.0']['təsadüfi: SFB median %'], 2)}% and PÜŞUD is lower than {f(MTOL['2.0']['PÜŞUD-dan yüksək SFB payı %'], 1)}% of the random layouts", "md")
fact("Tolerantlıq: ±2-də alt hədd kəskin düşür (kövrəkdir)", float(MTOL["2.0"]["ən aşağı SFB (SA, 4 iş) %"]) < 5 < float(MTOL["1.0"]["ən aşağı SFB (SA, 4 iş) %"]))
need("Oxşar yüklər: sait–samit", f"is {f(_p['təsadüfi: sait–samit median %'], 2)}% ({f(_p['təsadüfi: sait–samit 2.5%'], 2)}–"
     f"{f(_p['təsadüfi: sait–samit 97.5%'], 2)}%), so PÜŞUD's {f(_p['SFB-də sait–samit %'], 1)}% is typical", "md")
fact("Oxşar yüklər: PÜŞUD-un sait–samit payı 95% aralığındadır",
     float(_p["təsadüfi: sait–samit 2.5%"]) <= float(_p["SFB-də sait–samit %"]) <= float(_p["təsadüfi: sait–samit 97.5%"]))
fact("Oxşar yüklər: SFB = metrics (3 düzülüş)", all(f(ML[n]["SFB %"], 2) == WIDE[SFB][f"{n} (kitab)"] for n in ML))
fact("Oxşar yüklər: QÜERTY-Az və QÜERTY+6 yükləri < 1% SFB-yə imkan verir, PÜŞUD-unku yox",
     float(_a["ən aşağı SFB (SA) %"]) < 1 and float(_q["ən aşağı SFB (SA) %"]) < 1 and float(_p["ən aşağı SFB (SA) %"]) > 10)
_half = (float(_p["ən aşağı SFB (SA) %"]) - float(WIDE[SFB]["QÜERTY-Az (kitab)"])) / (float(_p["SFB %"]) - float(WIDE[SFB]["QÜERTY-Az (kitab)"]))
fact("Oxşar yüklər: alt hədd PÜŞUD-un QÜERTY-Az-dan artıq SFB-sinin təxminən yarısıdır (0,4–0,6)", 0.4 <= _half <= 0.6, str(_half))
need("Nəticələr: median", f"Random layouts with such loads have a median same-finger rate of {f(_mp, 1)}%, against {f(_ma, 1)}% with the loads of QWERTY-Az", "md")
need("Annotasiya: median", f"random layouts with the same loads have a median of {f(_mp, 1)}%", "md")
absent("Köhnə iddia: yük, yerləşmə yox", "not its letter placement", "md")
absent("Köhnə səhv: less than halves", "less than halves", "md")

ERG = {(r["korpus"], r["düzülüş"]): r for r in rows("ergonomics.csv")}
_e = lambda n, k: ERG[("kitab", n)][k]  # noqa: E731
need("Erqonomika: çeçələ və ən yüklü barmaq", f"QWERTY+6 cuts the little-finger load of QWERTY-Az from {_e('QÜERTY-Az', 'çeçələlər %')}% to "
     f"{_e('QÜERTY+6', 'çeçələlər %')}% of keystrokes (books), but raises the load on its busiest finger, the right index finger, from "
     f"{_e('QÜERTY-Az', 'ən yüklü barmaq %')}% to {_e('QÜERTY+6', 'ən yüklü barmaq %')}%", "md")
fact("Erqonomika: ən yüklü barmaqlar", _e("QÜERTY-Az", "ən yüklü barmaq") == _e("QÜERTY+6", "ən yüklü barmaq") == "sağ şəhadət"
     and _e("PÜŞUD", "ən yüklü barmaq") == "sol şəhadət" and _e("Eyni əl +6", "ən yüklü barmaq") == "sağ orta")
need("Erqonomika: PÜŞUD və eyni əl", f"PÜŞUD's busiest finger, the left index finger, carries {f(_e('PÜŞUD', 'ən yüklü barmaq %'), 2)}%, and that of the "
     f"same-hand alternative, the right middle finger, {_e('Eyni əl +6', 'ən yüklü barmaq %')}%", "md")
from kbd_eval import finger as _fing  # noqa: E402
fact("QÜERTY+6 sağ şəhadət: e, f, i, u, ü, ə", sorted(c for c, ps in LAYOUTS["QÜERTY+6"].items() if _fing(ps) == 4) == sorted("efiuüə"))
need("QÜERTY+6 sağ şəhadət (md)", "QWERTY+6 puts five vowels, *e*, *i*, *u*, *ü* and *ə*, and the consonant *f* on the right index finger", "md")
absent("Köhnə səhv: ə ən çox işlənən hərfdir", "The most frequent letter, *ə*", "md")

_nat = CAND[("kitab", "milli hərflər (A)")]
table("Cədvəl 6 (namizədlər)", "md", "**Table 6.**", "National letters only",
      [_nat["dəyişmə sayı (Cayley)"], _nat["yerini dəyişən hərf"], f(_nat["R %"], 2), f(_nat["SFB %"], 2), f(_nat["xərc A"], 4),
       f(_nat["xərc B (ms)"], 2), f(_nat["C xam (ms)"], 2), f(_nat["C standartlaşdırılmış (ms)"], 2)])
fact("Milli hərflər: xam C-də hər korpusda QÜERTY+6 və PÜŞUD-dan yaxşı; B və standart C-də PÜŞUD-dan pis", all(
    float(CAND[(c, "milli hərflər (A)")]["C xam (ms)"]) < min(float(CAND[(c, x)]["C xam (ms)"]) for x in ("QÜERTY+6", "PÜŞUD"))
    and float(CAND[(c, "milli hərflər (A)")]["xərc B (ms)"]) > float(CAND[(c, "PÜŞUD")]["xərc B (ms)"])
    and float(CAND[(c, "milli hərflər (A)")]["C standartlaşdırılmış (ms)"]) > float(CAND[(c, "PÜŞUD")]["C standartlaşdırılmış (ms)"]) for c in CORP))
need("Milli hərflər (md)", f"moves {_nat['yerini dəyişən hərf']} letters carrying {f(_nat['R %'], 2)}% of keystrokes and leaves every letter shared with English in place. "
     f"It lowers cost A from {f(LONG[('kitab', 'QÜERTY-Az', 'Xərc (aşağı=yaxşı)')], 2)} to {f(_nat['xərc A'], 2)} and cost B from "
     f"{f(ms('kitab', 'QÜERTY-Az'), 1)} to {f(_nat['xərc B (ms)'], 1)} ms", "md")
need("Milli hərflər: SFB (md)", f"but it keeps {f(_nat['SFB %'], 2)}% same-finger bigrams", "md")
need("Erkən mərhələ: QÜERTY+3 SFB", f"raise the same-finger rate slightly ({f(CAND[('kitab', 'QÜERTY+3')]['SFB %'], 2)}% against "
     f"{WIDE[SFB]['QÜERTY-Az (kitab)']}% for QWERTY-Az)", "md")
fact("Xam C: QÜERTY+3 hər korpusda QÜERTY+6-dan yaxşıdır",
     all(float(CAND[(c, "QÜERTY+3")]["C xam (ms)"]) < float(CAND[(c, "QÜERTY+6")]["C xam (ms)"]) for c in CORP))

CXE = [r for r in rows("cost_c_extra.csv") if r["n_min"] == "500" and r["variant"] == "xam C"]
_qz = {r["korpus"]: float(r["QÜERTY-Az − QÜERTY+6 (ms)"]) for r in CXE}
need("C n_min=500: QÜERTY-Az öndədir", f"QWERTY-Az is then ahead of QWERTY+6 on comments (by {f(-_qz['şərh'], 2)} ms) and Wikipedia (by {f(-_qz['vikipediya'], 2)} ms)", "md")
fact("C n_min=500: QÜERTY-Az şərh və vikidə öndə, kitabda geridə", _qz["şərh"] < 0 and _qz["vikipediya"] < 0 and _qz["kitab"] > 0)

CBS = {r["alternasiya − eyni əl (ms)"]: r for r in rows("cost_b_scenarios.csv")}
_cbv = lambda d: [float(CBS[d][f"PÜŞUD − QÜERTY+6, {c} (ms)"]) for c in CORP]  # noqa: E731
need("B ssenariləri: indiki fərq", f"in cost B as transcribed it is {f(-float(CBS['-20.0']['indiki alternasiya − eyni əl (ms)']), 1)} ms faster", "md")
need("B ssenariləri: üstünlük", f"With an alternation benefit of 20 ms or 5 ms, QWERTY+6 stays ahead of PÜŞUD by {f(min(_cbv('-20.0')), 2)}–{f(max(_cbv('-20.0')), 2)} ms "
     f"and {f(min(_cbv('-5.0')), 2)}–{f(max(_cbv('-5.0')), 2)} ms", "md")
need("B ssenariləri: yavaş", f"With the slow typists' penalty of 20 ms or 28 ms, PÜŞUD is ahead by {f(-max(_cbv('20.0')), 2)}–{f(-min(_cbv('20.0')), 2)} ms "
     f"and {f(-max(_cbv('28.0')), 2)}–{f(-min(_cbv('28.0')), 2)} ms", "md")
_be = next(r for r in rows("cost_b_scenarios.csv") if r["ssenari"].startswith("bərabərləşmə"))
_bp = {c: float(_be[f"PÜŞUD − QÜERTY+6, {c} (ms)"]) for c in CORP}
_bs = [float(_be[f"eyni əl +6 − QÜERTY+6, {c} (ms)"]) for c in CORP]
need("B bərabərləşmə (md)", f"PÜŞUD and QWERTY+6 tie when alternation is {f(_bp['kitab'], 1)} ms slower than one-hand typing on books, "
     f"{f(_bp['vikipediya'], 1)} ms slower on Wikipedia, and {f(-_bp['şərh'], 1)} ms faster on comments", "md")
fact("B: 'ən azı ~2 ms qənaət' şərti bütün korpuslarda kifayətdir (bərabərləşmə ≥ −2 ms)", min(_bp.values()) >= -2 and _bp["şərh"] < 0)
need("B şərti (annotasiya)", "and under cost B only if hand alternation saves at least about 2 ms per bigram", "md")
_s20 = [float(CBS["-20.0"][f"eyni əl +6 − QÜERTY+6, {c} (ms)"]) for c in CORP]
_s5 = [float(CBS["-5.0"][f"eyni əl +6 − QÜERTY+6, {c} (ms)"]) for c in CORP]
_sp = [float(r[f"eyni əl +6 − PÜŞUD, {c} (ms)"]) for r in rows("cost_b_scenarios.csv") if not r["ssenari"].startswith("bərabərləşmə") for c in CORP]
need("B: eyni əl +6 ssenariləri", f"with an alternation benefit of 20 ms QWERTY+6 is ahead of it by {f(min(_s20), 2)}–{f(max(_s20), 2)} ms, but with 5 ms "
     f"same-hand +6 is ahead by {f(-max(_s5), 2)}–{f(-min(_s5), 2)} ms, and the two tie at a benefit of {f(-max(_bs), 1)}–{f(-min(_bs), 1)} ms. "
     f"Same-hand +6 stays ahead of PÜŞUD in every scenario (by {f(-max(_sp), 2)}–{f(-min(_sp), 2)} ms)", "md")
fact("B: eyni əl +6 bütün ssenarilərdə PÜŞUD-dan yaxşıdır", all(x < 0 for x in _sp))
fact("B ssenariləri: üstünlükdə QÜERTY+6, geriləmədə PÜŞUD öndədir (hər korpus)",
     all(x > 0 for x in _cbv("-20.0") + _cbv("-5.0")) and all(x < 0 for x in _cbv("20.0") + _cbv("28.0")))

USQ = rows("us_qwerty.csv")[0]
fact("ABŞ QWERTY: 25 ortaq hərf eyni yerdədir, W-də ü", USQ["ABŞ QWERTY ilə ortaq hərf"] == USQ["eyni yerdə"] == "25" and USQ["W düyməsində"] == "ü")
need("ABŞ QWERTY (md)", f"The {USQ['eyni yerdə']} letters that the Azerbaijani alphabet shares with English keep their US QWERTY positions on the base layer "
     f"of QWERTY-Az; the remaining letter key, W, carries {USQ['W düyməsində']}", "md")
absent("Köhnə iddia: bütün latın hərfləri yerindədir", "keeps every Latin letter of US QWERTY in place", "md")

# ---------------------------------------------------------------- 40. Yeddinci panel (revision_checks.py)
_SC = [("transkripsiya olunmuş B", "As transcribed (−33.8 ms)"), ("sürətli / təlimli / təlimsiz: 20 ms üstünlük", "Alternation 20 ms faster"),
       ("sürətli / təlimli / təlimsiz: 5 ms üstünlük", "Alternation 5 ms faster"), ("fərq yoxdur", "No difference"),
       ("yavaş: 20 ms geriləmə", "Alternation 20 ms slower"), ("yavaş: 28 ms geriləmə", "Alternation 28 ms slower")]
BSL = {(r["ssenari"], r["korpus"]): r for r in rows("cost_b_scenarios_layouts.csv")}
for _s, _lab in _SC:
    table("Cədvəl 8 (B ssenariləri)", "md", "**Table 8.**", _lab,
          [f(BSL[(_s, "kitab")][f"{k} (ms)"], 2) for k in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+3", "QÜERTY+6", "Eyni əl +6")])
fact("B ssenariləri (mütləq): transkripsiya olunmuş sətir measured_cost ilə eynidir",
     f(BSL[(_SC[0][0], "kitab")]["QÜERTY+6 (ms)"], 1) == f(ms("kitab", "QÜERTY+6"), 1))
_bl = lambda s_, c, k: float(BSL[(s_, c)][f"{k} (ms)"])  # noqa: E731
_gain = {s_: _bl(s_, "kitab", "QÜERTY-Az") - _bl(s_, "kitab", "QÜERTY+6") for s_, _ in _SC}
need("B: QÜERTY-Az üzərində qazanc", f"falls from {f(_gain[_SC[0][0]], 1)} ms as transcribed to {f(_gain[_SC[2][0]], 1)} ms with a 5 ms alternation benefit and "
     f"{f(_gain[_SC[4][0]], 1)} ms with a 20 ms penalty", "md")
_q5 = [_bl(_SC[2][0], c, "QÜERTY+3") - _bl(_SC[2][0], c, "QÜERTY+6") for c in CORP]
_q0 = [_bl(_SC[3][0], c, "QÜERTY+3") - _bl(_SC[3][0], c, "QÜERTY+6") for c in CORP]
need("QÜERTY+3: 5 ms", f"with a 5 ms benefit QWERTY+3 is within {f(max(abs(x) for x in _q5), 2)} ms of QWERTY+6 on every corpus, and with no benefit it is ahead on every corpus", "md")
fact("QÜERTY+3: fayda olmayanda hər korpusda QÜERTY+6-dan yaxşı", all(x < 0 for x in _q0))
fact("QÜERTY+3: A, B, xam C, standart C-də PÜŞUD-dan yaxşı (hər korpus)", all(
    float(CAND[(c, "QÜERTY+3")][k]) < float(CAND[(c, "PÜŞUD")][k]) for c in CORP for k in ("xərc A", "xərc B (ms)", "C xam (ms)", "C standartlaşdırılmış (ms)")))
fact("QÜERTY+3: xam C-də hər korpusda QÜERTY+6-dan yaxşı", all(float(CAND[(c, "QÜERTY+3")]["C xam (ms)"]) < float(CAND[(c, "QÜERTY+6")]["C xam (ms)"]) for c in CORP))
need("QÜERTY+3: R və SFB", f"QWERTY+3 moves 6 letters carrying {f(CAND[('kitab', 'QÜERTY+3')]['R %'], 2)}% of keystrokes", "md")

CFL = {(r["korpus"], r["variant"]): r for r in rows("cost_c_countfill.csv")}
_cg = lambda c, v, k: float(CFL[(c, v)][f"{k} (ms)"])  # noqa: E731
_own, _flo = "tezliyə uyğun, öz n", "tezliyə uyğun, n ≥ N_MIN"
_rg = lambda v: f"{f(min(v), 2)}–{f(max(v), 2)}"  # noqa: E731
_dpo = [_cg(c, _own, "QÜERTY+6") - _cg(c, _own, "PÜŞUD") for c in CORP]
_dpf = [_cg(c, _flo, "QÜERTY+6") - _cg(c, _flo, "PÜŞUD") for c in CORP]
_dao = [_cg(c, _own, "QÜERTY+6") - _cg(c, _own, "QÜERTY-Az") for c in CORP]
_daf = [_cg(c, _flo, "QÜERTY+6") - _cg(c, _flo, "QÜERTY-Az") for c in CORP]
fact("C tezliyə uyğun doldurma: QÜERTY+6 hər korpusda PÜŞUD və QÜERTY-Az-dan geri", min(_dpo + _dpf + _dao + _daf) > 0)
fact("C tezliyə uyğun doldurma: xam C (indiki) cost_c.csv ilə eynidir",
     all(f(_cg(c, "xam C (indiki)", "QÜERTY+6"), 2) == f(float(CC[(c, "QÜERTY+6")][CRAW]), 2) for c in CORP))
need("C tezliyə uyğun doldurma (md)", f"QWERTY+6 is behind PÜŞUD on every corpus (by {_rg(_dpo)} ms with each cell's own count, {_rg(_dpf)} ms with counts of at least 100) "
     f"and also behind QWERTY-Az ({_rg(_dao)} and {_rg(_daf)} ms)", "md")
fact("C tezliyə uyğun doldurma: optimallar hər doldurmada ən yaxşıdır", all(
    _cg(c, v, "Optimal") < min(_cg(c, v, k) for k in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+3", "QÜERTY+6", "Eyni əl +6")) for c in CORP for v in (_own, _flo)))
fact("QÜERTY+3 tezliyə uyğun doldurmada yalnız kitabda PÜŞUD-dan geri", all(
    (_cg(c, v, "QÜERTY+3") > _cg(c, v, "PÜŞUD")) == (c == "kitab") for c in CORP for v in (_own, _flo)))

_st = lambda n: ERG[("kitab", n)]["uzanma düymələri ([ ] ') %"]  # noqa: E731
need("Uzanma düymələri", f"carry {_st('QÜERTY-Az')}% of keystrokes in QWERTY-Az, almost all of it ə, against {_st('QÜERTY+6')}% in QWERTY+6 and {_st('PÜŞUD')}% in PÜŞUD", "md")
need("Roll-lar", f"inward rolls fall from {LMX[('kitab', 'QÜERTY-Az')]['içəri bigram rolu %']}% to {LMX[('kitab', 'QÜERTY+6')]['içəri bigram rolu %']}% and outward rolls from "
     f"{LMX[('kitab', 'QÜERTY-Az')]['çölə bigram rolu %']}% to {LMX[('kitab', 'QÜERTY+6')]['çölə bigram rolu %']}%", "md")
KB6 = {(r["korpus"], r["düzülüş"]): r for r in rows("kswap_best6.csv")}
_b6a = {c: 100 * (float(KB6[(c, "QÜERTY+6 (acgöz A)")]["xərc A"]) / float(KB6[(c, "ən yaxşı 6 (A)")]["xərc A"]) - 1) for c in CORP}
_b6b = [float(KB6[(c, "QÜERTY+6 (acgöz A)")]["xərc B (ms)"]) - float(KB6[(c, "ən yaxşı 6 (A)")]["xərc B (ms)"]) for c in ("şərh", "vikipediya")]
need("Ən yaxşı 6: test korpusları", f"is about 1% on books but {f(_b6a['şərh'], 1)}% (comments) and {f(_b6a['vikipediya'], 1)}% (Wikipedia) on the held-out corpora", "md")
need("Ən yaxşı 6: B test korpusları", f"the best six-swap layout is {_rg(_b6b)} ms better on the held-out corpora", "md")
fact("Ən yaxşı 6: kitabda A itkisi ~1%", round(_b6a["kitab"]) == 1)
KS = {(r["model"], r["k"]): r["ILS ən yaxşıya çatan iş"] for r in rows("kswap_optimal.csv")}
_hits = [int(KS[(m, str(k))].split("/")[0]) for m in ("A", "B") for k in (10, 11, 12)]
need("ILS vuruşları k ≥ 10", f"for *k* ≥ 10 the best layout was reached in only {min(_hits)}–{max(_hits)} of 16 runs", "md")
_sv = lambda a, b: 100 * (a - b) / a  # noqa: E731
need("QÜERTY-Az üzərində qənaət", f"QWERTY+6 lowers cost A by {f(_sv(LONG[('kitab', 'QÜERTY-Az', 'Xərc (aşağı=yaxşı)')], LONG[('kitab', 'QÜERTY+6', 'Xərc (aşağı=yaxşı)')]), 1)}%, "
     f"cost B by {f(_sv(_bl(_SC[0][0], 'kitab', 'QÜERTY-Az'), _bl(_SC[0][0], 'kitab', 'QÜERTY+6')), 1)}% as transcribed and "
     f"{f(_sv(_bl(_SC[2][0], 'kitab', 'QÜERTY-Az'), _bl(_SC[2][0], 'kitab', 'QÜERTY+6')), 1)}% with a 5 ms alternation benefit, frequency-standardised C by "
     f"{f(_sv(float(CC[('kitab', 'QÜERTY-Az')][ADJ]), float(CC[('kitab', 'QÜERTY+6')][ADJ])), 1)}% and raw C by "
     f"{f(_sv(float(CC[('kitab', 'QÜERTY-Az')][CRAW]), float(CC[('kitab', 'QÜERTY+6')][CRAW])), 1)}% with the frequency-neutral fill, but raw C rises by "
     f"{f(-_sv(_cg('kitab', _own, 'QÜERTY-Az'), _cg('kitab', _own, 'QÜERTY+6')), 1)}% with a frequency-consistent fill", "md")
need("Klaviş etiketləri (ABŞ)", f"15 of the {USQ['eyni yerdə']} letters shared with English stay correct", "md")
fact("Klaviş etiketləri: QÜERTY+6 25 ortaq hərfdən 10-nu köçürür", LMX[("kitab", "QÜERTY+6")]["ABŞ QWERTY ilə ziddiyyət: hərf sayı"] == "10")
absent("Köhnə iddia: xam C-də bərabərlik", "tied with raw timings", "md")
absent("Köhnə iddia: yükün yarısı", "account for about half", "md")

# ---- Highlights (Elsevier: 3–5 bənd, hər biri ≤ 85 simvol)
_hl = RAW["md"][RAW["md"].index("## Highlights"):RAW["md"].index("## Introduction")]
_hli = [ln[2:] for ln in _hl.splitlines() if ln.startswith("- ")]
fact("Highlights: 3–5 bənd, hər biri ≤ 85 simvol", 3 <= len(_hli) <= 5 and all(len(x) <= 85 for x in _hli), str([len(x) for x in _hli]))
need("Highlight 1", f"same-finger bigrams on QWERTY-Az from {f(LONG[('kitab', 'QÜERTY-Az', SFB)], 1)}% to {f(LONG[('kitab', 'QÜERTY+6', SFB)], 1)}%.", "md")
need("Highlight 3", f"nearly doubles same-finger bigrams, to {f(LONG[('kitab', 'PÜŞUD', SFB)], 1)}%.", "md")
need("Highlight 4", f"Random layouts with PÜŞUD's finger loads have a median of {f(_mp, 1)}% same-finger bigrams.", "md")
need("Highlight 2", "Lower modelled cost than PÜŞUD; under cost B only if hand alternation saves ≥2 ms.", "md")
absent("Köhnə iddia: skipgram cəzası yoxdur", "no measurable penalty", "md")
absent("Köhnə iddia: B ölçülmüş xərc", "measured digraph costs", "md")
need("C standartlaşdırılmış: kəşfiyyat", "which was added post hoc and is exploratory", "md")
need("C: hüceyrə səviyyəli CI", "These intervals resample cells, not typists", "md")
absent("Köhnə iddia: 11% alt hədd (floor)", "floor", "md")
absent("Köhnə iddia: təklif", "as the proposal", "md")
need("Heuristik nəticə, sübut olunmuş sərhəd deyil", "are best-found heuristic results, not proven lower bounds", "md")
need("Highlight 5", f"The 12 moved letters carry {f(MV[('kitab', 'QÜERTY+6')], 0)}% of keystrokes; relearning costs are unmeasured.", "md")
_abs = RAW["md"][RAW["md"].index("## Abstract") + 11:RAW["md"].index("**Keywords")]
fact("Annotasiya ≤ 250 söz", len(_abs.split()) <= 250, str(len(_abs.split())))

# ---- Jurnal versiyası (IJIE, Elsevier) draft.md-nin cari halından yığılıbmı (paper/ijie/build_ijie.py)
import hashlib  # noqa: E402
_ms = os.path.join(ROOT, "paper", "ijie", "manuscript.tex")
_h = hashlib.sha256(RAW["md"].encode("utf-8")).hexdigest()[:16]
fact("IJIE manuscript.tex draft.md-nin cari halındandır (python paper/ijie/build_ijie.py)",
     os.path.exists(_ms) and f"sha256 {_h}" in open(_ms, encoding="utf-8").readline())

# ---------------------------------------------------------------- hesabat
sys.stdout.reconfigure(encoding="utf-8")
bad = [r for r in RESULTS if not r[0]]
for ok, d, label, info in RESULTS:
    if not ok:
        print(f"XƏTA [{d}] {label}: {info}")
print(f"\nYoxlama: {len(RESULTS)}, uğurlu: {len(RESULTS) - len(bad)}, xəta: {len(bad)}")
sys.exit(1 if bad else 0)
