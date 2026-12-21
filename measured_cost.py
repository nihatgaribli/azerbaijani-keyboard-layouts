#!/usr/bin/env python3
"""Ölçülmüş digraph xərcləri ilə yoxlama (İşeri & Ekşioğlu, 2015, Table 6).

Xərc = söz daxili bigramlar üzrə orta interkey-stroke vaxtı (ms):
  T(layout) = Σ n(a,b) · C[key(a), key(b)] / Σ n(a,b)
İşeri–Ekşioğlu "penalty score" ilə eyni anlamdadır (Türk Q 170, F 149, I 141 ms).

İki variant:
  A — Table 6 olduğu kimi (müəlliflərin "optimallaşdırmaya hazır" matrisi);
  B — eyni əl xanaları Table 3-dən yenidən hesablanır (30000 / orta · 1.016, tənlik 2),
      diaqonal və alternasiya xanaları Table 6-dan.
Köçürmə yoxlamaları: Table 3 = 241 eyni əl cütü; Table 6 ilə tənlik 2 fərqləri;
alternasiya blokunun additivliyi (tənlik 3). Düzülüşlər sabitdir (CLAUDE.md).
Bootstrap: bootstrap.py ilə eyni vahidlər, SEED = 42, 2000 təkrar.

İstifadə: python measured_cost.py
Nəticə: results/measured_cost.csv, results/measured_kcurve.csv
"""
import csv
import hashlib
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, apply_swaps  # noqa: E402
from bootstrap import CH2ID, N_BOOT, NC, SEED, UNITS, encode, read_units  # noqa: E402
from kbd_eval import POS, QUERTY_AZ, finger  # noqa: E402

# Fig. 1: (sıra, sütun) → düymə nömrəsi
KEYNUM = {}
for (r, c) in POS:
    KEYNUM[(r, c)] = [[1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 30, 32],
                      [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 31],
                      [3, 6, 9, 12, 15, 18, 21, 24, 27]][r][c]
LEFT = set(range(1, 16))  # 1–15 sol əl, 16–32 sağ əl


# İşeri & Ekşioğlu (2015) cədvəlləri repoda deyil (müəllif hüququ; README, "İşeri–Ekşioğlu files").
# Oxucu onları orijinal məqalədən köçürür; köçürmə məqalədəki nəticələrlə eyni olsun deyə
# rəqəmlərin kanonik SHA-256 xülasəsi yoxlanılır (şərh sətirləri və boşluqlar nəzərə alınmır).
T6_DIGEST = "d44cfbe1c3d6c20c32e8d3be91d45744db58d5abef95aa5a8c929078a9c6a81c"
T3_DIGEST = "0141658a02c558e9cb5ee6c0276c071feedb125432e8caae4e52ad18d742c6c3"


