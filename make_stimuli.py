#!/usr/bin/env python3
"""İstifadəçi testi üçün yazı stimulları (cümlə setləri), təkrarlana bilən seçim.

Mənbə: data/wiki.txt (CC BY-SA 4.0). Cümlələr kiçik hərflə, durğu işarəsiz verilir
(MacKenzie & Soukoreff 2003 frazalar setinin üslubu). Azərbaycan kiçiltməsi: İ→i, I→ı.
Süzgəc: 40–90 simvol, 6–14 söz; rəqəm, mötərizə, dırnaq və ya əlifbadan kənar hərf olmamalı.
Rum rəqəmi olan cümlələr atılır (məs. "V əsrdən" → "v əsrdən" olardı).
Məzmun süzgəci (screen): cümlə ortasında böyük hərfli söz (xüsusi ad), türkcə xidməti sözlər,
həssas mövzular (söz kökləri siyahısı), kitab korpusunda < VOCAB_MIN dəfə rast gələn söz — rədd.
Hər set (N_SETS × SET_SIZE, kəsişməyən) N_CAND təsadüfi namizəd arasından seçilir; meyar:
  JS(set bigramları, kitab korpusu) + SFB_W · (|ΔSFB QÜERTY-Az| + |ΔSFB QÜERTY+6|)  [faiz bəndi]
ΔSFB — kitab korpusundakı dəyərdən fərq (7.76% / 4.17%); setlər arası çətinlik bərabər olsun deyə.
SEED sabitdir.

DİQQƏT: cümlələr avtomatik seçilib; testdən əvvəl insan gözü ilə yoxlanmalıdır
(xüsusi adlar, həssas mövzular).

İstifadə: python make_stimuli.py
Nəticə: docs/stimuli/stimuli.csv, docs/stimuli/sets_summary.csv, docs/stimuli/practice.csv
"""
import csv
import os
import random
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import DATA, LAYOUTS  # noqa: E402
from kbd_eval import ALPHABET, finger, hand, load_stats  # noqa: E402

SEED = 2026
N_SETS = 7          # 0: QÜERTY baza, 1–5: QÜERTY+6 öyrənmə, 6: QÜERTY son test (interferensiya)
SET_SIZE = 15
N_PRACTICE = 400    # məşq hovuzu (sessiya 1–5: 15 dəq məşq; isinmə cümlələri)
N_CAND = 2000
SFB_W = 0.02        # 1 faiz bəndi SFB fərqi = 0.02 bit JS
ROMAN = re.compile(r"^[IVXLCDM]+$")
OUT = os.path.join(ROOT, "docs", "stimuli")
LETTERS = sorted(ALPHABET)
IDX = {ch: i for i, ch in enumerate(LETTERS)}
ALLOWED = ALPHABET | set("ABCÇDEƏFGĞHXIİJKQLMNOÖPRSŞTUÜVYZ") | set(" .,;:—–-")


