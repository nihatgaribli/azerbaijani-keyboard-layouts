#!/usr/bin/env python3
"""Öyrənmə yükü və qazanc: "nə qədər dəyişiklik, nə qədər qazanc".

QÜERTY-Az-a nisbətən hər düzülüş üçün yerini dəyişən hərflərin basma payı hesablanır və bu pay
yeni yerin növünə görə bölünür:
  * eyni barmaq — hərf köhnə barmağında qalır (yalnız sıra və ya sütun dəyişir);
  * eyni əl, başqa barmaq;
  * o biri əl.
Bundan başqa, yerdəyişmənin orta məsafəsi (düymə eni ilə, ANSI pilləli sıralar; yalnız yerini
dəyişən basmalar üzrə orta) verilir.

Seriyalar:
  * "acgöz"          — QÜERTY-Az + k acgöz dəyişmə (k = 0…12, ardıcıllıq results/kcurve.csv-dən);
                       k = 6 → QÜERTY+6;
  * "acgöz, eyni əl" — eyni acgöz qayda, amma yalnız QÜERTY-Az-da eyni əldə olan iki düymənin
                       hərfləri dəyişdirilə bilər (heç bir hərf o biri ələ keçmir). kcurve.py kimi:
                       kitab korpusu, top-600 bigram, xərc A. k = 6 → "QÜERTY+6 (eyni əl)";
  * PÜŞUD və Optimal.
Hər biri üçün 3 korpusda xərc A, SFB və xərc B (Table 6) hesablanır. Təsadüfilik yoxdur.

Əvvəlcə: kcurve.py (dəyişmə ardıcıllığı üçün).
İstifadə: python learning_burden.py
Nəticə: results/learning_burden.csv
"""
import collections
import csv
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS, apply_swaps  # noqa: E402
from kbd_eval import QUERTY_AZ, finger, hand, load_stats, metrics, score  # noqa: E402
from kcurve import K_MAX, TOP_BIGRAMS  # noqa: E402
from sa_measured import bigram_matrix, cost, key_matrix, to_perm  # noqa: E402


def key_xy(pos):
    r, c = pos
    return c + (0.0, 0.25, 0.75)[r], 2 - r   # plots.key_xy ilə eyni


def burden(layout, uni):
    U = sum(uni.values())
    moved = same_f = same_h = other_h = 0
    dist = 0.0
    letters = []
    for ch, n in uni.items():
        old, new = QUERTY_AZ[ch], layout[ch]
        if old == new:
            continue
        letters.append(ch)
        moved += n
        if finger(old) == finger(new):
            same_f += n
        elif hand(old) == hand(new):
            same_h += n
        else:
            other_h += n
        (x0, y0), (x1, y1) = key_xy(old), key_xy(new)
        dist += n * math.hypot(x1 - x0, y1 - y0)
    return {
        "yerini dəyişən hərf": len(letters),
        "basma payı %": round(100 * moved / U, 2),
        "eyni barmaq %": round(100 * same_f / U, 2),
        "eyni əl, başqa barmaq %": round(100 * same_h / U, 2),
        "o biri əl %": round(100 * other_h / U, 2),
        "orta yerdəyişmə (düymə)": round(dist / moved, 2) if moved else 0.0,
    }


def greedy_same_hand(uni, bi, k):
    """kbd_eval.greedy_swaps kimi, amma yalnız QÜERTY-Az-da eyni əldə olan hərflər dəyişdirilir."""
    cur = dict(QUERTY_AZ)
    letters = sorted(cur)
    steps = []
    for _ in range(k):
        base_s = score(cur, uni, bi)
        best = None
        for i, a in enumerate(letters):
            for b in letters[i + 1:]:
                if hand(QUERTY_AZ[a]) != hand(QUERTY_AZ[b]):
                    continue
                cur[a], cur[b] = cur[b], cur[a]
                s = score(cur, uni, bi)
                cur[a], cur[b] = cur[b], cur[a]
                if best is None or s < best[0]:
                    best = (s, a, b)
        if best[0] >= base_s:
            break
        _, a, b = best
        cur[a], cur[b] = cur[b], cur[a]
        steps.append((a, b))
    return steps


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(RESULTS, "kcurve.csv"), encoding="utf-8-sig") as f:
        seq = [tuple(r["dəyişmə"].split("↔")) for r in csv.DictReader(f)
               if r["korpus"] == "kitab" and r["dəyişmə"]]
    assert seq[:6] == SWAPS, "kcurve.csv ardıcıllığı analysis.SWAPS ilə uyğun deyil"

    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}
    uni_b, bi_b = stats["kitab"]
    seq_sh = greedy_same_hand(uni_b, collections.Counter(dict(bi_b.most_common(TOP_BIGRAMS))), K_MAX)
    print("Acgöz:          ", ", ".join(f"{a}↔{b}" for a, b in seq))
    print("Acgöz, eyni əl: ", ", ".join(f"{a}↔{b}" for a, b in seq_sh))

    cands = [("acgöz", k, "+".join(f"{a}↔{b}" for a, b in seq[:k]), apply_swaps(QUERTY_AZ, seq[:k]))
             for k in range(len(seq) + 1)]
    cands += [("acgöz, eyni əl", k, "+".join(f"{a}↔{b}" for a, b in seq_sh[:k]), apply_swaps(QUERTY_AZ, seq_sh[:k]))
              for k in range(1, len(seq_sh) + 1)]
    cands += [("PÜŞUD", "", "", LAYOUTS["PÜŞUD"]), ("Optimal", "", "", LAYOUTS["Optimal"])]
    assert cands[6][3] == LAYOUTS["QÜERTY+6"]

    D = key_matrix()
    rows = []
    for corpus, (uni, bi) in stats.items():
        F = bigram_matrix(bi)
        print(f"\n{corpus}:")
        for series, k, swaps, lay in cands:
            b = burden(lay, uni)
            m = metrics(lay, uni, bi)
            row = {"korpus": corpus, "seriya": series, "k": k, "dəyişmələr": swaps, **b,
                   "xərc A": round(m["Xərc (aşağı=yaxşı)"], 4), "SFB %": round(m["Eyni barmaq bigram %"], 2),
                   "xərc B (ms)": round(cost(to_perm(lay), F, D), 2),
                   "orta sıra %": round(m["Orta sıra %"], 2), "çeçələ %": round(m["Çeçələ barmaqlar %"], 2),
                   "alternasiya %": round(m["Əl alternasiyası %"], 2), "sıra sıçrayışı %": round(m["Sıra sıçrayışı %"], 2)}
            rows.append(row)
            print(f"  {series:15} {str(k):>2}  hərf {b['yerini dəyişən hərf']:2}  basma {b['basma payı %']:6.2f}%  "
                  f"(eyni barmaq {b['eyni barmaq %']:5.2f}, eyni əl {b['eyni əl, başqa barmaq %']:5.2f}, "
                  f"o biri əl {b['o biri əl %']:5.2f})  məsafə {b['orta yerdəyişmə (düymə)']:.2f}  "
                  f"A {row['xərc A']:.4f}  SFB {row['SFB %']:5.2f}  B {row['xərc B (ms)']:.2f}")

    sh6 = cands[len(seq) + 6][3]
    assert cands[len(seq) + 6][:2] == ("acgöz, eyni əl", 6)
    rob = robustness(stats, sh6)

    for fname, data in [("learning_burden.csv", rows), ("samehand_robustness.csv", rob)]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("\nYazıldı: results/learning_burden.csv, results/samehand_robustness.csv")