def iseri_path(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        sys.exit(f"{path} yoxdur. Bu fayl İşeri & Ekşioğlu (2015, Int. J. Industrial Ergonomics 48, "
                 "127–138) məqaləsindən köçürülməlidir və repoda paylanmır; format və yoxlama "
                 "üçün README-dəki \"İşeri–Ekşioğlu files\" bölməsinə baxın.")
    return path


def check_digest(name, rows, expected):
    got = hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()
    if got != expected:
        print(f"  XƏBƏRDARLIQ: {name} rəqəmləri məqalədə istifadə olunan köçürmədən fərqlənir "
              f"(sha256 {got[:12]}…, gözlənilən {expected[:12]}…); B nəticələri fərqli olacaq.")
    return got


def load_table6(verify=True):
    C = np.zeros((33, 33))
    rows = []
    with open(iseri_path("iseri2015_table6_lower.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            i, vals = line.split(":")
            vals = [float(v) for v in vals.split()]
            i = int(i)
            assert len(vals) == i, (i, len(vals))
            rows.append(f"{i}:" + " ".join(f"{v:g}" for v in vals))
            for j, v in enumerate(vals, start=1):
                C[i, j] = C[j, i] = v
    if verify:
        check_digest("Table 6", sorted(rows, key=lambda r: int(r.split(":")[0])), T6_DIGEST)
    return C


def load_table3(verify=True):
    out = {}
    with open(iseri_path("iseri2015_table3.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            i, j, m = line.split()
            key = (min(int(i), int(j)), max(int(i), int(j)))
            assert key not in out, f"təkrar cüt {key}"
            out[key] = float(m)
    if verify:
        check_digest("Table 3", [f"{i} {j} {m:g}" for (i, j), m in sorted(out.items())], T3_DIGEST)
    return out


def check(C, T3):
    print("== Köçürmə yoxlamaları")
    # Barmaq/əl bölgüsü kbd_eval ilə eyni olmalıdır
    for pos, k in KEYNUM.items():
        assert (k in LEFT) == (finger(pos) <= 3), (pos, k)
    same = {(i, j) for i in range(1, 33) for j in range(i + 1, 33) if (i in LEFT) == (j in LEFT)}
    assert set(T3) == same, "Table 3 bütün eyni əl cütlərini tam bir dəfə əhatə etmir"
    print(f"  Table 3: {len(T3)} cüt = bütün eyni əl cütləri (105 sol + 136 sağ)  OK")
    dev = {k: C[k] - 30000 / m * 1.016 for k, m in T3.items()}
    ad = np.abs(list(dev.values()))
    print(f"  Table 6 − tənlik 2 (eyni əl): median |fərq| {np.median(ad):.2f} ms, "
          f"≤2 ms: {np.sum(ad <= 2)}/{len(ad)}, >5 ms: {np.sum(ad > 5)}")
    for k, d in sorted(dev.items(), key=lambda kv: -abs(kv[1])):
        if abs(d) > 5:
            print(f"     {k}: Table 6 = {C[k]:.0f}, tənlik 2 = {30000 / T3[k] * 1.016:.1f}  ({d:+.1f})")
    # Alternasiya bloku: C[i,j] = 0.373·(a_i + b_j) → additiv model
    L, R = sorted(LEFT), list(range(16, 33))
    block = C[np.ix_(R, L)]
    fit = block.mean(1, keepdims=True) + block.mean(0, keepdims=True) - block.mean()
    res = block - fit
    print(f"  Alternasiya bloku (17×15) additiv model qalığı: max |qalıq| {np.abs(res).max():.2f} ms "
          f"(yuvarlaqlaşdırma ≤ ~1 ms gözlənilir)")
    return dev


def variant_b(C, T3):
    B = C.copy()
    for (i, j), m in T3.items():
        B[i, j] = B[j, i] = 30000 / m * 1.016
    return B


def bigram_weights(layout, C):
    """32×32 hərf bigramı üçün ms xərci (bootstrap.CH2ID indeksləri)."""
    w = np.zeros(NC * NC)
    for a, pa in layout.items():
        for b, pb in layout.items():
            w[CH2ID[a] * NC + CH2ID[b]] = C[KEYNUM[pa], KEYNUM[pb]]
    return w


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    C = load_table6()
    T3 = load_table3()
    check(C, T3)
    variants = {"A (Table 6)": C, "B (Table 3 → tənlik 2)": variant_b(C, T3)}

    swaps = [tuple(r["dəyişmə"].split("↔")) for r in
             (x for x in csv.DictReader(open(os.path.join(RESULTS, "kcurve.csv"), encoding="utf-8-sig"))
              if x["korpus"] == "kitab") if r["dəyişmə"]]

    rows, krows = [], []
    for c, fname in CORPORA.items():
        units = read_units(os.path.join(DATA, fname), UNITS[c])
        n = len(units)
        _, _, b_unit, b_id = encode(units)
        Bn = np.bincount(b_unit, minlength=n).astype(float)
        print(f"\n== {c}: {n:,} vahid, {len(b_id):,} bigram")
        for vname, M in variants.items():
            S = {lay: np.bincount(b_unit, weights=bigram_weights(LAYOUTS[lay], M)[b_id], minlength=n)
                 for lay in LAYOUTS}
            point = {lay: S[lay].sum() / Bn.sum() for lay in LAYOUTS}
            rng = np.random.default_rng(SEED)
            boot = {lay: np.empty(N_BOOT) for lay in LAYOUTS}
            for r in range(N_BOOT):
                cnt = np.bincount(rng.integers(0, n, n), minlength=n)
                tb = cnt @ Bn
                for lay in LAYOUTS:
                    boot[lay][r] = cnt @ S[lay] / tb
            order = sorted(point, key=point.get)
            print(f"  {vname}: " + ",  ".join(f"{lay} {point[lay]:.1f}" for lay in LAYOUTS)
                  + f"   → {' < '.join(order)}")
            for lay in LAYOUTS:
                lo, hi = np.percentile(boot[lay], [2.5, 97.5])
                rows.append({"korpus": c, "variant": vname, "müqayisə": lay,
                             "ms": round(point[lay], 3), "CI 2.5%": round(lo, 3), "CI 97.5%": round(hi, 3)})
            for a, b in [("QÜERTY+6", "PÜŞUD"), ("QÜERTY+6", "QÜERTY-Az"), ("PÜŞUD", "QÜERTY-Az"),
                         ("Optimal", "QÜERTY+6")]:
                d = boot[a] - boot[b]
                lo, hi = np.percentile(d, [2.5, 97.5])
                rows.append({"korpus": c, "variant": vname, "müqayisə": f"{a} − {b}",
                             "ms": round(point[a] - point[b], 3), "CI 2.5%": round(lo, 3),
                             "CI 97.5%": round(hi, 3)})
                print(f"     {a} − {b}: {point[a] - point[b]:+6.2f} ms [{lo:+.2f}, {hi:+.2f}]"
                      f"{'' if lo <= 0 <= hi else '  *'}")

            # k əyrisi (kitabda model xərci ilə seçilmiş dəyişmələr) ölçülmüş xərclə
            tot = Bn.sum()
            for k in range(len(swaps) + 1):
                lay = apply_swaps(QUERTY_AZ, swaps[:k])
                ms = float(bigram_weights(lay, M)[b_id].sum() / tot)
                krows.append({"korpus": c, "variant": vname, "k": k,
                              "dəyişmə": "" if k == 0 else "↔".join(swaps[k - 1]), "ms": round(ms, 3),
                              "PÜŞUD ms": round(point["PÜŞUD"], 3), "Optimal ms": round(point["Optimal"], 3)})
            ks = [r for r in krows if r["korpus"] == c and r["variant"] == vname]
            print("     k əyrisi (ms): " + " ".join(f"{r['ms']:.1f}" for r in ks))
            beat = next((r["k"] for r in ks if r["ms"] < point["PÜŞUD"]), None)
            print(f"     PÜŞUD-u keçən ilk k = {beat}")

    with open(os.path.join(RESULTS, "measured_cost.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(RESULTS, "measured_kcurve.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(krows[0]))
        w.writeheader()
        w.writerows(krows)
    print(f"\n* = 95% CI sıfırı əhatə etmir.  Yazıldı: measured_cost.csv, measured_kcurve.csv")


if __name__ == "__main__":
    main()
