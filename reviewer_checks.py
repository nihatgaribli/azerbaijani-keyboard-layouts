#!/usr/bin/env python3
"""Beşli rəyin (06.12.2026, docs/review/five_reviewers_2026-12-06.md) tələb etdiyi əlavə yoxlamalar.

Çıxışlar (results/):
  cost_a_decomposition.csv — xərc A-nın komponentləri (baza səy, eyni əl, SFB, sıra sıçrayışı) və PÜŞUD − QÜERTY+6 fərqinin bölgüsü
  cost_a_breakeven.csv     — QÜERTY+6 ilə PÜŞUD-un bərabərləşdiyi SFB cəzası (SH × RJ şəbəkəsi üzrə, xətti, dəqiq)
  greedy_rederived.csv     — 27 çəki kombinasiyasının hər birində acgöz +6 yenidən seçilir və qiymətləndirilir
  cost_b_alternation.csv   — xərc B-də alternasiya xanalarına (Salthouse-dan törədilmiş) sürüşmə/miqyas: bərabərləşmə nöqtəsi
  cost_c_extra.csv         — xərc C: n_min həssaslığı, müşahidə xanalarında məşq düzəlişi, düymə səviyyəsində məşq,
                             xanalar üzrə bootstrap (QÜERTY+6 − PÜŞUD üçün 95% interval)
  gap_closed_all.csv       — QÜERTY+6-nın bağladığı fərq bütün xərc modellərində; acgözün ən yaxşı 6-ya nisbəti hər korpusda
  layout_metrics_extra.csv — ev mövqeyi payı (8 düymə), mərkəz sütun payı, LSB, məsafə ilə çəkilmiş SFB, içəri/çölə
                             bigram rolları, ABŞ QWERTY ilə ziddiyyət (yeri fərqli olan ingilis hərflərinin basma payı)
  sfs_top_trigrams.csv     — hər düzülüşdə ən tez-tez rast gələn eyni barmaq skipgramları (kitab)
  qap_bounds.csv           — Gilmore–Lawler aşağı sərhədi: tapılmış ən yaxşı A və B düzülüşlərinin optimallıq boşluğu
                             (ən yaxşı / sərhəd − 1; optimum ≥ sərhəd olduğu üçün məxrəc sərhəddir)
  sfs_summary.csv          — SFS-lərin mənşəyi: sait–samit–sait payı, ən çox SFS olan barmaq
  class_alternation.csv    — A/B/M/S bigram siniflərində əl alternasiyası QÜERTY-Az və QÜERTY+6-da (H1-in qarışıqlığı)
İstifadə: python reviewer_checks.py   (16 nüvədə ~5 dəq; dhakal_cost.py, learning_burden.py, sa_measured.py,
kswap_optimal.py nəticələrindən sonra işlədilir)
"""
import collections
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import kbd_eval  # noqa: E402
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, SWAPS  # noqa: E402
from kbd_eval import POS, QUERTY_AZ, base_effort, finger, hand, load_stats  # noqa: E402

SEED = 42
GRID_SFB, GRID_SH, GRID_RJ = (1.0, 3.0, 5.0), (0.0, 0.3, 0.6), (0.0, 1.5, 3.0)
BOOT_C = 500
US_QWERTY = kbd_eval.from_rows("qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,.")
HOME8 = {(1, 0), (1, 1), (1, 2), (1, 3), (1, 6), (1, 7), (1, 8), (1, 9)}
STAGGER = {0: 0.0, 1: 0.25, 2: 0.75}


