#!/usr/bin/env python3
"""İkinci simulyasiya edilmiş rəyin (Major Revision, 06.12.2026) tələb etdiyi yoxlamalar.

Çıxışlar (results/):
  candidates.csv        — QÜERTY+2, +3, +6, eyni əl +6, Pareto cəbhəsi A nöqtəsi və PÜŞUD: dəyişmə sayı, yerini
                          dəyişən hərflər, R (yerini dəyişən basma payı), SFB, xərc A, B, C xam, C (tezliyə görə
                          standartlaşdırılmış); 3 korpus
  continuations.csv     — QÜERTY+3-ün ən yaxşı davamları: ilk üç dəyişmənin 6 hərfi yerində qalır, qalan 26 hərf
                          üzərində ən çox 3 əlavə dəyişmə (dəqiq tam sayma, kitab, xərc A və B)
  matched_loads.csv     — PÜŞUD, QÜERTY-Az və QÜERTY+6-nın barmaq və sıra yükləri ilə (±1 faiz bəndi) təsadüfi
                          düzülüşlər (MCMC, 8 zəncir: 4-ü düzülüşdən, 4-ü ən aşağı SFB-li düzülüşdən): SFB, sait–samit
                          payı; eyni məhdudiyyətlə ən aşağı SFB (8 SA işi, neçəsinin eyni minimuma çatdığı)
  cost_b_scenarios.csv  — xərc B: alternasiya xanaları elə sürüşdürülür ki, alternasiya − eyni əl fərqi Dhakal et al.
                          (2018) qruplarındakı qiymətlərə bərabər olsun; PÜŞUD, QÜERTY+6, eyni əl +6; bərabərləşmə
  ergonomics.csv        — 8 barmağın yükü, çeçələlər, şəhadətlər, ən yüklü barmaq (5 düzülüş × 3 korpus)
  candidates.csv-ə əlavə: "milli hərflər (A/B)" — 7 milli hərf öz düymələri arasında (7! = 5040, ingilis hərfləri yerində)
  us_qwerty.csv         — QÜERTY-Az-da ABŞ QWERTY ilə ortaq hərflər və onların yeri

İstifadə: python -X utf8 revision_checks.py   (~15 dəq, 16 nüvədə; tam sayma paraleldir)
"""
import csv
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS, apply_swaps  # noqa: E402
from kbd_eval import POS, QUERTY_AZ, finger, from_rows, hand, load_stats, metrics  # noqa: E402
from sa_measured import LETTERS, NL, bigram_matrix, cost, key_matrix, to_layout, to_perm  # noqa: E402

SEED = 42
VOWELS = set("aeəıioöuü")
TOL = 1.0                    # barmaq və sıra yükü üçün ±1 faiz bəndi
N_CHAINS, BURN, THIN, PER_CHAIN = 8, 20000, 200, 500
SA_RUNS, SA_STEPS = 8, 200000
# Dhakal et al. (2018), "Differences between Hands": alternasiya sürətli, təlimli və təlimsiz yazanlarda 5–20 ms
# sürətli, yavaş yazanlarda 20–28 ms yavaş (bir əllə yazılan bigramlara nisbətən). Mənfi = alternasiya sürətlidir.
DHAKAL_SCENARIOS = [("sürətli / təlimli / təlimsiz: 20 ms üstünlük", -20.0),
                    ("sürətli / təlimli / təlimsiz: 5 ms üstünlük", -5.0),
                    ("yavaş: 20 ms geriləmə", 20.0), ("yavaş: 28 ms geriləmə", 28.0)]
FINGER_OF = np.array([finger(p) for p in POS])
ROW_OF = np.array([p[0] for p in POS])
IS_V = np.array([ch in VOWELS for ch in LETTERS])


