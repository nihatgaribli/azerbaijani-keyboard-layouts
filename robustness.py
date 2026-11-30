#!/usr/bin/env python3
"""Xərc modellərinin qeyri-müəyyənliyinə qarşı sıralamanın dayanıqlığı və iki modelin uyğunluğu.

1. Model B (İşeri–Ekşioğlu Table 6): məqalədə xanaların standart sapması verilmir, ona görə hər
   simmetrik xana müstəqil log-normal səs-küylə vurulur: T'[i,j] = T[i,j]·exp(σ·z), z ~ N(0,1).
   σ ∈ SIGMA_B, hər σ üçün N_DRAW təkrar, 3 korpus.
2. Model A: əl ilə seçilmiş baza səy b(p) hər düymə üçün additiv səs-küylə dəyişdirilir:
   b'(p) = max(0, b(p) + σ·z); cəzalar standartdır. σ ∈ SIGMA_A.
   Hər təkrarda 4 düzülüşün sıralaması yoxlanılır: tam sıralama gözlənilən kimidir və
   QÜERTY+6 < PÜŞUD-dur (optimumlar yenidən axtarılmır).
3. Uyğunluq: kitab korpusunda C_A ilə C_B arasında Spearman korrelyasiyası, üç düzülüş dəsti üzərində:
   QÜERTY-Az-dan bütün 496 tək dəyişmə; QÜERTY-Az-dan 6 təsadüfi dəyişmə (N_LAY); tam təsadüfi
   permutasiyalar (N_LAY).
4. Yerini dəyişən hərflərin basma payı (QÜERTY-Az-a nisbətən), hər düzülüş və korpus üçün.

İstifadə: python robustness.py
Nəticə: results/robustness.csv, results/cost_agreement.csv, results/moved_letters.csv
"""
import csv
import os
import sys

import numpy as np
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS  # noqa: E402
from kbd_eval import QUERTY_AZ, load_stats  # noqa: E402
from sa_measured import NL, bigram_matrix, cost, key_matrix, to_perm  # noqa: E402
from sa_model import model_terms  # noqa: E402

SEED = 42
N_DRAW = 1000
SIGMA_B = [0.05, 0.10, 0.20]
SIGMA_A = [0.25, 0.5, 1.0]
N_LAY = 2000
ORDER_B = ["Optimal", "QÜERTY+6", "PÜŞUD", "QÜERTY-Az"]   # gözlənilən sıralama (hər iki modeldə)


