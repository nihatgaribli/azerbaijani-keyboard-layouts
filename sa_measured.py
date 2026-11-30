#!/usr/bin/env python3
"""Ölçülmüş xərclərlə (İşeri & Ekşioğlu 2015, Table 6) simulated annealing və acgöz dəyişmələr.

Məqsəd: orta interkey vaxtı T = Σ n(a,b) · C[key(a), key(b)] / Σ n(a,b)  (ms, QAP forması).
Yalnız kitab korpusunda optimallaşdırılır (bütün söz daxili bigramlar); şərh və Vikipediya test.
SA: kbd_eval.anneal() ilə eyni sxem (təsadüfi cüt dəyişmə, xətti soyuma) + sonda 2-opt cilalama.
Seed 0–3 QÜERTY-dən, seed 4–7 təsadüfi düzülüşdən başlayır (qlobal optimuma yaxınlıq yoxlaması).
T0 = 0.5 qısa sınaqla seçilib: T0 ∈ {0.5, 1, 2, 4}, 4 seed × 1 mln iterasiya; yalnız 0.5-də
4 seed-in hamısı eyni düzülüşə yığıldı (142.804 ms), daha yüksək T0-da 3–4 fərqli nəticə.
Müstəqil yoxlama: ILS (iterativ lokal axtarış), 16 təsadüfi başlanğıc, paralel (verify_ils).
anneal/polish/ils/greedy ixtiyari costfn qəbul edir; sa_model.py də onlardan istifadə edir.

İstifadə: python sa_measured.py
Nəticə: results/sa_measured.csv (düzülüşlər × korpuslar × metriklər), results/sa_measured_log.txt
"""
import csv
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS  # noqa: E402
from kbd_eval import POS, QUERTY_AZ, load_stats, metrics, render  # noqa: E402
from measured_cost import KEYNUM, load_table6  # noqa: E402

N_SEEDS = 8
ITERS = 1_000_000
T0 = 0.5  # ms
K_GREEDY = 12

LETTERS = sorted(QUERTY_AZ)
NL = len(LETTERS)


def bigram_matrix(bi):
    F = np.zeros((NL, NL))
    idx = {ch: i for i, ch in enumerate(LETTERS)}
    for (a, b), n in bi.items():
        F[idx[a], idx[b]] += n
    return F / F.sum()


def key_matrix():
    C = load_table6()
    K = [KEYNUM[p] for p in POS]           # POS indeksi → İşeri düymə nömrəsi
    return C[np.ix_(K, K)]                  # 32×32, POS sırası ilə


def to_perm(layout):
    """hərf indeksi → POS indeksi"""
    return np.array([POS.index(layout[ch]) for ch in LETTERS])


def to_layout(perm):
    return {ch: POS[perm[i]] for i, ch in enumerate(LETTERS)}


def cost(perm, F, D):
    return float((F * D[np.ix_(perm, perm)]).sum())


def anneal(costfn, start, seed, iters=ITERS, t0=T0):
    """costfn: perm → xərc (sa_model.py model xərci ilə də istifadə edir)."""
    rnd = random.Random(seed)
    cur = start.copy()
    cur_s = costfn(cur)
    best, best_s = cur.copy(), cur_s
    for i in range(iters):
        t = t0 * (1 - i / iters) + 1e-4
        a, b = rnd.sample(range(NL), 2)
        cur[a], cur[b] = cur[b], cur[a]
        s = costfn(cur)
        if s < cur_s or rnd.random() < math.exp((cur_s - s) / t):
            cur_s = s
            if s < best_s:
                best, best_s = cur.copy(), s
        else:
            cur[a], cur[b] = cur[b], cur[a]
    return best, best_s


def polish(costfn, perm):
    """2-opt: heç bir cüt dəyişmə xərci azaltmayana qədər."""
    p = perm.copy()
    best = costfn(p)
    improved = True
    while improved:
        improved = False
        for a in range(NL):
            for b in range(a + 1, NL):
                p[a], p[b] = p[b], p[a]
                s = costfn(p)
                if s < best - 1e-12:
                    best, improved = s, True
                else:
                    p[a], p[b] = p[b], p[a]
    return p, best


