#!/usr/bin/env python3
"""k dəyişmə əyrisi: QÜERTY-Az-dan başlayaraq k = 0…K_MAX acgöz cüt dəyişmə.

Dəyişmələr yalnız kitab korpusunda seçilir (kbd_eval.greedy_swaps, top-600 bigram,
kbd_eval.py-dəki kimi); hər k üçün alınan düzülüş üç korpusun hamısında bütün
bigramlar üzərində qiymətləndirilir (şərh və Vikipediya = test). Təsadüfilik yoxdur.

İstifadə: python kcurve.py
Nəticə: results/kcurve.csv
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS, apply_swaps  # noqa: E402
from kbd_eval import QUERTY_AZ, greedy_swaps, load_stats, metrics  # noqa: E402

K_MAX = 12
TOP_BIGRAMS = 600
KEYS = ["Xərc (aşağı=yaxşı)", "Eyni barmaq bigram %", "Orta sıra %", "Çeçələ barmaqlar %",
        "Əl alternasiyası %", "Sıra sıçrayışı %"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}

    uni, bi = stats["kitab"]
    top_bi = collections.Counter(dict(bi.most_common(TOP_BIGRAMS)))
    _, steps = greedy_swaps(uni, top_bi, QUERTY_AZ, K_MAX)
    swaps = [(a, b) for a, b, _ in steps]
    print("Acgöz dəyişmələr (kitab):", ", ".join(f"{a}↔{b}" for a, b in swaps))
    assert swaps[:6] == SWAPS, "ilk 6 dəyişmə CLAUDE.md-dəkindən fərqlidir"

    ref = {c: {n: metrics(LAYOUTS[n], *stats[c]) for n in ("PÜŞUD", "Optimal")} for c in CORPORA}
    base_cost = {c: metrics(QUERTY_AZ, *stats[c])[KEYS[0]] for c in CORPORA}
    rows = []
    for k in range(len(swaps) + 1):
        lay = apply_swaps(QUERTY_AZ, swaps[:k])
        for c in CORPORA:
            m = metrics(lay, *stats[c])
            opt = ref[c]["Optimal"][KEYS[0]]
            # QÜERTY-Az → Optimal xərc fərqinin neçə faizi bağlanıb
            gap = 100 * (base_cost[c] - m[KEYS[0]]) / (base_cost[c] - opt)
            rows.append({"k": k, "dəyişmə": "" if k == 0 else f"{swaps[k - 1][0]}↔{swaps[k - 1][1]}",
                         "korpus": c, **{key: round(m[key], 4) for key in KEYS},
                         "Bağlanmış fərq %": round(gap, 2),
                         "PÜŞUD xərc": round(ref[c]["PÜŞUD"][KEYS[0]], 4),
                         "Optimal xərc": round(opt, 4)})

    print(f"\n{'k':>3} {'dəyişmə':>8}" + "".join(f"{'xərc ' + c:>16}" for c in CORPORA)
          + "".join(f"{'SFB ' + c:>16}" for c in CORPORA)
          + "".join(f"{'fərq% ' + c:>17}" for c in CORPORA))
    by = {(r["k"], r["korpus"]): r for r in rows}
    for k in range(len(swaps) + 1):
        r0 = by[(k, "kitab")]
        print(f"{k:>3} {r0['dəyişmə']:>8}"
              + "".join(f"{by[(k, c)][KEYS[0]]:>16.3f}" for c in CORPORA)
              + "".join(f"{by[(k, c)][KEYS[1]]:>16.2f}" for c in CORPORA)
              + "".join(f"{by[(k, c)]['Bağlanmış fərq %']:>17.1f}" for c in CORPORA))
    for c in CORPORA:
        beat = next((k for k in range(len(swaps) + 1)
                     if by[(k, c)][KEYS[0]] < ref[c]["PÜŞUD"][KEYS[0]]), None)
        beat_sfb = next((k for k in range(len(swaps) + 1)
                         if by[(k, c)][KEYS[1]] < ref[c]["PÜŞUD"][KEYS[1]]), None)
        print(f"{c}: xərcdə PÜŞUD-u keçən ilk k = {beat};  SFB-də = {beat_sfb};  "
              f"PÜŞUD xərc {ref[c]['PÜŞUD'][KEYS[0]]:.3f}, Optimal {ref[c]['Optimal'][KEYS[0]]:.3f}")

    with open(os.path.join(RESULTS, "kcurve.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nYazıldı: {os.path.join(RESULTS, 'kcurve.csv')}")


if __name__ == "__main__":
    main()
