#!/usr/bin/env python3
"""Ən yaxşı k-dəyişmə düzülüşü: acgöz seçim (kcurve.py) optimaldırmı?

Məsələ: QÜERTY-Az-dan ən çox k cüt dəyişmə (transpozisiya) ilə alınan bütün düzülüşlər arasında
xərci minimum olanı tapmaq (permutasiyalar arasında Cayley məsafəsi ≤ k).
  * k ≤ 3: DƏQİQ tam sayma (dövr tipləri: k=1 — 496 cüt; k=2 — iki ayrı cüt, üçlü dövr;
    k=3 — üç ayrı cüt, üçlü dövr + cüt, dördlü dövr; cəmi ~17,9 mln düzülüş), paralel.
  * k = 1…12: ILS "k dəyişmə siyahısı" üzərində (qonşuluq: siyahıdakı bir dəyişməni başqası və ya
    boş dəyişmə ilə əvəz et → məhdudiyyət avtomatik ödənir); N_RUNS iş, iş 0 acgöz həldən başlayır
    (nəticə acgözdən pis ola bilməz), qalanları təsadüfi siyahıdan. ILS k ≤ 3-də dəqiq optimumla yoxlanır.
Qeyd: əvvəlki cəhd — məsafə məhdudiyyətli SA — yığılmadı (k=3…8-də acgözdən də pis nəticə verdi),
ona görə bu üsulla əvəz olundu.
Hər iki xərc modeli: A (kbd_eval.score, QAP forması) və B (İşeri–Ekşioğlu Table 6); kitab korpusu.

İstifadə: python kswap_optimal.py
Nəticə: results/kswap_optimal.csv, results/kswap_best6.csv, results/kswap_optimal_layouts.txt
"""
import csv
import itertools
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS  # noqa: E402
from kbd_eval import QUERTY_AZ, load_stats, metrics, render  # noqa: E402
from sa_measured import LETTERS, NL, bigram_matrix, cost, greedy, key_matrix, to_layout, to_perm  # noqa: E402
from sa_model import make_cost  # noqa: E402

K_MAX = 12
N_RUNS = 16
N_ILS = 150
PERTURB = 2
Q0 = to_perm(QUERTY_AZ)
POS_OF_Q0 = {int(p): i for i, p in enumerate(Q0)}   # yer → QÜERTY-də həmin yerdəki hərf
PAIRS = [(a, b) for a in range(NL) for b in range(a + 1, NL)]

_COST = {}


def costfn_for(model):
    if model not in _COST:
        uni, bi = load_stats(os.path.join(DATA, CORPORA["kitab"]))
        if model == "A":
            _COST[model] = make_cost(uni, bi)
        else:
            F, D = bigram_matrix(bi), key_matrix()
            _COST[model] = lambda p: cost(p, F, D)
    return _COST[model]


def cycles(p):
    """q0 → p yerdəyişməsinin dövrləri (hərf indeksləri)."""
    nxt = {i: POS_OF_Q0[int(p[i])] for i in range(NL)}
    seen, out = set(), []
    for i in range(NL):
        if i in seen:
            continue
        cyc, j = [], i
        while j not in seen:
            seen.add(j)
            cyc.append(j)
            j = nxt[j]
        out.append(cyc)
    return out


def dist(p):
    return NL - len(cycles(p))


def describe(p):
    return " ".join(sorted("(" + " ".join(LETTERS[i] for i in c) + ")" for c in cycles(p) if len(c) > 1))


def apply_cycles(cyc_list):
    """Dövr (x1 … xm): x_i hərfi x_{i+1}-in QÜERTY yerinə keçir."""
    p = Q0.copy()
    for cyc in cyc_list:
        m = len(cyc)
        for i in range(m):
            p[cyc[i]] = Q0[cyc[(i + 1) % m]]
    return p


def apply_swaps(swaps):
    p = Q0.copy()
    for s in swaps:
        if s is not None:
            a, b = s
            p[a], p[b] = p[b], p[a]
    return p