def write(name, rows):
    with open(os.path.join(RESULTS, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"Yazıldı: results/{name} ({len(rows)} sətir)")


def stats():
    return {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}


def qwerty_k(k):
    return apply_swaps(QUERTY_AZ, SWAPS[:k])


# ---------------------------------------------------------------------------------- namizədlər cədvəli
def front_a():
    """pareto.evaluate_front ilə eyni seçim: R-i QÜERTY+6-nınkından böyük olmayan ən ucuz A cəbhə nöqtəsi."""
    from pareto import costs
    rows = list(csv.DictReader(open(os.path.join(RESULTS, "pareto.csv"), encoding="utf-8-sig")))
    q6r = 100 * costs("A")[1](to_perm(LAYOUTS["QÜERTY+6"]))
    fr = [r for r in rows if r["model"] == "A" and r["cəbhədə"] == "True" and float(r["R (yerini dəyişən basma %)"]) <= q6r]
    best = min(fr, key=lambda r: float(r["xərc"]))
    return best["düzülüş"], from_rows(*(x.replace(" ", "") for x in best["düzülüş sətri"].split(" / ")))


def candidates(S):
    import dhakal_cost as dc
    from pareto import swap_count
    lam, fa = front_a()
    lays = {"QÜERTY+2": qwerty_k(2), "QÜERTY+3": qwerty_k(3), "QÜERTY+6": LAYOUTS["QÜERTY+6"],
            "Eyni əl +6": dc.layouts()["Eyni əl +6"], f"cəbhə A ({lam})": fa, "PÜŞUD": LAYOUTS["PÜŞUD"]}
    nat, _ = national_best()
    lays["milli hərflər (A)"] = nat["A"]
    lays["milli hərflər (B)"] = nat["B"]
    hist = dc.load_hist()[0]
    n, med = dc.medians(hist)
    TC, TN, D = dc.fit_matrix(n, med, dc.N_MIN)[0], dc.fit_practice_neutral(n, med, dc.N_MIN)[0], key_matrix()
    out = []
    for corpus, (uni, bi) in S.items():
        F = bigram_matrix(bi)
        U = sum(uni.values())
        for name, lay in lays.items():
            p = to_perm(lay)
            m = metrics(lay, uni, bi)
            out.append({"korpus": corpus, "düzülüş": name, "dəyişmə sayı (Cayley)": swap_count(lay),
                        "yerini dəyişən hərf": int(sum(lay[ch] != QUERTY_AZ[ch] for ch in LETTERS)),
                        "R %": round(100 * sum(uni[ch] for ch in LETTERS if lay[ch] != QUERTY_AZ[ch]) / U, 2),
                        "SFB %": round(m["Eyni barmaq bigram %"], 2), "xərc A": round(m["Xərc (aşağı=yaxşı)"], 4),
                        "xərc B (ms)": round(cost(p, F, D), 2), "C xam (ms)": round(cost(p, F, TC), 2),
                        "C standartlaşdırılmış (ms)": round(cost(p, F, TN), 2)})
    # yoxlama: QÜERTY+6 və PÜŞUD pareto_eval.csv ilə eynidir
    ref = {(r["korpus"], r["düzülüş"]): r for r in csv.DictReader(open(os.path.join(RESULTS, "pareto_eval.csv"), encoding="utf-8-sig"))}
    for r in out:
        if (r["korpus"], r["düzülüş"]) in ref:
            q = ref[(r["korpus"], r["düzülüş"])]
            assert abs(float(q["xərc B (ms)"]) - r["xərc B (ms)"]) < 1e-6 and abs(float(q["C məşqsiz (ms)"]) - r["C standartlaşdırılmış (ms)"]) < 1e-6
    write("candidates.csv", out)


# ------------------------------------------------------------------------- QÜERTY+3-ün davamları (dəqiq)
def _cont_chunk(args):
    """Baza = QÜERTY+3; 'a' ən kiçik indeksli hərf olan bütün dövr strukturları (d ≤ 3), yalnız icazəli hərflər."""
    from kswap_optimal import costfn_for
    model, a, allowed = args
    cf = costfn_for(model)
    base = to_perm(qwerty_k(3))
    best = {1: (float("inf"), None), 2: (float("inf"), None), 3: (float("inf"), None)}
    cnt = 0

    def apply(cyc_list):
        p = base.copy()
        for cyc in cyc_list:
            m = len(cyc)
            for i in range(m):
                p[cyc[i]] = base[cyc[(i + 1) % m]]
        return p

    def consider(d, cyc_list):
        nonlocal cnt
        cnt += 1
        s = cf(apply(cyc_list))
        if s < best[d][0]:
            best[d] = (s, cyc_list)

    rest = [x for x in allowed if x > a]
    for b in rest:
        consider(1, [(a, b)])
        for c in rest:
            if c == b:
                continue
            for d in rest:
                if d <= c or d == b:
                    continue
                consider(2, [(a, b), (c, d)])
                for e in rest:
                    if e <= c or e in (b, d):
                        continue
                    for f in rest:
                        if f > e and f not in (b, d):
                            consider(3, [(a, b), (c, d), (e, f)])
    for b, c in itertools.permutations(rest, 2):
        consider(2, [(a, b, c)])
        for d in allowed:
            if d in (a, b, c):
                continue
            for e in allowed:
                if e > d and e not in (a, b, c):
                    consider(3, [(a, b, c), (d, e)])
    for b, c, d in itertools.permutations(rest, 3):
        consider(3, [(a, b, c, d)])
    return model, best, cnt, {k: (v[0], None if v[1] is None else apply(v[1])) for k, v in best.items()}


def continuations():
    from kswap_optimal import costfn_for
    frozen = {LETTERS.index(ch) for s in SWAPS[:3] for ch in s}
    allowed = [i for i in range(NL) if i not in frozen]
    jobs = [(m, a, allowed) for m in ("A", "B") for a in allowed]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        res = list(ex.map(_cont_chunk, jobs, chunksize=1))
    rows = []
    for m in ("A", "B"):
        cf = costfn_for(m)
        total = sum(c for mm, _, c, _ in res if mm == m)
        for k in (1, 2, 3):
            s, p = min((r[3][k] for r in res if r[0] == m), key=lambda x: x[0])
            greedy = cf(to_perm(qwerty_k(3 + k)))
            base = cf(to_perm(qwerty_k(3)))
            lay = to_layout(p)
            moved = sorted(ch for ch in LETTERS if lay[ch] != qwerty_k(3)[ch])
            rows.append({"xərc": m, "əlavə dəyişmə": k, "sayılan düzülüş (hamısı, k ≤ 3)": total,
                         "ən yaxşı davam": round(s, 4 if m == "A" else 2),
                         "acgöz QÜERTY+(3+k)": round(greedy, 4 if m == "A" else 2),
                         "acgöz = ən yaxşı": bool(abs(s - greedy) < 1e-9),
                         "acgözün qazanc payı % (QÜERTY+3-dən)": round(100 * (base - greedy) / (base - s), 1),
                         "ən yaxşı davamda yerini dəyişən hərflər": " ".join(moved)})
            print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    write("continuations.csv", rows)


# ----------------------------------------------------------------------- oxşar yüklü düzülüşlər (null)
def load_vec(p, u):
    fl = np.bincount(FINGER_OF[p], weights=u, minlength=8)
    rl = np.bincount(ROW_OF[p], weights=u, minlength=3)
    return np.concatenate([fl, rl]) * 100


def sfb_parts(p, F):
    same = (FINGER_OF[p][:, None] == FINGER_OF[p][None, :]) & ~np.eye(NL, dtype=bool)
    sfb = float((F * same).sum())
    vc = float((F * same * (IS_V[:, None] != IS_V[None, :])).sum())
    return 100 * sfb, 100 * vc / sfb if sfb else 0.0


def _chain(p0, ok, F, rng, n_keep):
    """Uniform Metropolis zənciri məhdud çoxluq üzərində (simmetrik cüt dəyişmə; mümkünsüz addım = yerində qal)."""
    p, acc, tried, out = p0.copy(), 0, 0, []
    for step in range(BURN + THIN * n_keep):
        i, j = rng.choice(NL, 2, replace=False)
        q = p.copy()
        q[i], q[j] = q[j], q[i]
        tried += 1
        if ok(q):
            p, acc = q, acc + 1
        if step >= BURN and (step - BURN) % THIN == THIN - 1:
            out.append(sfb_parts(p, F))
    return out, acc, tried, p


def _sa_min(p0, s0, ok, F, r):
    p, cur, best = p0.copy(), s0, (s0, p0.copy())
    for t in range(SA_STEPS):
        T = 0.5 * (1 - t / SA_STEPS) + 1e-3
        i, j = r.choice(NL, 2, replace=False)
        q = p.copy()
        q[i], q[j] = q[j], q[i]
        if not ok(q):
            continue
        sq = sfb_parts(q, F)[0]
        if sq <= cur or r.random() < np.exp((cur - sq) / T):
            p, cur = q, sq
            if cur < best[0]:
                best = (cur, p.copy())
    return best


def matched_loads(S):
    """Hər düzülüşün 8 barmaq və 3 sıra yükü ilə (±TOL) təsadüfi düzülüşlər: SFB və sait–samit payı.
    Ən aşağı SFB: 8 SA işi (4-ü düzülüşün özündən, 4-ü zəncirin təsadüfi vəziyyətlərindən). Zəncirlər: 4-ü
    düzülüşdən, 4-ü tapılan ən aşağı SFB-li düzülüşdən başlayır (yığılma yoxlaması: zəncir medianları)."""
    uni, bi = S["kitab"]
    U = sum(uni.values())
    u = np.array([uni.get(ch, 0) / U for ch in LETTERS])
    F = bigram_matrix(bi)
    rows = []
    for k, name in enumerate(("PÜŞUD", "QÜERTY-Az", "QÜERTY+6")):
        p0 = to_perm(LAYOUTS[name])
        target = load_vec(p0, u)
        s0, vc0 = sfb_parts(p0, F)
        assert abs(s0 - metrics(LAYOUTS[name], uni, bi)["Eyni barmaq bigram %"]) < 1e-9

        def ok(p, target=target):
            return bool(np.all(np.abs(load_vec(p, u) - target) <= TOL))

        rng = np.random.default_rng(SEED + 100 * k)
        # SA başlanğıcları: düzülüşün özü (4) və qısa zəncirin son vəziyyətləri (4)
        starts = [p0] * 4 + [_chain(p0, ok, F, np.random.default_rng(SEED + 100 * k + 50 + i), 1)[3] for i in range(4)]
        sa = [_sa_min(st, sfb_parts(st, F)[0], ok, F, np.random.default_rng(SEED + 100 * k + 1 + i)) for i, st in enumerate(starts)]
        floor, pmin = min(sa, key=lambda x: x[0])
        hits = sum(1 for s, _ in sa if s - floor < 0.01)
        chains = [_chain(p0 if c < N_CHAINS // 2 else pmin, ok, F, rng, PER_CHAIN) for c in range(N_CHAINS)]
        samples = [x for ch in chains for x in ch[0]]
        acc, tried = sum(ch[1] for ch in chains), sum(ch[2] for ch in chains)
        sf = np.array([s for s, _ in samples])
        vc = np.array([v for _, v in samples])
        med = [float(np.median([s for s, _ in ch[0]])) for ch in chains]
        lay = to_layout(pmin)
        rows.append({"düzülüş": name, "SFB %": round(s0, 2), "SFB-də sait–samit %": round(vc0, 2), "n": len(sf),
                     "MCMC qəbul": round(acc / tried, 3),
                     "təsadüfi: SFB median %": round(float(np.median(sf)), 2),
                     "təsadüfi: SFB 2.5%": round(float(np.percentile(sf, 2.5)), 2),
                     "təsadüfi: SFB 97.5%": round(float(np.percentile(sf, 97.5)), 2),
                     "düzülüşdən yüksək SFB payı %": round(100 * float((sf >= s0).mean()), 2),
                     "zəncir medianları: min": round(min(med), 2), "zəncir medianları: max": round(max(med), 2),
                     "təsadüfi: sait–samit median %": round(float(np.median(vc)), 2),
                     "təsadüfi: sait–samit 2.5%": round(float(np.percentile(vc, 2.5)), 2),
                     "təsadüfi: sait–samit 97.5%": round(float(np.percentile(vc, 97.5)), 2),
                     "ən aşağı SFB (SA) %": round(floor, 2), "ən aşağıya çatan SA işi (8-dən)": hits,
                     "ən aşağı SFB-li düzülüş": " / ".join(" ".join(ch for ch, pos in sorted(lay.items(), key=lambda kv: kv[1][1]) if pos[0] == r) for r in (0, 1, 2))})
        print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    write("matched_loads.csv", rows)


# ------------------------------------------------------------------------------- xərc B ssenariləri
def cost_b_scenarios(S):
    """Alternasiya xanalarına bərabər sürüşmə δ: alternasiya − eyni əl (orta xana) fərqi d olsun.
    Hər korpusda iki cüt üçün fərq: PÜŞUD − QÜERTY+6 və eyni əl +6 − QÜERTY+6; bərabərləşmə nöqtələri d ilə."""
    import dhakal_cost as dc
    D = key_matrix()
    alt = np.array([[hand(pi) != hand(pj) for pj in POS] for pi in POS])
    off = ~np.eye(NL, dtype=bool)
    gap0 = float(D[alt].mean() - D[~alt & off].mean())
    lays = {"PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+6": LAYOUTS["QÜERTY+6"], "Eyni əl +6": dc.layouts()["Eyni əl +6"]}
    Fs = {c: bigram_matrix(bi) for c, (uni, bi) in S.items()}

    def diff(c, a, b, d):
        D2 = D + (d - gap0) * alt
        return cost(to_perm(lays[a]), Fs[c], D2) - cost(to_perm(lays[b]), Fs[c], D2)

    rows = []
    for label, d in DHAKAL_SCENARIOS + [("fərq yoxdur", 0.0)]:
        row = {"ssenari": label, "alternasiya − eyni əl (ms)": d, "alternasiya xanalarına sürüşmə (ms)": round(d - gap0, 1),
               "indiki alternasiya − eyni əl (ms)": round(gap0, 1)}
        for c in S:
            row[f"PÜŞUD − QÜERTY+6, {c} (ms)"] = round(diff(c, "PÜŞUD", "QÜERTY+6", d), 2)
            row[f"eyni əl +6 − QÜERTY+6, {c} (ms)"] = round(diff(c, "Eyni əl +6", "QÜERTY+6", d), 2)
            row[f"eyni əl +6 − PÜŞUD, {c} (ms)"] = round(diff(c, "Eyni əl +6", "PÜŞUD", d), 2)
        rows.append(row)
        print("  ".join(f"{a}: {b}" for a, b in row.items()))
    # bərabərləşmə: fərq d-yə görə xəttidir, iki nöqtədən həll olunur
    be = {"ssenari": "bərabərləşmə (fərq = 0 olan alternasiya − eyni əl, ms)"}
    for c in S:
        for a, b, key in (("PÜŞUD", "QÜERTY+6", "PÜŞUD − QÜERTY+6"), ("Eyni əl +6", "QÜERTY+6", "eyni əl +6 − QÜERTY+6")):
            y0, y1 = diff(c, a, b, 0.0), diff(c, a, b, 10.0)
            be[f"{key}, {c} (ms)"] = round(-y0 * 10.0 / (y1 - y0), 1)
    rows.append(be)
    print(be)
    write("cost_b_scenarios.csv", rows)


# ------------------------------------------------------------------------- yalnız milli hərflər
NATIONAL = "əıöüğçş"


def national_best():
    """7 milli hərf öz QÜERTY-Az düymələri arasında (7! = 5040), ingilis hərfləri yerində; kitab, xərc A və B."""
    from sa_model import make_cost
    uni, bi = load_stats(os.path.join(DATA, CORPORA["kitab"]))
    cfA, F, D = make_cost(uni, bi), bigram_matrix(bi), key_matrix()
    base = to_perm(QUERTY_AZ)
    idx = [LETTERS.index(ch) for ch in NATIONAL]
    best = {"A": (float("inf"), None), "B": (float("inf"), None)}
    n = 0
    for perm in itertools.permutations([base[i] for i in idx]):
        p = base.copy()
        p[idx] = perm
        n += 1
        for m, v in (("A", cfA(p)), ("B", cost(p, F, D))):
            if v < best[m][0]:
                best[m] = (v, p.copy())
    assert n == 5040
    return {m: to_layout(p) for m, (v, p) in best.items()}, n


# ------------------------------------------------------------------------------- erqonomik yüklər
FNAME = ["sol çeçələ", "sol adsız", "sol orta", "sol şəhadət", "sağ şəhadət", "sağ orta", "sağ adsız", "sağ çeçələ"]


def ergonomics(S):
    import dhakal_cost as dc
    lays = {"QÜERTY-Az": LAYOUTS["QÜERTY-Az"], "PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+6": LAYOUTS["QÜERTY+6"],
            "Eyni əl +6": dc.layouts()["Eyni əl +6"], "Optimal": LAYOUTS["Optimal"]}
    rows = []
    for c, (uni, bi) in S.items():
        U = sum(uni.values())
        for name, lay in lays.items():
            fl = np.zeros(8)
            for ch, n in uni.items():
                fl[finger(lay[ch])] += 100 * n / U
            row = {"korpus": c, "düzülüş": name}
            row.update({FNAME[i]: round(float(fl[i]), 2) for i in range(8)})
            stretch = sum(n for ch, n in uni.items() if lay[ch] in ((0, 10), (0, 11), (1, 10))) * 100 / U
            row.update({"çeçələlər %": round(float(fl[0] + fl[7]), 2), "şəhadətlər %": round(float(fl[3] + fl[4]), 2),
                        "uzanma düymələri ([ ] ') %": round(float(stretch), 2),
                        "ən yüklü barmaq": FNAME[int(fl.argmax())], "ən yüklü barmaq %": round(float(fl.max()), 2)})
            rows.append(row)
    write("ergonomics.csv", rows)


# ------------------------------------------------------------------------------------- ABŞ QWERTY
def us_qwerty():
    us = from_rows("qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,.")
    shared = [ch for ch in LETTERS if ch in us]
    same = [ch for ch in shared if QUERTY_AZ[ch] == us[ch]]
    at_w = next(ch for ch, pos in QUERTY_AZ.items() if pos == us["w"])
    rows = [{"ABŞ QWERTY ilə ortaq hərf": len(shared), "eyni yerdə": len(same), "W düyməsində": at_w,
             "Azərbaycan əlifbasında olmayan ingilis hərfi": " ".join(ch for ch in "abcdefghijklmnopqrstuvwxyz" if ch not in LETTERS)}]
    print(rows[0])
    write("us_qwerty.csv", rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    S = stats()
    us_qwerty()
    cost_b_scenarios(S)
    candidates(S)
    ergonomics(S)
    matched_loads(S)
    continuations()
    c_count_fill(S)
    cost_b_scenarios_layouts(S)
    matched_tolerance(S)



# ------------------------------------------------- yeddinci tur: C-nin tezliyə uyğun doldurulması
def c_count_fill(S):
    """Xam C-də n < N_MIN xanalar adətən tezlikdən asılı olmayan modellə doldurulur. Burada log(n) əmsallı model
    (fit_practice_neutral ilə eyni uyğunlaşdırma) hər xananı öz sayı ilə proqnozlaşdırır: (a) öz n-i ilə
    (uyğunlaşdırma aralığından aşağı ekstrapolyasiya), (b) n-i N_MIN-dən aşağı salmadan (ehtiyatlı)."""
    import dhakal_cost as dc
    hist = dc.load_hist()[0]
    n, med = dc.medians(hist)
    X = dc.design()
    obs = n >= dc.N_MIN
    Xf = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
    w = np.sqrt(np.minimum(n[obs], dc.W_CAP))
    coef, *_ = np.linalg.lstsq(Xf[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
    TC = dc.fit_matrix(n, med, dc.N_MIN)[0]
    mats = {"xam C (indiki)": TC}
    for label, cnt in (("tezliyə uyğun, öz n", np.maximum(n, 1)), ("tezliyə uyğun, n ≥ N_MIN", np.maximum(n, dc.N_MIN))):
        Xg = Xf.copy()
        Xg[..., -1] = np.log(cnt)
        mats[label] = np.where(obs, med, np.exp(Xg @ coef))
    lays = {"QÜERTY-Az": LAYOUTS["QÜERTY-Az"], "PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+3": qwerty_k(3), "QÜERTY+6": LAYOUTS["QÜERTY+6"],
            "Eyni əl +6": dc.layouts()["Eyni əl +6"], "Optimal": LAYOUTS["Optimal"]}
    rows = []
    for c, (uni, bi) in S.items():
        F = bigram_matrix(bi)
        for label, M in mats.items():
            row = {"korpus": c, "variant": label}
            row.update({f"{k} (ms)": round(cost(to_perm(L), F, M), 2) for k, L in lays.items()})
            rows.append(row)
            print("  ".join(f"{a}: {b}" for a, b in row.items()))
    write("cost_c_countfill.csv", rows)


def cost_b_scenarios_layouts(S):
    """B ssenarilərində düzülüşlərin mütləq xərci (ms): QÜERTY-Az, PÜŞUD, QÜERTY+3, QÜERTY+6, eyni əl +6."""
    import dhakal_cost as dc
    D = key_matrix()
    alt = np.array([[hand(pi) != hand(pj) for pj in POS] for pi in POS])
    off = ~np.eye(NL, dtype=bool)
    gap0 = float(D[alt].mean() - D[~alt & off].mean())
    lays = {"QÜERTY-Az": LAYOUTS["QÜERTY-Az"], "PÜŞUD": LAYOUTS["PÜŞUD"], "QÜERTY+3": qwerty_k(3), "QÜERTY+6": LAYOUTS["QÜERTY+6"],
            "Eyni əl +6": dc.layouts()["Eyni əl +6"]}
    rows = []
    for label, d in [("transkripsiya olunmuş B", gap0)] + DHAKAL_SCENARIOS + [("fərq yoxdur", 0.0)]:
        D2 = D + (d - gap0) * alt
        for c, (uni, bi) in S.items():
            F = bigram_matrix(bi)
            row = {"ssenari": label, "alternasiya − eyni əl (ms)": round(d, 1), "korpus": c}
            row.update({f"{k} (ms)": round(cost(to_perm(L), F, D2), 2) for k, L in lays.items()})
            rows.append(row)
    write("cost_b_scenarios_layouts.csv", rows)


def matched_tolerance(S):
    """PÜŞUD üçün yük tolerantlığına həssaslıq: ±0,5, ±1, ±2 faiz bəndi. Hər biri üçün 4 zəncir × 250 nümunə
    (median SFB) və 4 SA işi (ən aşağı SFB)."""
    global TOL
    uni, bi = S["kitab"]
    U = sum(uni.values())
    u = np.array([uni.get(ch, 0) / U for ch in LETTERS])
    F = bigram_matrix(bi)
    p0 = to_perm(LAYOUTS["PÜŞUD"])
    target = load_vec(p0, u)
    s0 = sfb_parts(p0, F)[0]
    rows = []
    for tol in (0.5, 1.0, 2.0):
        def ok(p, tol=tol):
            return bool(np.all(np.abs(load_vec(p, u) - target) <= tol))
        rng = np.random.default_rng(SEED + 7)
        ch = [_chain(p0, ok, F, rng, 250) for _ in range(4)]
        sf = np.array([x for c in ch for x, _ in c[0]])
        sa = [_sa_min(p0, s0, ok, F, np.random.default_rng(SEED + 70 + i)) for i in range(4)]
        rows.append({"tolerantlıq (faiz bəndi)": tol, "təsadüfi: SFB median %": round(float(np.median(sf)), 2),
                     "PÜŞUD-dan yüksək SFB payı %": round(100 * float((sf >= s0).mean()), 2),
                     "ən aşağı SFB (SA, 4 iş) %": round(min(x for x, _ in sa), 2), "n": len(sf)})
        print(rows[-1])
    write("matched_tolerance.csv", rows)


if __name__ == "__main__":
    main()
