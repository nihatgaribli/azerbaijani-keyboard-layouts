#!/usr/bin/env python3
"""Dəyişiklik–qazanc Pareto cəbhəsi: öyrənmə yükü optimallaşdırmaya daxil edilir.

Yük R(L) = QÜERTY-Az-a nisbətən yerini dəyişən hərflərin basma payı (0…1, kitab korpusu).
Hər λ üçün J_λ(L) = C(L) + λ·R(L) minimallaşdırılır (C = xərc A və ya xərc B, kitab korpusu).
R hərf–yer təyinatına görə xəttidir, ona görə J kvadratik təyinat məsələsi olaraq qalır.
Axtarış: ILS (sa_measured.ils: 2–5 təsadüfi dəyişmə + 2-opt) üç başlanğıcdan — QÜERTY-Az, QÜERTY+6
və həmin modelin optimumu; ən yaxşısı götürülür. Bütün tapılan düzülüşlər, acgöz və eyni əl k-əyriləri
(learning_burden.csv), PÜŞUD və optimumlar bir hovuza yığılır; (R, C) üzrə üstün olmayanlar cəbhədir.
QÜERTY+6 və eyni əl +6 üçün "cəbhəyə qədər məsafə": R-i onlarınkından böyük olmayan ən yaxşı cəbhə
nöqtəsinin xərci ilə fərq. Təsadüfilik: ILS seed-ləri sabitdir.

Əvvəlcə: learning_burden.py, sa_measured.py (Optimal (B)).
İstifadə: python pareto.py
Nəticə: results/pareto.csv (hovuz, cəbhə işarəsi ilə), results/pareto_summary.csv
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, apply_swaps  # noqa: E402
from kbd_eval import QUERTY_AZ, hand, load_stats, render  # noqa: E402
from sa_measured import LETTERS, NL, bigram_matrix, cost, ils, key_matrix, to_layout, to_perm  # noqa: E402
from sa_model import model_terms  # noqa: E402

LAMBDA = {"A": [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0],
          "B": [0, 2.5, 5, 7.5, 10, 12.5, 15, 19, 25, 31, 37.5, 50, 62.5, 75, 100, 150]}
ILS_ITERS = 600


def terms():
    uni, bi = load_stats(os.path.join(DATA, CORPORA["kitab"]))
    u, base, P = model_terms(uni)
    F = bigram_matrix(bi)
    q0 = to_perm(QUERTY_AZ)
    # moved[c, pos] = u_c, əgər pos hərfin QÜERTY-Az yeri deyilsə
    moved = np.repeat(u[:, None], NL, axis=1)
    moved[np.arange(NL), q0] = 0.0
    return u, base, P, F, moved


def costs(model):
    u, base, P, F, moved = terms()
    if model == "A":
        def c(p):
            return float(u @ base[p] + (F * P[np.ix_(p, p)]).sum())
    else:
        D = key_matrix()

        def c(p):
            return cost(p, F, D)

    def r(p):
        return float(moved[np.arange(NL), p].sum())
    return c, r


def _solve(args):
    model, lam, starts = args
    c, r = costs(model)

    def j(p):
        return c(p) + lam * r(p)
    best = None
    for k, s in enumerate(starts):
        p, v = ils(j, np.array(s), seed=1000 * k + int(lam * 100), iters=ILS_ITERS)
        if best is None or v < best[1]:
            best = (p, v)
    return model, lam, best[0]


def pareto_mask(points):
    """points: [(R, C)]; ikisi də kiçik olduqca yaxşıdır."""
    keep = []
    for i, (r1, c1) in enumerate(points):
        dom = any((r2 <= r1 and c2 <= c1) and (r2 < r1 or c2 < c1) for k, (r2, c2) in enumerate(points) if k != i)
        keep.append(not dom)
    return keep


def other_hand(p):
    lay = to_layout(p)
    return [ch for ch in LETTERS if hand(lay[ch]) != hand(QUERTY_AZ[ch])]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    from dhakal_cost import layouts as extra_layouts
    named = {"QÜERTY-Az": QUERTY_AZ, "PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+6": LAYOUTS["QÜERTY+6"],
             "Optimal": LAYOUTS["Optimal"], "Optimal (B)": extra_layouts()["Optimal (B)"]}
    with open(os.path.join(RESULTS, "learning_burden.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["korpus"] == "kitab" and row["seriya"] in ("acgöz", "acgöz, eyni əl") and row["k"] not in ("", "0"):
                sw = [tuple(x.split("↔")) for x in row["dəyişmələr"].split("+")]
                tag = "acgöz" if row["seriya"] == "acgöz" else "eyni əl"
                named[f"{tag} k={row['k']}"] = apply_swaps(QUERTY_AZ, sw)
    named["Eyni əl +6"] = named["eyni əl k=6"]

    starts = {"A": [to_perm(QUERTY_AZ), to_perm(LAYOUTS["QÜERTY+6"]), to_perm(LAYOUTS["Optimal"])],
              "B": [to_perm(QUERTY_AZ), to_perm(LAYOUTS["QÜERTY+6"]), to_perm(named["Optimal (B)"])]}
    jobs = [(m, lam, [s.tolist() for s in starts[m]]) for m in LAMBDA for lam in LAMBDA[m]]
    with ProcessPoolExecutor() as ex:
        found = list(ex.map(_solve, jobs))

    rows, summary = [], []
    for model in LAMBDA:
        c, r = costs(model)
        pool = [(f"λ={lam}", p) for m, lam, p in found if m == model] + [(n, to_perm(l)) for n, l in named.items()]
        pts = [(r(p), c(p)) for _, p in pool]
        mask = pareto_mask(pts)
        print(f"\n== Xərc {model}: hovuz {len(pool)}, cəbhədə {sum(mask)}")
        for (name, p), (rv, cv), front in sorted(zip(pool, pts, mask), key=lambda x: x[1][0]):
            lay = to_layout(p)
            rows.append({"model": model, "düzülüş": name, "R (yerini dəyişən basma %)": round(100 * rv, 2),
                         "xərc": round(cv, 4), "cəbhədə": front,
                         "yerini dəyişən hərf sayı": sum(lay[ch] != QUERTY_AZ[ch] for ch in LETTERS),
                         "o biri ələ keçən hərflər": "".join(other_hand(p)),
                         "düzülüş sətri": render(to_layout(p)).replace("\n", " / ")})
            if front:
                print(f"  R {100 * rv:6.2f}%  xərc {cv:9.4f}  {name}")
        front_pts = [pt for pt, f in zip(pts, mask) if f]
        for nm in ("QÜERTY+6", "Eyni əl +6", "PÜŞUD"):
            p = to_perm(named[nm])
            rv, cv = r(p), c(p)
            best = min(cf for rf, cf in front_pts if rf <= rv + 1e-12)
            summary.append({"model": model, "düzülüş": nm, "R %": round(100 * rv, 2), "xərc": round(cv, 4),
                            "R-i ≤ olan ən yaxşı cəbhə xərci": round(best, 4), "cəbhəyə qədər fərq": round(cv - best, 4),
                            "cəbhədədir": abs(cv - best) < 1e-9})
            print(f"  {nm:12} R {100 * rv:6.2f}%  xərc {cv:.4f}  eyni R ilə cəbhə {best:.4f}  fərq {cv - best:+.4f}")

    for fname, data in [("pareto.csv", rows), ("pareto_summary.csv", summary)]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("\nYazıldı: results/pareto.csv, results/pareto_summary.csv")
    evaluate_front()


def swap_count(lay):
    """QÜERTY-Az-dan Cayley məsafəsi: yerini dəyişən hərflərin dövrləri üzrə Σ (dövr uzunluğu − 1)."""
    inv = {pos: ch for ch, pos in QUERTY_AZ.items()}
    seen, total = set(), 0
    for ch in lay:
        if ch in seen or lay[ch] == QUERTY_AZ[ch]:
            continue
        length, x = 0, ch
        while x not in seen:
            seen.add(x)
            length += 1
            x = inv[lay[x]]
        total += length - 1
    return total


def evaluate_front():
    """Ədalətli müqayisə (üçüncü rəy): cəbhə nöqtələri kitab korpusunda həmin xərc üçün optimallaşdırılıb, ona görə
    QÜERTY+6-nın R-ndən böyük olmayan ən yaxşı cəbhə nöqtələrini (A və B) test korpuslarında və bütün xərc
    modellərində qiymətləndiririk; B üçün acgöz +6 (sa_measured.py) də müqayisəyə daxildir."""
    import dhakal_cost as dc
    from kbd_eval import from_rows, metrics
    rows = list(csv.DictReader(open(os.path.join(RESULTS, "pareto.csv"), encoding="utf-8-sig")))
    q6r = 100 * costs("A")[1](to_perm(LAYOUTS["QÜERTY+6"]))
    lays = {"QÜERTY+6": LAYOUTS["QÜERTY+6"], "PÜŞUD": LAYOUTS["PÜŞUD"]}
    for model in ("A", "B"):
        fr = [r for r in rows if r["model"] == model and r["cəbhədə"] == "True" and float(r["R (yerini dəyişən basma %)"]) <= q6r]
        best = min(fr, key=lambda r: float(r["xərc"]))
        lays[f"cəbhə {model} ({best['düzülüş']})"] = from_rows(*(x.replace(" ", "") for x in best["düzülüş sətri"].split(" / ")))
    lines = open(os.path.join(RESULTS, "sa_measured_layouts.txt"), encoding="utf-8").read().splitlines()
    i = lines.index("QÜERTY+6 (ölçülmüş acgöz):")
    lays["acgöz B +6"] = from_rows(*(ln.replace(" ", "") for ln in lines[i + 1:i + 4]))
    hist = dc.load_hist()[0]
    n, med = dc.medians(hist)
    TC, TN, D = dc.fit_matrix(n, med, dc.N_MIN)[0], dc.fit_practice_neutral(n, med, dc.N_MIN)[0], key_matrix()
    out = []
    for corpus, fname in CORPORA.items():
        uni, bi = load_stats(os.path.join(DATA, fname))
        F = bigram_matrix(bi)
        U = sum(uni.values())
        for name, lay in lays.items():
            p = to_perm(lay)
            out.append({"korpus": corpus, "düzülüş": name,
                         "yerini dəyişən hərf": int(sum(lay[ch] != QUERTY_AZ[ch] for ch in LETTERS)),
                         "dəyişmə sayı (Cayley)": swap_count(lay),
                         "R %": round(100 * sum(uni[ch] for ch in LETTERS if lay[ch] != QUERTY_AZ[ch]) / U, 2),
                         "xərc A": round(metrics(lay, uni, bi)["Xərc (aşağı=yaxşı)"], 4),
                         "xərc B (ms)": round(cost(p, F, D), 2), "C xam (ms)": round(cost(p, F, TC), 2),
                         "C məşqsiz (ms)": round(cost(p, F, TN), 2)})
            print("  ".join(f"{k}: {v}" for k, v in out[-1].items()))
    with open(os.path.join(RESULTS, "pareto_eval.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("Yazıldı: results/pareto_eval.csv")


if __name__ == "__main__":
    main()
