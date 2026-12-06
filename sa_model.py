#!/usr/bin/env python3
"""Model xərci (kbd_eval.score) ilə SA-nın yığılma yoxlaması.

kbd_eval.py-dəki "Optimal" 4 seed × 60k iterasiya, top-600 bigram ilə tapılıb. Burada:
  1) eyni xərc QAP formasında, bütün söz daxili bigramlarla yazılır:
       xərc(p) = Σ u_a · BASE[p_a] + Σ f_ab · P[p_a, p_b]
     (u, f — unigram/bigram payları; P — eyni əl cəzası + SFB + sıra sıçrayışı);
     kbd_eval.score() ilə eyniliyi assert edilir;
  2) köhnə Optimal-a (v1, analysis.OPTIMAL_V1) 2-opt tətbiq olunur (lokal optimumdurmu?);
  3) sa_measured.py-dəki SA + 2-opt, 16 seed × 5 mln, paralel (seed 0–7 QÜERTY-dən, 8–15 təsadüfi).
Yalnız kitab korpusunda optimallaşdırılır; şərh və Vikipediya test.
T0 qısa sınaqla seçilib (4 seed): 1 mln iterasiyada T0 ∈ {0.02, 0.05, 0.1, 0.3} heç biri yığılmadı;
5 mln-da T0 = 0.02 → 3/4 seed eyni ən yaxşı nəticə (1.15725), T0 = 0.005 → 1/4, T0 = 0.01 → 0/4.
Müstəqil yoxlama: ILS, 16 təsadüfi başlanğıc (sa_measured.verify_ils).
QAP (n = 32) üçün qlobal optimum sübut olunmur; "tapılmış ən yaxşı" kimi təqdim edilməlidir.

İstifadə: python sa_model.py
Nəticə: results/sa_model.csv, results/sa_model_layouts.txt
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import kbd_eval  # noqa: E402
from analysis import CORPORA, DATA, LAYOUTS, OPTIMAL_V1, OPTIMAL_V2, RESULTS  # noqa: E402
from kbd_eval import POS, QUERTY_AZ, base_effort, finger, hand, load_stats, metrics, render  # noqa: E402
from sa_measured import (LETTERS, NL, anneal, bigram_matrix, ils, polish, to_layout,  # noqa: E402
                         to_perm, verify_ils)

N_SEEDS = 16
ITERS = 5_000_000
T0 = 0.02


def model_terms(uni):
    U = sum(uni.values())
    u = np.array([uni[ch] / U for ch in LETTERS])
    base = np.array([base_effort(p) for p in POS])
    P = np.zeros((len(POS), len(POS)))
    for i, pi in enumerate(POS):
        for j, pj in enumerate(POS):
            if hand(pi) != hand(pj):
                continue
            # a ≠ b ⇔ i ≠ j (hər hərfin bir yeri var)
            P[i, j] = (kbd_eval.SAME_HAND_PEN
                       + kbd_eval.SFB_PEN * (i != j and finger(pi) == finger(pj))
                       + kbd_eval.ROW_JUMP_PEN * (abs(pi[0] - pj[0]) == 2))
    return u, base, P


def make_cost(uni, bi):
    u, base, P = model_terms(uni)
    F = bigram_matrix(bi)

    def costfn(p):
        return float(u @ base[p] + (F * P[np.ix_(p, p)]).sum())
    return costfn


def start_perm(seed):
    if seed < N_SEEDS // 2:
        return to_perm(QUERTY_AZ), "QÜERTY"
    return np.random.default_rng(seed).permutation(NL), "təsadüfi"


def run_seed(seed):
    """Paralel işçi: kitab korpusunda bir seed üçün SA + 2-opt."""
    costfn = make_cost(*load_stats(os.path.join(DATA, CORPORA["kitab"])))
    start, label = start_perm(seed)
    perm, s = anneal(costfn, start, seed, iters=ITERS, t0=T0)
    perm, s = polish(costfn, perm)
    return s, seed, perm, label


def _ils_model(seed):
    costfn = make_cost(*load_stats(os.path.join(DATA, CORPORA["kitab"])))
    return ils(costfn, np.random.default_rng(1000 + seed).permutation(NL), seed)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}
    costs = {c: make_cost(*stats[c]) for c in CORPORA}
    costfn = costs["kitab"]
    for n, lay in LAYOUTS.items():
        ref = kbd_eval.score(lay, *stats["kitab"])
        assert abs(costfn(to_perm(lay)) - ref) < 1e-9, (n, costfn(to_perm(lay)), ref)
    print("QAP forması kbd_eval.score() ilə eynidir (4 düzülüş)  OK")

    old = to_perm(OPTIMAL_V1)
    old_s = costfn(old)
    pol, pol_s = polish(costfn, old)
    print(f"\nOptimal v1: {old_s:.5f};  2-opt-dan sonra: {pol_s:.5f}"
          f"  ({'lokal optimumdur' if pol_s >= old_s - 1e-12 else 'YAXŞILAŞDI'})")

    print(f"\nSA (model xərci, kitab): {N_SEEDS} seed × {ITERS:,} iterasiya, T0 = {T0}, paralel")
    with ProcessPoolExecutor(max_workers=min(N_SEEDS, os.cpu_count() or 1)) as ex:
        out = list(ex.map(run_seed, range(N_SEEDS)))
    results = []
    for s, seed, perm, label in out:
        results.append((s, seed, perm))
        print(f"  seed {seed:2} ({label} başlanğıc): {s:.5f}")
    results.sort(key=lambda x: x[0])
    best_s, best_seed, best_perm = results[0]
    n_best = sum(abs(s - best_s) < 1e-9 for s, _, _ in results)
    print(f"  ən yaxşı nəticəyə çatan seed-lər: {n_best}/{N_SEEDS}; yayılma {results[-1][0] - best_s:.5f}; "
          f"fərqli düzülüş sayı {len({tuple(p) for _, _, p in results})}/{N_SEEDS}")
    best_s, best_perm = verify_ils(_ils_model, best_s, best_perm)
    NEW = to_layout(best_perm)
    assert NEW == LAYOUTS["Optimal"], "analysis.OPTIMAL (v3) bu skriptin tapdığı düzülüşlə eyni deyil"
    print("analysis.OPTIMAL (v3) = tapılmış ən yaxşı düzülüş  OK")
    same = NEW == OPTIMAL_V1
    print(f"\nƏn yaxşı (seed {best_seed}) = {best_s:.5f}; Optimal v1 = {old_s:.5f}; "
          f"fərq {best_s - old_s:+.5f};  eyni düzülüşdür: {same}")
    print("Yeni:\n" + render(NEW) + "\nOptimal v1:\n" + render(OPTIMAL_V1))
    moved = sorted(ch for ch in LETTERS if NEW[ch] != OPTIMAL_V1[ch])
    print(f"Yeri dəyişən hərflər ({len(moved)}): {' '.join(moved)}")

    lays = {"QÜERTY-Az": LAYOUTS["QÜERTY-Az"], "PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+6": LAYOUTS["QÜERTY+6"],
            "Optimal v1 (köhnə)": OPTIMAL_V1,
            "Optimal v2 (təkrarlı korpusda)": OPTIMAL_V2, "Optimal (model, SA v3)": NEW}
    rows = []
    for c in CORPORA:
        uni, bi = stats[c]
        print(f"\n== {c}")
        for n, l in lays.items():
            m = metrics(l, uni, bi)
            print(f"  {n:24} xərc {m['Xərc (aşağı=yaxşı)']:.4f}  SFB {m['Eyni barmaq bigram %']:5.2f}  "
                  f"orta sıra {m['Orta sıra %']:5.2f}  çeçələ {m['Çeçələ barmaqlar %']:5.2f}")
            rows.append({"korpus": c, "düzülüş": n, **{k: round(v, 5) for k, v in m.items()}})

    with open(os.path.join(RESULTS, "sa_model.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(RESULTS, "sa_model_layouts.txt"), "w", encoding="utf-8") as f:
        f.write(f"Optimal (model, SA v3), kitab xərci {best_s:.5f}:\n{render(NEW)}\n")
    print("\nYazıldı: results/sa_model.csv, results/sa_model_layouts.txt")


if __name__ == "__main__":
    main()