ILS_ITERS = 3000


def ils(costfn, start, seed, iters=ILS_ITERS):
    """İterativ lokal axtarış: 2–5 təsadüfi dəyişmə + 2-opt; yaxşılaşmanı (və 5% ehtimalla
    ≤0.5% pisləşməni) qəbul et. SA-dan müstəqil yoxlama üsulu kimi istifadə olunur."""
    rnd = random.Random(seed)
    cur, cs = polish(costfn, start)
    best, bs = cur.copy(), cs
    for _ in range(iters):
        p = cur.copy()
        for _ in range(rnd.randint(2, 5)):
            a, b = rnd.sample(range(NL), 2)
            p[a], p[b] = p[b], p[a]
        p, s = polish(costfn, p)
        if s < cs - 1e-12 or (s < cs * 1.005 and rnd.random() < 0.05):
            cur, cs = p, s
        if s < bs - 1e-12:
            best, bs = p.copy(), s
    return best, bs


N_ILS_SEEDS = 16


def verify_ils(worker, best_s, best_perm, unit=""):
    """ILS-i N_ILS_SEEDS təsadüfi başlanğıcdan paralel işə sal; SA nəticəsi ilə müqayisə et.
    worker(seed) → (perm, s). Ən yaxşı (s, perm) qaytarır."""
    with ProcessPoolExecutor(max_workers=min(N_ILS_SEEDS, os.cpu_count() or 1)) as ex:
        out = list(ex.map(worker, range(N_ILS_SEEDS)))
    print(f"\nILS yoxlaması: {N_ILS_SEEDS} təsadüfi başlanğıc × {ILS_ITERS} iterasiya")
    for seed, (p, s) in enumerate(out):
        print(f"  ILS seed {seed:2}: {s:.5f}{unit}")
    ils_best_p, ils_best_s = min(out, key=lambda x: x[1])
    overall = min(best_s, ils_best_s)
    n_hit = sum(abs(s - overall) < 1e-9 for _, s in out)
    print(f"  ILS ən yaxşı: {ils_best_s:.5f}{unit}; SA ən yaxşı: {best_s:.5f}{unit}; "
          f"ən yaxşıya çatan ILS seed-ləri: {n_hit}/{N_ILS_SEEDS}; "
          f"ILS və SA eyni düzülüş: {bool(np.array_equal(ils_best_p, best_perm))}")
    if ils_best_s < best_s - 1e-9:
        print("  DİQQƏT: ILS SA-dan yaxşı nəticə tapdı, ILS düzülüşü götürülür")
        return ils_best_s, ils_best_p
    return best_s, best_perm


def _ils_measured(seed):
    F = bigram_matrix(load_stats(os.path.join(DATA, CORPORA["kitab"]))[1])
    D = key_matrix()
    p, s = ils(lambda q: cost(q, F, D), np.random.default_rng(1000 + seed).permutation(NL), seed)
    return p, s


