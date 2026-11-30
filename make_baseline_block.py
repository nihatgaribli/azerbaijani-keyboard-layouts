#!/usr/bin/env python3
"""Sessiya 0 üçün sabit baza bloku (altıncı rəy): 25 cümlə, QÜERTY-Az, test setindən sonra, iki hissə arasında fasilə.

Məqsəd: H1-in sessiya 0 məlumatını (set 0 + blok) sessiya 5 məlumatına (set 5 + məşqin ilk 25 cümləsi)
A və M bigram tipləri baxımından yaxınlaşdırmaq. Tərkib fərqi Δ-ya qarışmasın (power_sim.stimulus_sampling).

Qaydalar:
  * namizədlər make_stimuli.candidates() hovuzundandır; test setləri və bütün məşq/isinmə cümlələri xaric;
  * sessiya 5 cümlələri ilə 4 və daha çox hərfli ortaq sözü olan cümlə götürülmür (eyni bigramlar, fərqli sözlər;
    mətnə tanışlıq sessiya 5-i sürətləndirməsin);
  * məqsəd funksiyası: JS(A tipləri) + JS(M tipləri), sessiya 0 məlumatı ilə sessiya 5 məlumatı arasında (bit);
  * EXCLUDE: insan gözü ilə atılan cümlələr;
  * axtarış: acgöz başlanğıc + təsadüfi dəyişmə ilə lokal axtarış (SEED); sıra sabit seed ilə qarışdırılır.
Müqayisə üçün eyni hovuzdan 1000 təsadüfi blokun JS paylanması da verilir.

Nəticə: docs/stimuli/baseline_block.csv (hissə, nömrə, cümlə), results/baseline_block_summary.csv
"""
import csv
import os
import random
import sys
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analyze_study import PRACTICE_K, bigram_classes  # noqa: E402
from make_stimuli import candidates  # noqa: E402
from make_typing_test import build_config  # noqa: E402

SEED = 2026
BLOCK_N = 25
PARTS = (13, 12)          # fasilədən əvvəl / sonra
MIN_SHARED = 4            # bu uzunluqda və daha uzun ortaq söz qadağandır
ITERS = 20_000
# İnsan gözü ilə atılan cümlələr (qrammatik səhv və ya anlaşılmaz). Müəllif oxuyandan sonra buraya əlavə edib skripti yenidən işə salır.
EXCLUDE = {
    "ceyms yüksək müşahidə qabiliyyətin malik idi",
    "qadını yenidən öz arvadı qərar verməsini bildirən bir söz desin",
    "duş əsnasında bitkilər suyun içində qala bilər",
}
WPM_REF = 25              # daxil olma şərtinin alt həddi: yazı vaxtının yuxarı qiyməti
OUT = os.path.join(ROOT, "docs", "stimuli", "baseline_block.csv")
SUMMARY = os.path.join(ROOT, "results", "baseline_block_summary.csv")


def class_counts(texts, cls):
    a, m = Counter(), Counter()
    for t in texts:
        for w in t.split():
            for x, y in zip(w, w[1:]):
                c = cls(x + y)
                if c == "A":
                    a[x + y] += 1
                elif c == "M":
                    m[x + y] += 1
    return a, m