def write(name, rows):
    with open(os.path.join(RESULTS, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"Yazıldı: results/{name} ({len(rows)} sətir)")


def all_layouts():
    from dhakal_cost import layouts
    return layouts()      # əsas 4 + "Eyni əl +6" + "Optimal (B)"


def stats():
    return {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}


# ---------------------------------------------------------------------------------------------- xərc A
def a_components(layout, uni, bi):
    """kbd_eval.score ilə eyni: score = baza + SH·m_sh + SFB·m_sfb + RJ·m_rj (m — bigram kütləsi payı)."""
    U, B = sum(uni.values()), sum(bi.values())
    base = sum(n * base_effort(layout[ch]) for ch, n in uni.items()) / U
    m_sh = m_sfb = m_rj = 0.0
    for (a, b), n in bi.items():
        pa, pb = layout[a], layout[b]
        if hand(pa) != hand(pb):
            continue
        m_sh += n
        if a != b and finger(pa) == finger(pb):
            m_sfb += n
        if abs(pa[0] - pb[0]) == 2:
            m_rj += n
    return base, m_sh / B, m_sfb / B, m_rj / B


def cost_a(comp, sfb=kbd_eval.SFB_PEN, sh=kbd_eval.SAME_HAND_PEN, rj=kbd_eval.ROW_JUMP_PEN):
    base, m_sh, m_sfb, m_rj = comp
    return base + sh * m_sh + sfb * m_sfb + rj * m_rj


def cost_a_checks(S, lays):
    dec, be = [], []
    for c, (uni, bi) in S.items():
        comp = {n: a_components(lays[n], uni, bi) for n in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+6", "Optimal")}
        for n, (base, m_sh, m_sfb, m_rj) in comp.items():
            tot = cost_a(comp[n])
            assert abs(tot - kbd_eval.score(lays[n], uni, bi)) < 1e-9
            dec.append({"korpus": c, "düzülüş": n, "baza səy": round(base, 4),
                        "eyni əl (0,3 × pay)": round(kbd_eval.SAME_HAND_PEN * m_sh, 4),
                        "SFB (3 × pay)": round(kbd_eval.SFB_PEN * m_sfb, 4),
                        "sıra sıçrayışı (1,5 × pay)": round(kbd_eval.ROW_JUMP_PEN * m_rj, 4), "xərc A": round(tot, 4)})
        q, p = comp["QÜERTY+6"], comp["PÜŞUD"]
        d = [p[0] - q[0], kbd_eval.SAME_HAND_PEN * (p[1] - q[1]), kbd_eval.SFB_PEN * (p[2] - q[2]),
             kbd_eval.ROW_JUMP_PEN * (p[3] - q[3])]
        tot = sum(d)
        dec.append({"korpus": c, "düzülüş": "PÜŞUD − QÜERTY+6", "baza səy": round(d[0], 4), "eyni əl (0,3 × pay)": round(d[1], 4),
                    "SFB (3 × pay)": round(d[2], 4), "sıra sıçrayışı (1,5 × pay)": round(d[3], 4), "xərc A": round(tot, 4),
                    "SFB payı fərqdə %": round(100 * d[2] / tot, 1)})
        # bərabərləşmə SFB cəzası: q(sfb) = p(sfb) — xətti tənlik
        for sh in GRID_SH:
            for rj in GRID_RJ:
                num = (q[0] - p[0]) + sh * (q[1] - p[1]) + rj * (q[3] - p[3])
                den = p[2] - q[2]
                row = {"korpus": c, "SAME_HAND_PEN": sh, "ROW_JUMP_PEN": rj,
                       "bərabərləşmə SFB_PEN (QÜERTY+6 = PÜŞUD)": round(num / den, 3)}
                for sfb in (0.0, 0.5, 1.0):
                    row[f"PÜŞUD − QÜERTY+6, SFB={sfb}"] = round(cost_a(p, sfb, sh, rj) - cost_a(q, sfb, sh, rj), 4)
                be.append(row)
    write("cost_a_decomposition.csv", dec)
    write("cost_a_breakeven.csv", be)


def _greedy_job(args):
    sfb, sh, rj = args
    kbd_eval.SFB_PEN, kbd_eval.SAME_HAND_PEN, kbd_eval.ROW_JUMP_PEN = sfb, sh, rj
    uni, bi = load_stats(os.path.join(DATA, CORPORA["kitab"]))
    top = collections.Counter(dict(bi.most_common(600)))
    _, steps = kbd_eval.greedy_swaps(uni, top, QUERTY_AZ, 6)
    return args, [(a, b) for a, b, _ in steps]


def greedy_rederived(S, lays):
    from analysis import apply_swaps
    from sa_measured import bigram_matrix, cost, key_matrix, to_perm
    D = key_matrix()
    jobs = [(a, b, c) for a in GRID_SFB for b in GRID_SH for c in GRID_RJ]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(_greedy_job, jobs))
    ours = {frozenset(s) for s in SWAPS}
    rows = []
    for (sfb, sh, rj), steps in res:
        g = apply_swaps(QUERTY_AZ, steps)
        row = {"SFB_PEN": sfb, "SAME_HAND_PEN": sh, "ROW_JUMP_PEN": rj, "dəyişmələr": " ".join(f"{a}↔{b}" for a, b in steps),
               "QÜERTY+6 ilə ortaq": sum(frozenset(s) in ours for s in steps)}
        for c, (uni, bi) in S.items():
            F = bigram_matrix(bi)
            ca = {n: cost_a(a_components(L, uni, bi), sfb, sh, rj) for n, L in (("g", g), ("p", lays["PÜŞUD"]))}
            row[f"{c}: acgöz +6 < PÜŞUD (A, bu çəkilərlə)"] = ca["g"] < ca["p"]
            row[f"{c}: B acgöz +6 (ms)"] = round(cost(to_perm(g), F, D), 2)
            row[f"{c}: B acgöz +6 < PÜŞUD"] = cost(to_perm(g), F, D) < cost(to_perm(lays["PÜŞUD"]), F, D)
        rows.append(row)
    write("greedy_rederived.csv", rows)


# ---------------------------------------------------------------------------------------------- xərc B
def cost_b_alternation(S, lays):
    from sa_measured import LETTERS, bigram_matrix, key_matrix, to_perm
    D = key_matrix()
    alt = np.array([[hand(pi) != hand(pj) for pj in POS] for pi in POS])
    rows = []
    for c, (uni, bi) in S.items():
        F = bigram_matrix(bi)
        part = {}
        for n in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+6", "Optimal"):
            p = to_perm(lays[n])
            Dp, Ap = D[np.ix_(p, p)], alt[np.ix_(p, p)]
            part[n] = (float((F * Dp * ~Ap).sum()), float((F * Dp * Ap).sum()), float((F * Ap).sum()))
        q, pu = part["QÜERTY+6"], part["PÜŞUD"]
        diff = (pu[0] + pu[1]) - (q[0] + q[1])
        d_alt_mass = q[2] - pu[2]
        rows.append({"korpus": c, "B PÜŞUD − QÜERTY+6 (ms)": round(diff, 3),
                     "eyni əl xanalarından (ölçülmüş)": round(pu[0] - q[0], 3),
                     "alternasiya xanalarından (törədilmiş)": round(pu[1] - q[1], 3),
                     "alternasiya kütləsi: QÜERTY+6 − PÜŞUD (faiz bəndi)": round(100 * d_alt_mass, 2),
                     "orta alternasiya xanası (ms)": round(float(D[alt].mean()), 1),
                     "orta eyni əl xanası, i ≠ j (ms)": round(float(D[~alt & ~np.eye(32, dtype=bool)].mean()), 1),
                     # bütün alternasiya xanalarına +δ ms: fərq diff − δ·Δkütlə; bərabərləşmə δ*
                     "bərabərləşmə: alternasiya xanalarına + δ (ms)": round(diff / d_alt_mass, 1),
                     # alternasiya xanalarını λ dəfə: fərq (pu0 − q0) + λ(pu1 − q1)
                     "bərabərləşmə: alternasiya xanaları × λ": round(-(pu[0] - q[0]) / (pu[1] - q[1]) if pu[1] != q[1] else float("nan"), 3)})
    write("cost_b_alternation.csv", rows)


# ---------------------------------------------------------------------------------------------- xərc C
def _key_neutral_design(n):
    """Düymə effektləri əvəzinə həndəsə (sıra, barmaq) + düymə tezliyi (ingilis məşqi) + cüt tezliyi."""
    from dhakal_cost import design
    X0 = design()[..., 64:]                       # eyni əl, eyni barmaq, eyni düymə, |Δsıra|, |Δsütun|
    keyf = np.log(np.maximum(n.sum(0) + n.sum(1), 1))
    G = np.zeros((32, 32, 2 * (3 + 8)))
    for i, pi in enumerate(POS):
        for j, pj in enumerate(POS):
            G[i, j, pi[0]] = 1
            G[i, j, 3 + finger(pi)] = 1
            G[i, j, 11 + pj[0]] = 1
            G[i, j, 14 + finger(pj)] = 1
    lf = np.stack([np.repeat(keyf[:, None], 32, 1), np.repeat(keyf[None, :], 32, 0)], -1)
    return np.concatenate([G, X0, lf, np.log(np.maximum(n, 1))[..., None]], axis=2), keyf


def _wls(X, y, w):
    coef, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    return coef


def c_variants(n, med, n_min):
    from dhakal_cost import W_CAP, fit_matrix, fit_practice_neutral
    obs = n >= n_min
    w = np.sqrt(np.minimum(n[obs], W_CAP))
    raw, _, _ = fit_matrix(n, med, n_min)
    adj, beta, _ = fit_practice_neutral(n, med, n_min)
    nref = np.median(n[obs])
    adj_obs = np.where(obs, med * np.exp(-beta * (np.log(np.maximum(n, 1)) - np.log(nref))), adj)
    Xk, keyf = _key_neutral_design(n)
    coef = _wls(Xk[obs], np.log(med[obs]), w)
    Xp = Xk.copy()
    Xp[..., -3] = np.median(keyf)
    Xp[..., -2] = np.median(keyf)
    Xp[..., -1] = np.log(nref)
    keyneutral = np.exp(Xp @ coef)
    return {"xam C": raw, "məşqsiz C (model)": adj, "məşqsiz C (müşahidə xanaları + model)": adj_obs,
            "məşqsiz C (düymə tezliyi də)": keyneutral}


def _boot_c(args):
    seed, n, med, Fs, perms = args
    from dhakal_cost import N_MIN, W_CAP, design
    rng = np.random.default_rng(seed)
    obs_idx = np.argwhere(n >= N_MIN)
    pick = obs_idx[rng.integers(0, len(obs_idx), len(obs_idx))]
    X = design()
    Xf = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
    rows, cols = pick[:, 0], pick[:, 1]
    w = np.sqrt(np.minimum(n[rows, cols], W_CAP))
    coef = _wls(Xf[rows, cols], np.log(med[rows, cols]), w)
    Xf[..., -1] = np.log(np.median(n[n >= N_MIN]))
    T = np.exp(Xf @ coef)
    return [float((F * T[np.ix_(perms["PÜŞUD"], perms["PÜŞUD"])]).sum() - (F * T[np.ix_(perms["QÜERTY+6"], perms["QÜERTY+6"])]).sum())
            for F in Fs]


def cost_c_extra(S, lays):
    from dhakal_cost import N_MIN_GRID, load_hist, medians
    from sa_measured import bigram_matrix, to_perm
    n, med = medians(load_hist()[0])
    Fs = {c: bigram_matrix(bi) for c, (_, bi) in S.items()}
    perms = {k: to_perm(v) for k, v in lays.items()}
    rows = []
    for n_min in N_MIN_GRID:
        V = c_variants(n, med, n_min)
        for vname, T in V.items():
            for c, F in Fs.items():
                val = {k: float((F * T[np.ix_(p, p)]).sum()) for k, p in perms.items()}
                rows.append({"n_min": n_min, "variant": vname, "korpus": c,
                             **{f"{k} (ms)": round(v, 2) for k, v in val.items()},
                             "PÜŞUD − QÜERTY+6 (ms)": round(val["PÜŞUD"] - val["QÜERTY+6"], 2),
                             "QÜERTY-Az − QÜERTY+6 (ms)": round(val["QÜERTY-Az"] - val["QÜERTY+6"], 2)})
    Flist = [Fs[c] for c in Fs]
    with ProcessPoolExecutor() as ex:
        boot = np.array(list(ex.map(_boot_c, [(SEED + b, n, med, Flist, perms) for b in range(BOOT_C)], chunksize=10)))
    for k, c in enumerate(Fs):
        rows.append({"n_min": 100, "variant": f"məşqsiz C (model), xanalar üzrə bootstrap ×{BOOT_C}", "korpus": c,
                     "PÜŞUD − QÜERTY+6 (ms)": round(float(np.median(boot[:, k])), 2),
                     "2,5%": round(float(np.percentile(boot[:, k], 2.5)), 2), "97,5%": round(float(np.percentile(boot[:, k], 97.5)), 2),
                     "PÜŞUD daha sürətli olan təkrarların payı": round(float(np.mean(boot[:, k] < 0)), 3)})
    write("cost_c_extra.csv", rows)
    return rows


# ---------------------------------------------------------------------------------------------- fərq və paylar
def gap_closed(S, lays, crows):
    from sa_measured import bigram_matrix, cost, key_matrix, to_perm
    D = key_matrix()
    best6 = {(r["korpus"], r["düzülüş"]): r for r in csv.DictReader(open(os.path.join(RESULTS, "kswap_best6.csv"), encoding="utf-8-sig"))}
    rows = []
    for c, (uni, bi) in S.items():
        F = bigram_matrix(bi)
        A = {k: kbd_eval.score(v, uni, bi) for k, v in lays.items()}
        B = {k: cost(to_perm(v), F, D) for k, v in lays.items()}
        row = {"korpus": c}
        for mname, M, opt in (("A", A, "Optimal"), ("B", B, "Optimal (B)")):
            row[f"{mname}: bağlanan fərq % (ən yaxşı {mname} düzülüşünə qədər)"] = round(100 * (M["QÜERTY-Az"] - M["QÜERTY+6"]) / (M["QÜERTY-Az"] - M[opt]), 1)
        for r in crows:
            if r["korpus"] == c and r["n_min"] == 100 and "bootstrap" not in r["variant"]:
                az, q = r["QÜERTY-Az (ms)"], r["QÜERTY+6 (ms)"]
                best = min(r["Optimal (ms)"], r["Optimal (B) (ms)"])
                row[f"{r['variant']}: bağlanan fərq % (Optimal və Optimal (B)-nin yaxşısına qədər)"] = round(100 * (az - q) / (az - best), 1)
        b6c = c
        g = float(best6[(b6c, "QÜERTY+6 (acgöz A)")]["xərc A"])
        b = float(best6[(b6c, "ən yaxşı 6 (A)")]["xərc A"])
        row["A: acgöz +6 ən yaxşı 6 (A) qazancının %-i"] = round(100 * (A["QÜERTY-Az"] - g) / (A["QÜERTY-Az"] - b), 1)
        gb = float(best6[(b6c, "QÜERTY+6 (acgöz A)")]["xərc B (ms)"])
        bb = float(best6[(b6c, "ən yaxşı 6 (A)")]["xərc B (ms)"])
        row["B: QÜERTY+6 − ən yaxşı 6 (A) (ms)"] = round(gb - bb, 2)
        row["A: QÜERTY+6 ən yaxşı 6 (A)-dan % yüksək"] = round(100 * (g - b) / b, 1)
        rows.append(row)
    write("gap_closed_all.csv", rows)


# ---------------------------------------------------------------------------------------------- yeni metriklər
def key_xy(p):
    return p[1] + STAGGER[p[0]], p[0]


def extra_metrics(S, lays):
    from trigram_metrics import inward
    rows = []
    eng = set("abcdefghijklmnopqrstuvxyz")
    for c, (uni, bi) in S.items():
        U, B = sum(uni.values()), sum(bi.values())
        for name, L in lays.items():
            home = sum(n for ch, n in uni.items() if L[ch] in HOME8) / U
            centre = sum(n for ch, n in uni.items() if L[ch][1] in (4, 5)) / U
            conflict_letters = sorted(ch for ch in L if ch in eng and L[ch] != US_QWERTY[ch])
            conflict = sum(uni[ch] for ch in conflict_letters) / U
            lsb = sfb = sfb_d = inw = outw = 0.0
            for (a, b), n in bi.items():
                pa, pb = L[a], L[b]
                if hand(pa) != hand(pb) or a == b:
                    continue
                fa, fb = finger(pa), finger(pb)
                if fa == fb:
                    sfb += n
                    (xa, ya), (xb, yb) = key_xy(pa), key_xy(pb)
                    sfb_d += n * np.hypot(xa - xb, ya - yb)
                    continue
                stretch = {pa[1], pb[1]} & {4, 5}
                if stretch and {fa, fb} & {2, 5} and abs(pa[1] - pb[1]) >= 2:
                    lsb += n
                if inward(fa, fb):
                    inw += n
                else:
                    outw += n
            rows.append({"korpus": c, "düzülüş": name, "ev mövqeyi (8 düymə) %": round(100 * home, 2),
                         "mərkəz sütunlar (T G B Y H N) %": round(100 * centre, 2), "LSB %": round(100 * lsb / B, 2),
                         "SFB %": round(100 * sfb / B, 2), "SFB orta məsafə (düymə)": round(sfb_d / sfb, 2) if sfb else 0,
                         "məsafə ilə çəkilmiş SFB (pay × məsafə)": round(100 * sfb_d / B, 2),
                         "içəri bigram rolu %": round(100 * inw / B, 2), "çölə bigram rolu %": round(100 * outw / B, 2),
                         "ABŞ QWERTY ilə ziddiyyət: basma %": round(100 * conflict, 2),
                         "ABŞ QWERTY ilə ziddiyyət: hərf sayı": len(conflict_letters),
                         "ziddiyyətli hərflər": "".join(conflict_letters)})
    write("layout_metrics_extra.csv", rows)


def sfs_top(lays):
    from trigram_metrics import load_trigrams
    tri = load_trigrams(os.path.join(DATA, CORPORA["kitab"]))
    T = sum(tri.values())
    rows, summ = [], []
    vow = set("aəıioöuüe")
    for name in ("QÜERTY-Az", "PÜŞUD", "QÜERTY+6"):
        L = lays[name]
        sel = [(t, n) for t, n in tri.items() if t[0] != t[2] and finger(L[t[0]]) == finger(L[t[2]])]
        tot = sum(n for _, n in sel)
        vv = sum(n for t, n in sel if t[0] in vow and t[2] in vow)
        vcv = sum(n for t, n in sel if t[0] in vow and t[2] in vow and t[1] not in vow)
        top_f = collections.Counter()
        for t, n in sel:
            top_f[finger(L[t[0]])] += n
        f0, fn = top_f.most_common(1)[0]
        summ.append({"düzülüş": name, "SFS % (trigramların)": round(100 * tot / T, 2),
                     "1-ci və 3-cü hərf sait (SFS-in %-i)": round(100 * vv / tot, 2),
                     "sait–samit–sait (SFS-in %-i)": round(100 * vcv / tot, 2),
                     "ən çox SFS olan barmaq": f0, "həmin barmağın payı (SFS-in %-i)": round(100 * fn / tot, 2)})
        for rank, (t, n) in enumerate(sorted(sel, key=lambda x: -x[1])[:15], 1):
            rows.append({"düzülüş": name, "sıra": rank, "trigram": "".join(t), "trigram payı %": round(100 * n / T, 3),
                         "SFS-in %-i": round(100 * n / tot, 2), "barmaq": finger(L[t[0]]),
                         "orta hərf o biri əldə": hand(L[t[1]]) != hand(L[t[0]]),
                         "1-ci və 3-cü hərf sait": t[0] in "aəıioöuüe" and t[2] in "aəıioöuüe"})
    write("sfs_top_trigrams.csv", rows)
    write("sfs_summary.csv", summ)


# ---------------------------------------------------------------------------------------------- QAP aşağı sərhədi
def gilmore_lawler(lin, F, D):
    """min_π Σ_i lin[i, π(i)] + Σ_{i,j} F[i,j] D[π(i), π(j)] üçün Gilmore–Lawler sərhədi (D simmetrik olmalıdır).
    Diaqonal (i = j) xətti hissəyə köçürülür; i ≠ j hissəsi ½ Σ_i Σ_{j≠i} (F_ij + F_ji) D və minimal skalyar hasil ilə."""
    n = F.shape[0]
    G = F + F.T
    L = lin + np.outer(np.diag(F), np.diag(D))
    for i in range(n):
        g = np.sort(np.delete(G[i], i))[::-1]
        for k in range(n):
            d = np.sort(np.delete(D[k], k))
            L[i, k] += 0.5 * float(g @ d)
    r, c = linear_sum_assignment(L)
    return float(L[r, c].sum())


def qap_bounds(S, lays):
    from sa_measured import bigram_matrix, cost, key_matrix, to_perm
    from sa_model import model_terms
    uni, bi = S["kitab"]
    F = bigram_matrix(bi)
    u, base, P = model_terms(uni)
    assert np.allclose(P, P.T)
    best_a = kbd_eval.score(lays["Optimal"], uni, bi)
    lb_a = gilmore_lawler(np.outer(u, base), F, P)
    D = key_matrix()
    Ds = (D + D.T) / 2
    best_b = cost(to_perm(lays["Optimal (B)"]), F, D)
    lb_b = gilmore_lawler(np.zeros((32, 32)), F, Ds)
    rows = [{"xərc": "A (model)", "tapılmış ən yaxşı": round(best_a, 5), "Gilmore–Lawler aşağı sərhədi": round(lb_a, 5),
             "boşluq % (ən çox)": round(100 * (best_a - lb_a) / lb_a, 2)},
            {"xərc": "B (ms)", "tapılmış ən yaxşı": round(best_b, 3), "Gilmore–Lawler aşağı sərhədi": round(lb_b, 3),
             "boşluq % (ən çox)": round(100 * (best_b - lb_b) / lb_b, 2)}]
    write("qap_bounds.csv", rows)


def class_alternation(S):
    """H1-in qarışıqlığı: A/B/M/S siniflərində əl alternasiyası QÜERTY-Az və QÜERTY+6-da (kitab, söz daxili bigram
    tezliyi ilə çəkilmiş). A sinfi QÜERTY-Az-da SFB olduğu üçün orada alternasiya tərifə görə 0%-dir."""
    from analyze_study import bigram_classes
    cls = bigram_classes()
    _, bi = S["kitab"]
    rows = []
    for k in "ABMS":
        tot = sum(n for b, n in bi.items() if b[0] != b[1] and cls(b[0] + b[1]) == k)
        row = {"sinif": k, "kitab payı %": round(100 * tot / sum(bi.values()), 2)}
        for name in ("QÜERTY-Az", "QÜERTY+6"):
            L = LAYOUTS[name]
            alt = sum(n for b, n in bi.items() if b[0] != b[1] and cls(b[0] + b[1]) == k and hand(L[b[0]]) != hand(L[b[1]]))
            row[f"alternasiya % ({name})"] = round(100 * alt / tot, 2)
        rows.append(row)
    write("class_alternation.csv", rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lays = all_layouts()
    S = stats()
    cost_a_checks(S, lays)
    greedy_rederived(S, lays)
    cost_b_alternation(S, lays)
    crows = cost_c_extra(S, lays)
    gap_closed(S, lays, crows)
    extra_metrics(S, lays)
    sfs_top(lays)
    qap_bounds(S, lays)
    class_alternation(S)


if __name__ == "__main__":
    main()