def greedy(costfn, start, k):
    cur = start.copy()
    steps = []
    for _ in range(k):
        base = costfn(cur)
        best = None
        for a in range(NL):
            for b in range(a + 1, NL):
                cur[a], cur[b] = cur[b], cur[a]
                s = costfn(cur)
                cur[a], cur[b] = cur[b], cur[a]
                if best is None or s < best[0]:
                    best = (s, a, b)
        if best[0] >= base:
            break
        s, a, b = best
        cur[a], cur[b] = cur[b], cur[a]
        steps.append((LETTERS[a], LETTERS[b], s))
    return cur, steps


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    D = key_matrix()
    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}
    Fs = {c: bigram_matrix(stats[c][1]) for c in CORPORA}
    F = Fs["kitab"]
    q0 = to_perm(QUERTY_AZ)

    def costfn(p):
        return cost(p, F, D)

    print(f"SA (ölçülmüş xərc, kitab): {N_SEEDS} seed × {ITERS:,} iterasiya, T0 = {T0} ms")
    results = []
    for seed in range(N_SEEDS):
        if seed < N_SEEDS // 2:
            start, label = q0, "QÜERTY"
        else:
            start, label = np.random.default_rng(seed).permutation(NL), "təsadüfi"
        perm, s = anneal(costfn, start, seed)
        perm, s = polish(costfn, perm)
        results.append((s, seed, perm))
        print(f"  seed {seed} ({label} başlanğıc): {s:.3f} ms")
    results.sort(key=lambda x: x[0])
    best_s, best_seed, best_perm = results[0]
    distinct = len({tuple(p) for _, _, p in results})
    n_best = sum(abs(s - best_s) < 1e-9 for s, _, _ in results)
    print(f"  ən yaxşı nəticəyə çatan seed-lər: {n_best}/{N_SEEDS}")
    print(f"  ən yaxşı: seed {best_seed}, {best_s:.3f} ms; seed-lər arası yayılma "
          f"{results[-1][0] - best_s:.3f} ms; fərqli düzülüş sayı {distinct}/{N_SEEDS}")
    best_s, best_perm = verify_ils(_ils_measured, best_s, best_perm, " ms")
    OPT_M = to_layout(best_perm)
    print("\nOptimal (ölçülmüş xərc):\n" + render(OPT_M))

    g_perm, steps = greedy(costfn, q0, K_GREEDY)
    print("\nAcgöz dəyişmələr (ölçülmüş xərc, kitab):")
    for a, b, s in steps:
        print(f"  {a} ↔ {b}   → {s:.3f} ms")
    g6 = [(a, b) for a, b, _ in steps[:6]]
    G6 = QUERTY_AZ.copy()
    for a, b in g6:
        G6[a], G6[b] = G6[b], G6[a]
    print(f"  ilk 6 dəyişmə: {', '.join(f'{a}↔{b}' for a, b in g6)}")
    print(f"  bizim 6 dəyişmə ilə ortaq: {len(set(map(frozenset, g6)) & set(map(frozenset, SWAPS)))}/6")

    lays = dict(LAYOUTS)
    lays["Optimal (ölçülmüş)"] = OPT_M
    lays["QÜERTY+6 (ölçülmüş acgöz)"] = G6
    rows = []
    for c in CORPORA:
        uni, bi = stats[c]
        ms = {n: cost(to_perm(l), Fs[c], D) for n, l in lays.items()}
        q, o = ms["QÜERTY-Az"], ms["Optimal (ölçülmüş)"]
        print(f"\n== {c}: ölçülmüş xərc (ms)")
        for n, l in lays.items():
            m = metrics(l, uni, bi)
            gap = 100 * (q - ms[n]) / (q - o)
            print(f"  {n:28} {ms[n]:8.2f}   bağlanmış fərq {gap:6.1f}%   "
                  f"SFB {m['Eyni barmaq bigram %']:5.2f}  orta sıra {m['Orta sıra %']:5.2f}  "
                  f"model xərci {m['Xərc (aşağı=yaxşı)']:.3f}")
            rows.append({"korpus": c, "düzülüş": n, "ölçülmüş ms": round(ms[n], 4),
                         "bağlanmış fərq % (ölçülmüş)": round(gap, 2),
                         **{k: round(v, 4) for k, v in m.items()}})

    with open(os.path.join(RESULTS, "sa_measured.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(RESULTS, "sa_measured_layouts.txt"), "w", encoding="utf-8") as f:
        for n in ("Optimal (ölçülmüş)", "QÜERTY+6 (ölçülmüş acgöz)"):
            f.write(f"{n}:\n{render(lays[n])}\n\n")
    print("\nYazıldı: results/sa_measured.csv, results/sa_measured_layouts.txt")


if __name__ == "__main__":
    main()