def ranking_ok(costs):
    return sorted(costs, key=costs.get) == ORDER_B


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(SEED)
    perms = {n: to_perm(lay) for n, lay in LAYOUTS.items()}
    D = key_matrix()
    iu = np.triu_indices(NL)
    rows, moved_rows = [], []
    stats = {}
    for corpus, fname in CORPORA.items():
        uni, bi = load_stats(os.path.join(DATA, fname))
        stats[corpus] = (uni, bi)
        F = bigram_matrix(bi)
        u, base, P = model_terms(uni)

        # 1. Model B səs-küyü
        assert ranking_ok({n: cost(p, F, D) for n, p in perms.items()})
        for s in SIGMA_B:
            ok = q6 = 0
            gaps = []
            for _ in range(N_DRAW):
                Z = np.zeros((NL, NL))
                Z[iu] = rng.standard_normal(len(iu[0]))
                Z = np.triu(Z) + np.triu(Z, 1).T
                Dn = D * np.exp(s * Z)
                c = {n: cost(p, F, Dn) for n, p in perms.items()}
                ok += ranking_ok(c)
                q6 += c["QÜERTY+6"] < c["PÜŞUD"]
                gaps.append(c["PÜŞUD"] - c["QÜERTY+6"])
            rows.append({"korpus": corpus, "model": "B (Table 6 × log-normal)", "σ": s, "təkrar": N_DRAW,
                         "tam sıralama %": round(100 * ok / N_DRAW, 1),
                         "QÜERTY+6 < PÜŞUD %": round(100 * q6 / N_DRAW, 1),
                         "PÜŞUD − QÜERTY+6 min": round(min(gaps), 3),
                         "PÜŞUD − QÜERTY+6 median": round(float(np.median(gaps)), 3)})

        # 2. Model A baza səy səs-küyü
        def cost_a(p, b):
            return float(u @ b[p] + (F * P[np.ix_(p, p)]).sum())
        assert ranking_ok({n: cost_a(p, base) for n, p in perms.items()})
        for s in SIGMA_A:
            ok = q6 = 0
            gaps = []
            for _ in range(N_DRAW):
                bn = np.maximum(0.0, base + s * rng.standard_normal(len(base)))
                c = {n: cost_a(p, bn) for n, p in perms.items()}
                ok += ranking_ok(c)
                q6 += c["QÜERTY+6"] < c["PÜŞUD"]
                gaps.append(c["PÜŞUD"] - c["QÜERTY+6"])
            rows.append({"korpus": corpus, "model": "A (baza səy + normal)", "σ": s, "təkrar": N_DRAW,
                         "tam sıralama %": round(100 * ok / N_DRAW, 1),
                         "QÜERTY+6 < PÜŞUD %": round(100 * q6 / N_DRAW, 1),
                         "PÜŞUD − QÜERTY+6 min": round(min(gaps), 4),
                         "PÜŞUD − QÜERTY+6 median": round(float(np.median(gaps)), 4)})

        # 4. yerini dəyişən hərflərin basma payı
        U = sum(uni.values())
        for n, lay in LAYOUTS.items():
            mv = sorted(ch for ch in lay if lay[ch] != QUERTY_AZ[ch])
            moved_rows.append({"korpus": corpus, "düzülüş": n, "yerini dəyişən hərf": len(mv),
                               "hərflər": "".join(mv),
                               "basmaların %-i": round(100 * sum(uni[ch] for ch in mv) / U, 2)})

    for r in rows:
        print(f"{r['korpus']:10} {r['model']:26} σ={r['σ']:<5} tam sıralama {r['tam sıralama %']:5.1f}%  "
              f"QÜERTY+6<PÜŞUD {r['QÜERTY+6 < PÜŞUD %']:5.1f}%  fərq min {r['PÜŞUD − QÜERTY+6 min']}")
    for r in moved_rows:
        print(f"{r['korpus']:10} {r['düzülüş']:10} yerini dəyişən {r['yerini dəyişən hərf']:2}  "
              f"basmaların {r['basmaların %-i']:.2f}%")

    # 3. iki modelin uyğunluğu (kitab)
    uni, bi = stats["kitab"]
    F = bigram_matrix(bi)
    u, base, P = model_terms(uni)
    q0 = to_perm(QUERTY_AZ)

    def swap_letters(p, a, b):
        p = p.copy()
        p[a], p[b] = p[b], p[a]
        return p
    sets = {"1 dəyişmə (hamısı)": [swap_letters(q0, a, b) for a in range(NL) for b in range(a + 1, NL)]}
    six = []
    for _ in range(N_LAY):
        p = q0.copy()
        for _ in range(6):
            a, b = rng.choice(NL, 2, replace=False)
            p = swap_letters(p, a, b)
        six.append(p)
    sets["6 təsadüfi dəyişmə"] = six
    sets["təsadüfi permutasiya"] = [rng.permutation(NL) for _ in range(N_LAY)]
    agree = []
    for name, ps in sets.items():
        ca = [float(u @ base[p] + (F * P[np.ix_(p, p)]).sum()) for p in ps]
        cb = [cost(p, F, D) for p in ps]
        rho = spearmanr(ca, cb).statistic
        agree.append({"dəst": name, "düzülüş sayı": len(ps), "Spearman ρ (C_A, C_B)": round(float(rho), 3)})
        print(f"Uyğunluq (kitab) {name:22} n={len(ps):5}  Spearman ρ = {rho:.3f}")

    for fname, data in [("robustness.csv", rows), ("cost_agreement.csv", agree), ("moved_letters.csv", moved_rows)]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("Yazıldı: results/robustness.csv, cost_agreement.csv, moved_letters.csv")


if __name__ == "__main__":
    main()