def robustness(stats, sh6):
    """QÜERTY+6 (eyni əl) < PÜŞUD müqayisəsinin dayanıqlığı, robustness.py və sensitivity.py ilə eyni qaydalar:
    B-yə log-normal səs-küy, A-nın baza səyinə normal səs-küy (SEED, N_DRAW eyni), B′ variantı və
    27 cəza çəkisi kombinasiyası."""
    import itertools

    import kbd_eval
    import numpy as np
    from measured_cost import load_table3, load_table6, variant_b
    from robustness import N_DRAW, SEED
    from sa_measured import KEYNUM
    from sa_model import model_terms
    from sensitivity import ROW_JUMP_GRID, SAME_HAND_GRID, SFB_GRID

    rng = np.random.default_rng(SEED)
    D = key_matrix()
    K = [KEYNUM[p] for p in kbd_eval.POS]
    Db = variant_b(load_table6(), load_table3())[np.ix_(K, K)]
    p_sh, p_pu = to_perm(sh6), to_perm(LAYOUTS["PÜŞUD"])
    nl = len(p_sh)
    iu = np.triu_indices(nl)
    out = []
    print("\nQÜERTY+6 (eyni əl) vs PÜŞUD — dayanıqlıq:")
    for corpus, (uni, bi) in stats.items():
        F = bigram_matrix(bi)
        row = {"korpus": corpus,
               "B (ms) eyni əl": round(cost(p_sh, F, D), 2), "B (ms) PÜŞUD": round(cost(p_pu, F, D), 2),
               "B′ (ms) eyni əl": round(cost(p_sh, F, Db), 2), "B′ (ms) PÜŞUD": round(cost(p_pu, F, Db), 2)}
        for s in (0.10, 0.20):
            win = 0
            for _ in range(N_DRAW):
                Z = np.zeros((nl, nl))
                Z[iu] = rng.standard_normal(len(iu[0]))
                Dn = D * np.exp(s * (np.triu(Z) + np.triu(Z, 1).T))
                win += cost(p_sh, F, Dn) < cost(p_pu, F, Dn)
            row[f"B σ={s}: eyni əl < PÜŞUD %"] = round(100 * win / N_DRAW, 1)
        u, base, P = model_terms(uni)
        for s in (0.5, 1.0):
            win = 0
            for _ in range(N_DRAW):
                bn = np.maximum(0.0, base + s * rng.standard_normal(len(base)))
                win += (u @ bn[p_sh] + (F * P[np.ix_(p_sh, p_sh)]).sum()) < (u @ bn[p_pu] + (F * P[np.ix_(p_pu, p_pu)]).sum())
            row[f"A σ={s}: eyni əl < PÜŞUD %"] = round(100 * win / N_DRAW, 1)
        defaults = (kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN)
        wins = 0
        for w in itertools.product(SFB_GRID, SAME_HAND_GRID, ROW_JUMP_GRID):
            kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN = w
            wins += kbd_eval.score(sh6, uni, bi) < kbd_eval.score(LAYOUTS["PÜŞUD"], uni, bi)
        kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN = defaults
        row["A çəki kombinasiyası: eyni əl < PÜŞUD"] = f"{wins}/27"
        out.append(row)
        print("  " + "  ".join(f"{k}: {v}" for k, v in row.items()))
    return out


if __name__ == "__main__":
    main()
