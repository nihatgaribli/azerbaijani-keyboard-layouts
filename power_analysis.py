#!/usr/bin/env python3
"""İstifadəçi testi üçün güc analizi (α = 0.05, iki tərəfli; qeyri-mərkəzi t paylanması).

  1) Cütləşmiş (subyekt daxili) t-testi: Cohen d_z üçün lazım olan iştirakçı sayı;
  2) İki müstəqil qrup (bərabər ölçü): Cohen d üçün qrup başına sayı;
  3) Planlaşdırılan n = 20, 25, 30 üçün əldə edilən güc.
Effekt ölçüləri fərziyyədir (ədəbiyyatdan götürülmüş dəyər deyil); cədvəl bir neçə ssenarini göstərir.

İstifadə: python power_analysis.py
Nəticə: results/power_analysis.csv
"""
import csv
import os

from scipy import stats

ROOT = os.path.dirname(os.path.abspath(__file__))
ALPHA = 0.05


def power_paired(n, dz):
    df = n - 1
    tc = stats.t.ppf(1 - ALPHA / 2, df)
    nc = dz * n ** 0.5
    return 1 - stats.nct.cdf(tc, df, nc) + stats.nct.cdf(-tc, df, nc)


def power_two(n, d):
    df = 2 * n - 2
    tc = stats.t.ppf(1 - ALPHA / 2, df)
    nc = d * (n / 2) ** 0.5
    return 1 - stats.nct.cdf(tc, df, nc) + stats.nct.cdf(-tc, df, nc)


def n_needed(fn, eff, target):
    n = 2
    while fn(n, eff) < target:
        n += 1
    return n


def main():
    rows = []
    print("Cütləşmiş t-testi (subyekt daxili): lazım olan n")
    for dz in (0.5, 0.6, 0.8, 1.0):
        n80, n90 = n_needed(power_paired, dz, 0.8), n_needed(power_paired, dz, 0.9)
        print(f"  d_z = {dz:.1f}: güc 0.80 → n = {n80},  güc 0.90 → n = {n90}")
        rows += [{"dizayn": "cütləşmiş", "effekt": dz, "güc hədəfi": g, "n": n}
                 for g, n in ((0.8, n80), (0.9, n90))]
    print("İki müstəqil qrup: qrup başına lazım olan n")
    for d in (0.8, 1.0, 1.2):
        n80, n90 = n_needed(power_two, d, 0.8), n_needed(power_two, d, 0.9)
        print(f"  d = {d:.1f}: güc 0.80 → n = {n80}/qrup,  güc 0.90 → n = {n90}/qrup")
        rows += [{"dizayn": "iki qrup (qrup başına)", "effekt": d, "güc hədəfi": g, "n": n}
                 for g, n in ((0.8, n80), (0.9, n90))]
    print("Planlaşdırılan n üçün güc (cütləşmiş)")
    for n in (20, 25, 30):
        p = {dz: power_paired(n, dz) for dz in (0.5, 0.6, 0.8)}
        print(f"  n = {n}: " + ",  ".join(f"d_z={dz}: {v:.2f}" for dz, v in p.items()))
        rows += [{"dizayn": "cütləşmiş (güc)", "effekt": dz, "güc hədəfi": round(v, 3), "n": n}
                 for dz, v in p.items()]
    with open(os.path.join(ROOT, "results", "power_analysis.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