def js(p, q):
    keys = sorted(set(p) | set(q))
    P = np.array([p.get(k, 0) for k in keys], float)
    Q = np.array([q.get(k, 0) for k in keys], float)
    P, Q = P / P.sum(), Q / Q.sum()
    M = (P + Q) / 2

    def kl(X):
        nz = X > 0
        return float((X[nz] * np.log2(X[nz] / M[nz])).sum())
    return (kl(P) + kl(Q)) / 2


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = build_config(baseline=False)
    cls = bigram_classes()
    s0 = cfg["sets"][cfg["sessions"][0]["set"]]
    s5 = cfg["sets"][cfg["sessions"][5]["set"]] + [cfg["practice"][i] for i in cfg["sessions"][5]["practiceOrder"][:PRACTICE_K]]
    used = {t for v in cfg["sets"].values() for t in v} | set(cfg["practice"])
    w5 = {w for t in s5 for w in t.split() if len(w) >= MIN_SHARED}
    pool_all = [s for s in candidates() if s not in used]
    pool = [s for s in pool_all if not any(w in w5 for w in s.split()) and s not in EXCLUDE]
    a5, m5 = class_counts(s5, cls)
    a0, m0 = class_counts(s0, cls)
    cc = {s: class_counts([s], cls) for s in pool_all}

    def score(block):
        a, m = a0.copy(), m0.copy()
        for s in block:
            a.update(cc[s][0])
            m.update(cc[s][1])
        return js(a, a5) + js(m, m5), a, m
    rnd = random.Random(SEED)
    block = []
    for _ in range(BLOCK_N):               # acgöz başlanğıc
        block.append(min((s for s in pool if s not in block), key=lambda s: score(block + [s])[0]))
    best = score(block)[0]
    rest = [s for s in pool if s not in block]
    for _ in range(ITERS):                 # lokal axtarış: bir cümləni dəyiş
        i, j = rnd.randrange(BLOCK_N), rnd.randrange(len(rest))
        cand = block[:i] + [rest[j]] + block[i + 1:]
        sc = score(cand)[0]
        if sc < best:
            rest[j], block[i] = block[i], rest[j]
            best = sc
    # Hissələr (13 + 12) arasında tərkib fərqi minimal olsun: yorğunluq yoxlaması (hissə 2 − hissə 1) tərkiblə qarışmasın
    def halves(bl):
        h1, h2 = class_counts(bl[:PARTS[0]], cls), class_counts(bl[PARTS[0]:], cls)
        return js(h1[0], h2[0]) + js(h1[1], h2[1])
    rnd.shuffle(block)
    half_rand = halves(block)
    for _ in range(ITERS):
        i, j = rnd.randrange(PARTS[0]), PARTS[0] + rnd.randrange(PARTS[1])
        cand = block[:]
        cand[i], cand[j] = cand[j], cand[i]
        if halves(cand) < halves(block):
            block = cand
    first, second = block[:PARTS[0]], block[PARTS[0]:]
    rnd.shuffle(first)
    rnd.shuffle(second)
    block = first + second
    sc, a, m = score(block)
    rnd_scores = [score(rnd.sample(pool_all, BLOCK_N))[0] for _ in range(1000)]
    chars = lambda texts: sum(len(t) for t in texts)  # noqa: E731
    row = {"blok cümlə": BLOCK_N, "hissələr": "+".join(map(str, PARTS)), "hovuz (cəmi)": len(pool_all),
           f"hovuz (sessiya 5 ilə ≥{MIN_SHARED} hərfli ortaq sözsüz)": len(pool),
           "JS(A)+JS(M), yalnız set 0 (bit)": round(js(a0, a5) + js(m0, m5), 4),
           "JS(A)+JS(M), set 0 + seçilmiş blok (bit)": round(sc, 4),
           "JS(A)+JS(M), set 0 + təsadüfi blok: median (bit)": round(float(np.median(rnd_scores)), 4),
           "təsadüfi blok: 2,5%": round(float(np.percentile(rnd_scores, 2.5)), 4),
           "JS(A)+JS(M), hissə 1 ilə hissə 2 (bit)": round(halves(block), 4),
           "JS(A)+JS(M), hissələr, ilk qarışdırma (bit)": round(half_rand, 4),
           "A token, hissə 1 / hissə 2": "{} / {}".format(sum(class_counts(block[:PARTS[0]], cls)[0].values()), sum(class_counts(block[PARTS[0]:], cls)[0].values())),
           "A token, sessiya 0 (set 0 / + blok)": f"{sum(a0.values())} / {sum(a.values())}",
           "A token, sessiya 5 (set 5 + məşq)": sum(a5.values()),
           "M token, sessiya 0 (set 0 / + blok)": f"{sum(m0.values())} / {sum(m.values())}",
           "M token, sessiya 5 (set 5 + məşq)": sum(m5.values()),
           "A tipi, sessiya 5-dəkilərdən sessiya 0-da olan %": round(100 * sum(v for k, v in a5.items() if k in a) / sum(a5.values()), 1),
           f"yazı vaxtı {WPM_REF} WPM ilə: test (dəq)": round(chars(s0) / 5 / WPM_REF, 1),
           f"yazı vaxtı {WPM_REF} WPM ilə: blok (dəq)": round(chars(block) / 5 / WPM_REF, 1)}
    for k, v in row.items():
        print(f"  {k}: {v}")
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hissə", "nömrə", "cümlə"])
        for i, s in enumerate(block):
            w.writerow([1 if i < PARTS[0] else 2, i + 1, s])
    with open(SUMMARY, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        w.writeheader()
        w.writerow(row)
    print(f"Yazıldı: {os.path.relpath(OUT, ROOT)}, {os.path.relpath(SUMMARY, ROOT)}")


if __name__ == "__main__":
    main()