# ---- Dəqiq tam sayma (k ≤ 3) ----------------------------------------------------
def exact_chunk(args):
    """Bir 'a' hərfi üçün: a ən kiçik indeksli hərf olan bütün dövr strukturları (d ≤ 3)."""
    model, a = args
    cf = costfn_for(model)
    best = {1: (float("inf"), None), 2: (float("inf"), None), 3: (float("inf"), None)}
    n = 0

    def consider(d, cyc_list):
        nonlocal n
        n += 1
        s = cf(apply_cycles(cyc_list))
        if s < best[d][0]:
            best[d] = (s, cyc_list)

    # Hər struktur bir dəfə: cütlər ən kiçik elementlərinə görə artan (a < c < e); dövr ən kiçik
    # elementindən (a) başlayır, digər elementlərin bütün sıraları ayrı dövrlərdir.
    rest = range(a + 1, NL)
    for b in rest:
        consider(1, [(a, b)])                                             # bir cüt
        for c in rest:
            if c == b:
                continue
            for d in range(c + 1, NL):
                if d == b:
                    continue
                consider(2, [(a, b), (c, d)])                             # iki ayrı cüt
                for e in range(c + 1, NL):
                    if e in (b, d):
                        continue
                    for f in range(e + 1, NL):
                        if f not in (b, d):
                            consider(3, [(a, b), (c, d), (e, f)])         # üç ayrı cüt
    for b, c in itertools.permutations(rest, 2):
        consider(2, [(a, b, c)])                                          # üçlü dövr
        for d in range(NL):
            if d in (a, b, c):
                continue
            for e in range(d + 1, NL):
                if e not in (a, b, c):
                    consider(3, [(a, b, c), (d, e)])                      # üçlü dövr + ayrı cüt
    for b, c, d in itertools.permutations(rest, 3):
        consider(3, [(a, b, c, d)])                                       # dördlü dövr
    return model, a, best, n


def exact(models):
    jobs = [(m, a) for m in models for a in range(NL)]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        out = list(ex.map(exact_chunk, jobs, chunksize=1))
    res = {}
    for m in models:
        cnt = sum(n for mm, _, _, n in out if mm == m)
        for d in (1, 2, 3):
            s, cyc = min((b[d] for mm, _, b, _ in out if mm == m), key=lambda x: x[0])
            res[(m, d)] = (s, apply_cycles(cyc))
        print(f"  model {m}: tam sayılan düzülüş {cnt:,}")
    return res


# ---- ILS (k dəyişmə siyahısı) --------------------------------------------------
def local_search(cf, swaps, rnd):
    cur = list(swaps)
    cs = cf(apply_swaps(cur))
    cand = PAIRS + [None]
    improved = True
    while improved:
        improved = False
        order = list(range(len(cur)))
        rnd.shuffle(order)
        for i in order:
            keep = cur[i]
            for c in cand:
                if c == keep:
                    continue
                cur[i] = c
                s = cf(apply_swaps(cur))
                if s < cs - 1e-12:
                    cs, keep, improved = s, c, True
            cur[i] = keep
    return cur, cs