def az_lower(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


# ---- Məzmun süzgəci (insan yoxlamasından əvvəl avtomatik ilkin süzgəc) -------------
STIM_BOOK = "stimuli_source_book.txt"   # data_prep.py: köhnə book.txt ilə bayt-bayt eyni (təkrarlar silinməmiş)
STIM_WIKI = "stimuli_source_wiki.txt"   # köhnə wiki.txt ilə bayt-bayt eyni
VOCAB_MIN = 3        # hər söz kitab korpusunda ən azı bu qədər rast gəlməlidir
# Həssas mövzular (söz başlanğıcları; "öl" kimi qısa köklər "ölkə"-ni tutmasın deyə dəqiq köklər)
SENSITIVE_STEMS = ("öldür", "ölüm", "ölmüş", "öldü", "ölən", "qətl", "qırğın", "müharib", "döyüş", "terror",
                   "soyqırım", "işğal", "silah", "bomba", "partlay", "intihar", "cinsi", "seks", "zorla", "təcavüz",
                   "həbs", "edam", "güllələ", "yaral", "qaçqın", "erməni", "islam", "xristian", "yəhudi",
                   "məscid", "kilsə", "peyğəmbər", "quran", "allah", "spirtli", "narkot", "fahişə", "ət yey")
SENSITIVE_WORDS = {"din", "dini", "dinin", "qan", "qanlı", "ölü", "meyit", "cəsəd", "faşist", "nasist"}
TURKISH_WORDS = {"ve", "ile", "için", "değil", "gibi", "çok"}


def book_vocab():
    from collections import Counter
    c = Counter()
    for line in open(os.path.join(DATA, STIM_BOOK), encoding="utf-8"):
        c.update(w for w in line.split() if all(ch in ALPHABET for ch in w))
    return {w for w, n in c.items() if n >= VOCAB_MIN}


def screen(sent_orig, s, vocab):
    """Rədd səbəbi və ya None. sent_orig — orijinal (böyük hərfli) cümlə, s — kiçildilmiş."""
    toks = sent_orig.split()
    if any(t[:1].isupper() for t in toks[1:]):
        return "xüsusi ad (cümlə ortasında böyük hərf)"
    words = s.split()
    if any(w in TURKISH_WORDS for w in words):
        return "türkcə söz"
    if any(w in SENSITIVE_WORDS or w.startswith(SENSITIVE_STEMS) for w in words):
        return "həssas mövzu"
    if any(w not in vocab for w in words):
        return f"lüğətdə yoxdur (kitab korpusunda < {VOCAB_MIN} dəfə)"
    return None


def candidates(report=None):
    vocab = book_vocab()
    seen, out = set(), []
    for line in open(os.path.join(DATA, STIM_WIKI), encoding="utf-8"):
        for sent in re.split(r"(?<=[.!?])\s+", line.strip()):
            if not sent or any(ch not in ALLOWED for ch in sent):
                continue
            if any(ROMAN.match(tok.strip(".,;:—–-")) for tok in sent.split()):
                continue
            s = re.sub(r"[.,;:—–-]", " ", az_lower(sent))
            s = " ".join(s.split())
            if 40 <= len(s) <= 90 and 6 <= len(s.split()) <= 14 and s not in seen:
                seen.add(s)
                why = screen(sent, s, vocab)
                if report is not None:
                    report[s] = why
                if why is None:
                    out.append(s)
    return out


def bigram_vec(sentences):
    v = np.zeros(len(LETTERS) ** 2)
    for s in sentences:
        for w in s.split():
            for a, b in zip(w, w[1:]):
                v[IDX[a] * len(LETTERS) + IDX[b]] += 1
    return v


def js(p, q):
    p, q = p / p.sum(), q / q.sum()
    m = (p + q) / 2

    def kl(x, y):
        nz = x > 0
        return float((x[nz] * np.log2(x[nz] / y[nz])).sum())
    return (kl(p, m) + kl(q, m)) / 2


def sfb_share(sentences, layout):
    n = sfb = 0
    for s in sentences:
        for w in s.split():
            for a, b in zip(w, w[1:]):
                n += 1
                pa, pb = layout[a], layout[b]
                sfb += a != b and hand(pa) == hand(pb) and finger(pa) == finger(pb)
    return 100 * sfb / n


def sfb_share_counts(bi, layout):
    tot = sum(bi.values())
    sfb = sum(n for (a, b), n in bi.items()
              if a != b and hand(layout[a]) == hand(layout[b]) and finger(layout[a]) == finger(layout[b]))
    return 100 * sfb / tot


def is_sfb(a, b, layout):
    pa, pb = layout[a], layout[b]
    return a != b and hand(pa) == hand(pb) and finger(pa) == finger(pb)


def bigram_classes(bi):
    """A: QÜERTY-Az-da SFB, QÜERTY+6-da yox (düzəlir); B: əksinə (pisləşir)."""
    q, q6 = LAYOUTS["QÜERTY-Az"], LAYOUTS["QÜERTY+6"]
    tot = sum(bi.values())
    rows = []
    for (a, b), n in bi.most_common():
        s0, s1 = is_sfb(a, b, q), is_sfb(a, b, q6)
        if s0 != s1:
            rows.append({"bigram": a + b, "sinif": "A (düzəlir)" if s0 else "B (pisləşir)",
                         "kitab payı %": round(100 * n / tot, 4)})
    return rows


def count_class(sentences, cls):
    pairs = {r["bigram"] for r in cls}
    return sum(a + b in pairs for s in sentences for w in s.split() for a, b in zip(w, w[1:]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    _, bi = load_stats(os.path.join(DATA, STIM_BOOK))       # seçim: təkrarlar silinməmiş mənbə (stimullar sabit qalır)
    _, bi_dedup = load_stats(os.path.join(DATA, "book.txt"))  # sinif payları: analiz korpusu (təkrarsız)
    ref = np.zeros(len(LETTERS) ** 2)
    for (a, b), n in bi.items():
        ref[IDX[a] * len(LETTERS) + IDX[b]] += n

    target = {n: sfb_share_counts(bi, LAYOUTS[n]) for n in ("QÜERTY-Az", "QÜERTY+6")}
    print("Hədəf SFB (kitab): " + ", ".join(f"{n} {v:.2f}%" for n, v in target.items()))
    cls = bigram_classes(bi_dedup)
    assert {r["bigram"] for r in cls} == {r["bigram"] for r in bigram_classes(bi)}, "sinif üzvlüyü dəyişməməlidir"
    A = [r for r in cls if r["sinif"].startswith("A")]
    B = [r for r in cls if r["sinif"].startswith("B")]
    print(f"Bigram sinifləri (kitab): A (düzəlir) {len(A)} bigram, cəmi {sum(r['kitab payı %'] for r in A):.2f}%; "
          f"B (pisləşir) {len(B)} bigram, cəmi {sum(r['kitab payı %'] for r in B):.2f}%")
    print("  A ən tez-tez: " + ", ".join(f"{r['bigram']} {r['kitab payı %']:.2f}" for r in A[:10]))
    print("  B ən tez-tez: " + ", ".join(f"{r['bigram']} {r['kitab payı %']:.2f}" for r in B[:10]))

    report = {}
    pool = candidates(report)
    from collections import Counter
    reasons = Counter(v for v in report.values() if v)
    print(f"Forma süzgəcindən keçən: {len(report):,}; məzmun süzgəcindən keçən (namizəd): {len(pool):,}")
    for r, n in reasons.most_common():
        print(f"  rədd — {r}: {n:,}")
    rnd = random.Random(SEED)
    used, sets, rows, summary = set(), [], [], []
    for k in range(N_SETS):
        free = [s for s in pool if s not in used]
        best = None
        for _ in range(N_CAND):
            cand = rnd.sample(free, SET_SIZE)
            d = js(bigram_vec(cand), ref)
            score = d + SFB_W * sum(abs(sfb_share(cand, LAYOUTS[n]) - target[n]) for n in target)
            if best is None or score < best[0]:
                best = (score, cand, d)
        _, chosen, d = best
        used.update(chosen)
        sets.append(chosen)
        info = {"set": k, "cümlə": len(chosen), "simvol": sum(len(s) for s in chosen),
                "JS (bigram, bit)": round(d, 4),
                "SFB % QÜERTY-Az": round(sfb_share(chosen, LAYOUTS["QÜERTY-Az"]), 2),
                "SFB % QÜERTY+6": round(sfb_share(chosen, LAYOUTS["QÜERTY+6"]), 2),
                "A bigram sayı": count_class(chosen, A), "B bigram sayı": count_class(chosen, B)}
        summary.append(info)
        print("  " + ",  ".join(f"{a} {b}" for a, b in info.items()))
        rows += [{"set": k, "nömrə": i + 1, "cümlə": s} for i, s in enumerate(chosen)]

    # Məşq hovuzu: setlərdən sonra eyni RNG ilə (setlər dəyişmir), setlərlə kəsişmir
    practice = rnd.sample([s for s in pool if s not in used], N_PRACTICE)
    print(f"Məşq hovuzu: {len(practice)} cümlə")

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "practice.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nömrə", "cümlə"])
        w.writerows(enumerate(practice, start=1))
    with open(os.path.join(OUT, "stimuli.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["set", "nömrə", "cümlə"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "sets_summary.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    with open(os.path.join(ROOT, "results", "bigram_classes.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cls[0]))
        w.writeheader()
        w.writerows(cls)
    print(f"Yazıldı: {os.path.relpath(OUT, ROOT)}/stimuli.csv, sets_summary.csv, results/bigram_classes.csv")


if __name__ == "__main__":
    main()
