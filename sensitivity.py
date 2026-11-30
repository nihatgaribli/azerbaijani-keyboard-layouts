#!/usr/bin/env python3
"""Xərc modelinin cəza çəkilərinə həssaslığı: 3 × 3 × 3 = 27 kombinasiya, 3 korpus.

SFB_PEN ∈ {1, 3, 5}, SAME_HAND_PEN ∈ {0, 0.3, 0.6}, ROW_JUMP_PEN ∈ {0, 1.5, 3}.
(Əvvəlki 9 kombinasiyalı yoxlama ROW_JUMP_PEN = 1.5 alt çoxluğudur.)
Düzülüşlər sabitdir (CLAUDE.md), yalnız xərc yenidən hesablanır. Təsadüfilik yoxdur.

İstifadə: python sensitivity.py
Nəticə: results/sensitivity.csv
"""
import csv
import itertools
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import kbd_eval  # noqa: E402
from analysis import CORPORA, DATA, LAYOUTS, RESULTS  # noqa: E402

SFB_GRID = [1.0, 3.0, 5.0]
SAME_HAND_GRID = [0.0, 0.3, 0.6]
ROW_JUMP_GRID = [0.0, 1.5, 3.0]
EXPECTED = ["Optimal", "QÜERTY+6", "PÜŞUD", "QÜERTY-Az"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    defaults = (kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN)
    rows = []
    for c, fname in CORPORA.items():
        uni, bi = kbd_eval.load_stats(os.path.join(DATA, fname))
        for sfb, sh, rj in itertools.product(SFB_GRID, SAME_HAND_GRID, ROW_JUMP_GRID):
            # score() modul səviyyəli sabitləri çağırış anında oxuyur
            kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN = sfb, sh, rj
            cost = {n: kbd_eval.score(lay, uni, bi) for n, lay in LAYOUTS.items()}
            order = sorted(cost, key=cost.get)
            rows.append({"korpus": c, "SFB_PEN": sfb, "SAME_HAND_PEN": sh, "ROW_JUMP_PEN": rj,
                         **{f"xərc {n}": round(v, 4) for n, v in cost.items()},
                         "sıralama": " < ".join(order),
                         "QÜERTY+6 < PÜŞUD": cost["QÜERTY+6"] < cost["PÜŞUD"],
                         "PÜŞUD < QÜERTY-Az": cost["PÜŞUD"] < cost["QÜERTY-Az"],
                         "tam sıralama gözlənilən": order == EXPECTED})
    kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN = defaults

    for c in CORPORA:
        rc = [r for r in rows if r["korpus"] == c]
        r9 = [r for r in rc if r["ROW_JUMP_PEN"] == 1.5]
        print(f"{c}: QÜERTY+6 < PÜŞUD {sum(r['QÜERTY+6 < PÜŞUD'] for r in rc)}/{len(rc)}"
              f" (9-luq alt çoxluq: {sum(r['QÜERTY+6 < PÜŞUD'] for r in r9)}/{len(r9)});"
              f"  PÜŞUD < QÜERTY-Az {sum(r['PÜŞUD < QÜERTY-Az'] for r in rc)}/{len(rc)};"
              f"  tam sıralama {sum(r['tam sıralama gözlənilən'] for r in rc)}/{len(rc)}")
        for r in rc:
            if not r["tam sıralama gözlənilən"]:
                print(f"   fərqli: SFB={r['SFB_PEN']} SH={r['SAME_HAND_PEN']} RJ={r['ROW_JUMP_PEN']}"
                      f" → {r['sıralama']}")
        q6 = [r["xərc PÜŞUD"] - r["xərc QÜERTY+6"] for r in rc]
        print(f"   PÜŞUD − QÜERTY+6 xərc fərqi: min {min(q6):.3f}, max {max(q6):.3f}")

    with open(os.path.join(RESULTS, "sensitivity.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nYazıldı: {os.path.join(RESULTS, 'sensitivity.csv')}")


if __name__ == "__main__":
    main()