def ils_run(args):
    model, k, run, greedy_list = args
    cf = costfn_for(model)
    rnd = random.Random(10_000 * k + run)
    start = list(greedy_list[:k]) if run == 0 else [rnd.choice(PAIRS) for _ in range(k)]
    cur, cs = local_search(cf, start, rnd)
    best, bs = list(cur), cs
    for _ in range(N_ILS):
        trial = list(cur)
        for i in rnd.sample(range(k), min(PERTURB, k)):
            trial[i] = rnd.choice(PAIRS)
        trial, ts = local_search(cf, trial, rnd)
        if ts <= cs + 1e-12:
            cur, cs = trial, ts
            if ts < bs - 1e-12:
                best, bs = list(trial), ts
    return model, k, run, apply_swaps(best), bs


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    models = ("A", "B")
    greedy_cost, greedy_list = {}, {}
    for m in models:
        cf = costfn_for(m)
        _, steps = greedy(cf, Q0, K_MAX)
        idx = {ch: i for i, ch in enumerate(LETTERS)}
        greedy_list[m] = [tuple(sorted((idx[a], idx[b]))) for a, b, _ in steps]
        greedy_cost[m] = [cf(Q0)] + [s for _, _, s in steps]
    assert [frozenset(LETTERS[i] for i in s) for s in greedy_list["A"][:6]] == [frozenset(s) for s in SWAPS]

    print("Dəqiq tam sayma (k ≤ 3)…")
    ex_res = exact(models)
    print(f"ILS: {len(models)} model × {K_MAX} k × {N_RUNS} iş × {N_ILS} iterasiya…")
    jobs = [(m, k, r, greedy_list[m]) for m in models for k in range(1, K_MAX + 1) for r in range(N_RUNS)]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        ils_out = list(ex.map(ils_run, jobs, chunksize=1))

    rows, best_p = [], {}
    for m in models:
        print(f"\n== Xərc modeli {m}")
        for k in range(1, K_MAX + 1):
            runs = [(s, run, p) for mm, kk, run, p, s in ils_out if mm == m and kk == k]
            bs, _, bp = min(runs, key=lambda x: x[0])
            n_hit = sum(abs(s - bs) < 1e-9 for s, _, _ in runs)
            exact_s = ex_res[(m, k)][0] if k <= 3 else None
            if exact_s is not None and exact_s < bs - 1e-9:
                print(f"  DİQQƏT: k={k} ILS dəqiq optimumu tapmadı ({bs:.5f} > {exact_s:.5f})")
                bs, bp = exact_s, ex_res[(m, k)][1]
            assert dist(bp) <= k
            g, q = greedy_cost[m][k], greedy_cost[m][0]
            row = {"model": m, "k": k, "acgöz xərc": round(g, 5), "ən yaxşı k xərc": round(bs, 5),
                   "acgöz − ən yaxşı": round(g - bs, 5),
                   "acgöz, ən yaxşının qazancının %-i": round(100 * (q - g) / (q - bs), 2),
                   "ILS ən yaxşıya çatan iş": f"{n_hit}/{N_RUNS}",
                   "dəqiq optimum (k≤3)": round(exact_s, 5) if exact_s is not None else "",
                   "ILS = dəqiq": (abs(min(runs)[0] - exact_s) < 1e-9) if exact_s is not None else "",
                   "acgöz = ən yaxşı": abs(g - bs) < 1e-9, "ən yaxşı dövrlər": describe(bp)}
            rows.append(row)
            best_p[(m, k)] = bp
            print(f"  k={k:2}: acgöz {g:.5f}  ən yaxşı {bs:.5f}  fərq {g - bs:+.5f}  "
                  f"(acgöz = qazancın {row['acgöz, ən yaxşının qazancının %-i']:.1f}%)  ILS {n_hit}/{N_RUNS}"
                  f"{'  dəqiq: ' + ('ILS tapdı' if row['ILS = dəqiq'] else 'ILS TAPMADI') if exact_s is not None else ''}"
                  f"  → {row['ən yaxşı dövrlər']}")

    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}
    D = key_matrix()
    cand = {"QÜERTY+6 (acgöz A)": LAYOUTS["QÜERTY+6"], "ən yaxşı 6 (A)": to_layout(best_p[("A", 6)]),
            "ən yaxşı 6 (B)": to_layout(best_p[("B", 6)]), "PÜŞUD": LAYOUTS["PÜŞUD"]}
    best6 = []
    print("\n== k = 6 düzülüşləri, 3 korpus")
    for c in CORPORA:
        uni, bi = stats[c]
        F = bigram_matrix(bi)
        for n, lay in cand.items():
            mm = metrics(lay, uni, bi)
            ms = cost(to_perm(lay), F, D)
            best6.append({"korpus": c, "düzülüş": n, "xərc A": round(mm["Xərc (aşağı=yaxşı)"], 5),
                          "xərc B (ms)": round(ms, 4), "SFB %": round(mm["Eyni barmaq bigram %"], 3),
                          "orta sıra %": round(mm["Orta sıra %"], 3), "çeçələ %": round(mm["Çeçələ barmaqlar %"], 3),
                          "alternasiya %": round(mm["Əl alternasiyası %"], 3), "sıçrayış %": round(mm["Sıra sıçrayışı %"], 3)})
            print(f"  {c:10} {n:20} A {mm['Xərc (aşağı=yaxşı)']:.4f}  B {ms:7.2f} ms  "
                  f"SFB {mm['Eyni barmaq bigram %']:5.2f}  orta {mm['Orta sıra %']:5.2f}  "
                  f"sıçrayış {mm['Sıra sıçrayışı %']:5.2f}")

    for name, data in (("kswap_optimal.csv", rows), ("kswap_best6.csv", best6)):
        with open(os.path.join(RESULTS, name), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    with open(os.path.join(RESULTS, "kswap_optimal_layouts.txt"), "w", encoding="utf-8") as f:
        for (m, k), p in sorted(best_p.items()):
            f.write(f"model {m}, k = {k}: {describe(p)}\n{render(to_layout(p))}\n\n")
    print("\nYazıldı: results/kswap_optimal.csv, kswap_best6.csv, kswap_optimal_layouts.txt")


if __name__ == "__main__":
    main()
