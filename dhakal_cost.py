#!/usr/bin/env python3
"""Xərc modeli C: 136M Keystrokes məlumatından (Dhakal et al., CHI 2018) düymə cütü üzrə real yazı vaxtları.

1. İştirakçılar: LAYOUT = qwerty, FINGERS = 9-10 (on barmaqla yazanlar), KEYBOARD_TYPE ∈ {full, laptop}.
2. Hər test cümləsində ardıcıl iki basma (a, b) götürülür, əgər hər ikisi 32 hərf yerindən birinə
   düşürsə (QWERTY fiziki düymələri: q…], a…', z….; JavaScript keycode ilə). b-dən sonra Backspace
   gəlirsə (b çox güman ki, səhvdir), cüt atılır. IKI = PRESS_TIME(b) − PRESS_TIME(a), 1 ms-lik
   histoqramda saxlanılır (0 < IKI < IKI_MAX). Bu addım ağırdır (~16 GB mətn); nəticə
   data/dhakal_iki_hist.npz-də saxlanılır və növbəti dəfə yenidən hesablanmır (--rebuild ilə hesablanır).
3. Hər düymə cütü üçün median IKI → 32×32 matris T_C (POS sırası ilə, sa_measured.key_matrix kimi).
   Məlumat ingilis mətnindəndir, ona görə bəzi cütlər (məs. [ ] düymələri ilə) az müşahidə olunur;
   onlar aşağıda ayrıca işlənir.

Lisenziya: "free to use this data for non-commercial use in your own research or projects with
attribution to the authors" (readme.txt). Məlumat repoya əlavə edilmir (data/raw/136m/, .gitignore).

İstifadə: python dhakal_cost.py [--rebuild]
"""
import csv
import os
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from kbd_eval import POS, finger, hand  # noqa: E402

ZIP = os.path.join(ROOT, "data", "raw", "136m", "Keystrokes.zip")
CACHE = os.path.join(ROOT, "data", "dhakal_iki_hist.npz")
PREFIX = "Keystrokes/files/"
IKI_MAX = 2000          # ms; histoqramın yuxarı sərhədi (daha uzun fasilələr yazı deyil, düşünmədir)
BACKSPACE = 8

# QWERTY fiziki düymələri → kbd_eval.POS indeksi (JavaScript keycode). ";" Firefox-da 59-dur.
_ROWS = [[81, 87, 69, 82, 84, 89, 85, 73, 79, 80, 219, 221],          # q w e r t y u i o p [ ]
         [65, 83, 68, 70, 71, 72, 74, 75, 76, 186, 222],              # a s d f g h j k l ; '
         [90, 88, 67, 86, 66, 78, 77, 188, 190]]                      # z x c v b n m , .
KEY = {code: POS.index((r, c)) for r, row in enumerate(_ROWS) for c, code in enumerate(row)}
KEY[59] = KEY[186]
assert len(set(KEY.values())) == 32


def participants():
    with zipfile.ZipFile(ZIP) as z:
        lines = z.read(PREFIX + "metadata_participants.txt").decode("utf-8", "replace").splitlines()
    head = lines[0].split("\t")
    sel = []
    for ln in lines[1:]:
        r = dict(zip(head, ln.split("\t")))
        if r.get("LAYOUT") == "qwerty" and r.get("FINGERS") == "9-10" and r.get("KEYBOARD_TYPE") in ("full", "laptop"):
            sel.append(r["PARTICIPANT_ID"])
    return sel


def _work(ids):
    hist = np.zeros((32, 32, IKI_MAX), dtype=np.int64)
    used = 0
    with zipfile.ZipFile(ZIP) as z:
        for pid in ids:
            text = z.read(f"{PREFIX}{pid}_keystrokes.txt").decode("utf-8", "replace").splitlines()
            ks = []   # (bölmə, keycode, press)
            for ln in text[1:]:
                f = ln.split("\t")
                if len(f) < 9:
                    continue
                try:
                    ks.append((f[1], int(f[8]), int(f[5])))
                except ValueError:
                    continue
            n0 = hist.sum()
            for i in range(len(ks) - 1):
                (s1, c1, t1), (s2, c2, t2) = ks[i], ks[i + 1]
                if s1 != s2 or c1 not in KEY or c2 not in KEY:
                    continue
                if i + 2 < len(ks) and ks[i + 2][0] == s2 and ks[i + 2][1] == BACKSPACE:
                    continue
                d = t2 - t1
                if 0 < d < IKI_MAX:
                    hist[KEY[c1], KEY[c2], d] += 1
            used += hist.sum() > n0
    return hist, used


def build_hist():
    ids = participants()
    print(f"Seçilmiş iştirakçılar: {len(ids):,}")
    chunks = [ids[i::64] for i in range(64)]
    hist = np.zeros((32, 32, IKI_MAX), dtype=np.int64)
    used = 0
    with ProcessPoolExecutor() as ex:
        for h, u in ex.map(_work, chunks):
            hist += h
            used += u
    np.savez_compressed(CACHE, hist=hist, selected=len(ids), used=used)
    return hist, len(ids), used


def load_hist(rebuild=False):
    if rebuild or not os.path.exists(CACHE):
        return build_hist()
    d = np.load(CACHE)
    return d["hist"], int(d["selected"]), int(d["used"])


# ---- Skipgram vaxtları (üçüncü rəy, 06.11.2026) ----------------------------------------------------
# Ardıcıl üç basma (a, x, c): hər üçü 32 hərf yerindədir, c-dən sonra Backspace yoxdur; vaxt = PRESS(c) − PRESS(a).
CACHE_SKIP = os.path.join(ROOT, "data", "dhakal_skip_hist.npz")
SKIP_MAX = 3000


def _work_skip(ids):
    # [0]: orta düymə a ilə eyni əldə, [1]: o biri əldə
    hist = np.zeros((2, 32, 32, SKIP_MAX), dtype=np.int64)
    with zipfile.ZipFile(ZIP) as z:
        for pid in ids:
            ks = []
            for ln in z.read(f"{PREFIX}{pid}_keystrokes.txt").decode("utf-8", "replace").splitlines()[1:]:
                f = ln.split("\t")
                if len(f) < 9:
                    continue
                try:
                    ks.append((f[1], int(f[8]), int(f[5])))
                except ValueError:
                    continue
            for i in range(len(ks) - 2):
                (s1, c1, t1), (s2, c2, _), (s3, c3, t3) = ks[i], ks[i + 1], ks[i + 2]
                if not (s1 == s2 == s3) or c1 not in KEY or c2 not in KEY or c3 not in KEY:
                    continue
                if i + 3 < len(ks) and ks[i + 3][0] == s3 and ks[i + 3][1] == BACKSPACE:
                    continue
                d = t3 - t1
                if 0 < d < SKIP_MAX:
                    hist[int(hand(POS[KEY[c2]]) != hand(POS[KEY[c1]])), KEY[c1], KEY[c3], d] += 1
    return hist


def load_skip(rebuild=False):
    if rebuild or not os.path.exists(CACHE_SKIP):
        ids = participants()
        hist = np.zeros((2, 32, 32, SKIP_MAX), dtype=np.int64)
        with ProcessPoolExecutor() as ex:
            for h in ex.map(_work_skip, [ids[i::64] for i in range(64)]):
                hist += h
        np.savez_compressed(CACHE_SKIP, hist=hist)
        return hist
    return np.load(CACHE_SKIP)["hist"]


def skipgram_penalty(rebuild=False):
    """Eyni barmaqla (a ≠ c) skipgramın əlavə vaxtı: a→c intervalına log-xətti model (design() kovariatları,
    n ≥ N_MIN xanalar); 'eyni barmaq' əmsalı γ. Cərimə (ms) = müşahidə olunan SFS xanalarının median intervalı
    × (1 − e^(−γ)), yəni eyni barmaq olmasaydı nə qədər qısa olardı. Xam medianlar da qaytarılır."""
    split = load_skip(rebuild)
    hist = split.sum(axis=0)
    n, med = medians(hist)
    X = design()
    obs = n >= N_MIN
    w = np.sqrt(np.minimum(n[obs], W_CAP))
    coef, *_ = np.linalg.lstsq(X[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
    kind = np.zeros((32, 32), dtype="<U3")
    for i, pi in enumerate(POS):
        for j, pj in enumerate(POS):
            kind[i, j] = ("" if i == j else "alt" if hand(pi) != hand(pj) else "sfs" if finger(pi) == finger(pj) else "sh")

    def pooled(mask):
        c = hist[mask].sum(0).cumsum()
        return int(np.searchsorted(c, c[-1] / 2))
    raw = {k: pooled(kind == k) for k in ("sfs", "sh", "alt")}
    raw["non"] = pooled((kind == "sh") | (kind == "alt"))
    # SFS-lər orta düymənin əlinə görə (eyni əl / o biri əl)
    mid = {}
    for k, nm in ((0, "eyni əl"), (1, "o biri əl")):
        c = split[k][kind == "sfs"].sum(0).cumsum()
        mid[nm] = int(np.searchsorted(c, c[-1] / 2))
        c2 = split[k][(kind == "sh") | (kind == "alt")].sum(0).cumsum()
        mid[nm + ", qeyri-SFS"] = int(np.searchsorted(c2, c2[-1] / 2))
    gamma = float(coef[65])
    Xf = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
    coef_n, *_ = np.linalg.lstsq(Xf[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
    sfs_obs = obs & (kind == "sfs")
    pen = float(np.median(med[sfs_obs]) * (1 - np.exp(-gamma)))
    return {"skipgram sayı": int(n.sum()), "SFS xanaları (n ≥ N_MIN)": int(sfs_obs.sum()),
            "median SFS (ms)": raw["sfs"], "median eyni əl, fərqli barmaq (ms)": raw["sh"],
            "median əl növbələşməsi (ms)": raw["alt"], "median qeyri-SFS (ms)": raw["non"],
            "eyni barmaq əmsalı exp(γ)": round(float(np.exp(gamma)), 3),
            "eyni barmaq əmsalı, log n ilə": round(float(np.exp(coef_n[65])), 3), "SFS cəriməsi (ms)": round(pen, 1),
            "median SFS, orta düymə eyni əldə (ms)": mid["eyni əl"], "median SFS, orta düymə o biri əldə (ms)": mid["o biri əl"],
            "median qeyri-SFS, orta düymə eyni əldə (ms)": mid["eyni əl, qeyri-SFS"],
            "median qeyri-SFS, orta düymə o biri əldə (ms)": mid["o biri əl, qeyri-SFS"],
            **middle_hand_control(split)}


def middle_hand_control(split):
    """Beşinci rəy: eyni barmaq effekti orta düymənin əlindən ayrılır. İki yol: (1) yalnız orta düyməsi o biri əldə
    olan skipgramlar (və ayrıca eyni əldə olanlar) üzrə ayrıca reqressiya; (2) iki qrup birlikdə, orta düymənin əli
    üçün indikatorla. Kovariatlar design() ilə eynidir; xanalar n ≥ N_MIN."""
    X = design()
    out = {}
    Xs, ys, ws = [], [], []
    for k, nm in ((0, "orta eyni əldə"), (1, "orta o biri əldə")):
        n, med = medians(split[k])
        obs = n >= N_MIN
        w = np.sqrt(np.minimum(n[obs], W_CAP))
        coef, *_ = np.linalg.lstsq(X[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
        out[f"eyni barmaq əmsalı, yalnız {nm}"] = round(float(np.exp(coef[65])), 3)
        Xk = np.concatenate([X[obs], np.full((int(obs.sum()), 1), float(k))], axis=1)
        Xs.append(Xk), ys.append(np.log(med[obs])), ws.append(w)
    Xa, ya, wa = np.concatenate(Xs), np.concatenate(ys), np.concatenate(ws)
    coef, *_ = np.linalg.lstsq(Xa * wa[:, None], ya * wa, rcond=None)
    out["eyni barmaq əmsalı, orta düymənin əli nəzarətdə"] = round(float(np.exp(coef[65])), 3)
    out["orta düymə o biri əldə əmsalı"] = round(float(np.exp(coef[-1])), 3)
    return out


def medians(hist):
    n = hist.sum(axis=2)
    cum = hist.cumsum(axis=2)
    med = np.full((32, 32), np.nan)
    for i in range(32):
        for j in range(32):
            if n[i, j]:
                med[i, j] = int(np.searchsorted(cum[i, j], n[i, j] / 2))
    return n, med


def design():
    """Hər xana (i, j) üçün xüsusiyyətlər: birinci düymənin effekti (32), ikinci düymənin effekti (32),
    eyni əl, eyni barmaq (i ≠ j), eyni düymə, eyni əldə |Δsıra| və |Δsütun|. log(median IKI) bunlara xətti."""
    X = np.zeros((32, 32, 64 + 5))
    for i, pi in enumerate(POS):
        for j, pj in enumerate(POS):
            x = X[i, j]
            x[i] = 1
            x[32 + j] = 1
            if hand(pi) == hand(pj):
                x[64] = 1
                x[65] = (i != j) and finger(pi) == finger(pj)
                x[66] = i == j
                x[67] = abs(pi[0] - pj[0])
                x[68] = abs(pi[1] - pj[1])
    return X


def fit_matrix(n, med, n_min):
    """n ≥ n_min olan xanalara çəkili (çəki = min(n, W_CAP)) ən kiçik kvadratlar, log(ms) şkalasında.
    Qaytarır: müşahidə/model qarışıq matris, tam model matrisi, model proqnozu olan xanaların maskası."""
    X = design()
    obs = n >= n_min
    w = np.sqrt(np.minimum(n[obs], W_CAP))
    A = X[obs] * w[:, None]
    y = np.log(med[obs]) * w
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    model = np.exp(X @ coef)
    mixed = np.where(obs, med, model)
    return mixed, model, ~obs


def fit_practice_neutral(n, med, n_min):
    """İngilis mətnində məşq effektindən təmizlənmiş matris. Modelə log(n) əlavə olunur (n — həmin düymə
    cütünün məlumatdakı sayı, yəni ingilis yazısında nə qədər tez-tez basıldığı); proqnozda log(n) bütün
    xanalar üçün eyni (müşahidə olunan xanaların median n-i) götürülür. Qaytarır: matris, β(log n)."""
    X = design()
    obs = n >= n_min
    Xf = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
    w = np.sqrt(np.minimum(n[obs], W_CAP))
    coef, *_ = np.linalg.lstsq(Xf[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
    # β-nın standart xətası (çəkili ən kiçik kvadratlar, qalıq dispersiyası ilə)
    A = Xf[obs] * w[:, None]
    res = np.log(med[obs]) * w - A @ coef
    dof = A.shape[0] - np.linalg.matrix_rank(A)
    cov = np.linalg.pinv(A.T @ A) * (res @ res) / dof
    se = float(np.sqrt(cov[-1, -1]))
    Xf[..., -1] = np.log(np.median(n[obs]))
    return np.exp(Xf @ coef), float(coef[-1]), se


def group_key(i, j):
    """Boşluq doldurmanın sadə qrupları: əl (eyni/fərqli), eyni barmaq, eyni düymə, |Δsıra|."""
    pi, pj = POS[i], POS[j]
    if hand(pi) != hand(pj):
        return ("alt",)
    return ("same", i == j, finger(pi) == finger(pj), abs(pi[0] - pj[0]))


def impute_variants(n, med, n_min, D_B, pairA):
    """Xam C üçün müxtəlif doldurma üsulları (müşahidə olunan xanalar həmişə eyni qalır)."""
    obs = n >= n_min
    out = {"reqressiya modeli": fit_matrix(n, med, n_min)[0]}
    out["müşahidələrin medianı"] = np.where(obs, med, np.median(med[obs]))
    grp = {}
    for i in range(32):
        for j in range(32):
            if obs[i, j]:
                grp.setdefault(group_key(i, j), []).append(med[i, j])
    g = np.array([[np.mean(grp.get(group_key(i, j), [np.median(med[obs])])) for j in range(32)] for i in range(32)])
    out["qrup ortası (əl/barmaq/sıra)"] = np.where(obs, med, g)
    for name, x in (("xərc A-dan xətti proqnoz", pairA), ("xərc B-dən xətti proqnoz", D_B)):
        a, b = np.polyfit(x[obs], med[obs], 1)
        out[name] = np.where(obs, med, a * x + b)
    return out


def stratified(n, med, n_min, n_strata=10):
    """Modeldən asılı olmayan yoxlama: müşahidə olunan xanalar ingilis tezliyinə (log n) görə on dəciləyə
    bölünür, hər xananın IKI-si öz dəciləsinin medianına bölünür. Doldurma yoxdur: düzülüşün yalnız
    müşahidə olunan xanalara düşən bigramları ortalanır (əhatə ayrıca verilir)."""
    obs = n >= n_min
    ln = np.log(n[obs])
    edges = np.quantile(ln, np.linspace(0, 1, n_strata + 1))
    s = np.clip(np.searchsorted(edges, np.log(np.maximum(n, 1)), side="right") - 1, 0, n_strata - 1)
    norm = np.full((32, 32), np.nan)
    for k in range(n_strata):
        m = obs & (s == k)
        norm[m] = med[m] / np.median(med[m])
    return norm, obs


W_CAP = 10_000
N_MIN = 100                      # əsas variant
N_MIN_GRID = [50, 100, 500]      # həssaslıq


def layouts():
    """Qiymətləndirilən düzülüşlər: əsas 4, eyni əl +6 (learning_burden.csv) və ölçülmüş Optimal (B)."""
    from analysis import LAYOUTS, RESULTS, apply_swaps
    from kbd_eval import QUERTY_AZ, from_rows
    lays = dict(LAYOUTS)
    with open(os.path.join(RESULTS, "learning_burden.csv"), encoding="utf-8-sig") as f:
        sh = next(r["dəyişmələr"] for r in csv.DictReader(f) if r["seriya"] == "acgöz, eyni əl" and r["k"] == "6")
    lays["Eyni əl +6"] = apply_swaps(QUERTY_AZ, [tuple(s.split("↔")) for s in sh.split("+")])
    with open(os.path.join(RESULTS, "sa_measured_layouts.txt"), encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = lines.index("Optimal (ölçülmüş):")
    lays["Optimal (B)"] = from_rows(*(ln.replace(" ", "") for ln in lines[i + 1:i + 4]))
    return lays


def main():
    from scipy.stats import spearmanr

    from analysis import CORPORA, DATA, RESULTS
    from kbd_eval import QUERTY_AZ, load_stats
    from robustness import N_LAY, SEED
    from sa_measured import NL, bigram_matrix, cost, key_matrix, to_perm
    from sa_model import model_terms

    sys.stdout.reconfigure(encoding="utf-8")
    hist, sel, used = load_hist("--rebuild" in sys.argv)
    n, med = medians(hist)
    print(f"İştirakçılar: seçilmiş {sel:,}, məlumat verən {used:,}; düymə cütü (IKI) sayı {int(n.sum()):,}")
    for thr in (10, 100, 500):
        print(f"  n < {thr}: {int((n < thr).sum())} xana (1024-dən)")

    T, model, imp = fit_matrix(n, med, N_MIN)
    ok = ~imp
    err = np.abs(model[ok] - med[ok])
    print(f"Model (n ≥ {N_MIN}, {int(ok.sum())} xana): median |model − müşahidə| = {np.median(err):.1f} ms, "
          f"90-cı persentil {np.percentile(err, 90):.1f} ms; Spearman ρ = {spearmanr(model[ok], med[ok]).statistic:.3f}")

    neutral, practice = {}, []
    for nm in (N_MIN, 500):
        neutral[nm], beta, se = fit_practice_neutral(n, med, nm)
        f10 = np.exp(beta * np.log(10))
        lo, hi = np.exp((beta - 1.96 * se) * np.log(10)), np.exp((beta + 1.96 * se) * np.log(10))
        practice.append({"n_min": nm, "β (log n)": round(beta, 4), "SE": round(se, 4),
                         "IKI nisbəti, n × 10": round(f10, 3), "95% CI aşağı": round(lo, 3), "95% CI yuxarı": round(hi, 3)})
        print(f"Məşq effekti (n_min={nm}): β(log n) = {beta:.4f} (SE {se:.4f}); cüt 10 dəfə tez-tez olanda "
              f"IKI × {f10:.3f} [{lo:.3f}, {hi:.3f}]; kovariatlar: düymə effektləri, eyni əl, eyni barmaq, eyni düymə, |Δsıra|, |Δsütun|")

    lays = layouts()
    perms = {k: to_perm(v) for k, v in lays.items()}
    D_B = key_matrix()
    _, base, Pa0 = model_terms(load_stats(os.path.join(DATA, CORPORA["kitab"]))[0])
    pairA = base[None, :] + Pa0          # xərc A-nın düymə cütü üzrə hissəsi (ikinci düymənin baza səyi + cəza)
    imps = impute_variants(n, med, N_MIN, D_B, pairA)
    strat, obs_s = stratified(n, med, N_MIN)
    stats = {c: load_stats(os.path.join(DATA, f)) for c, f in CORPORA.items()}
    rows = []
    for corpus, (uni, bi) in stats.items():
        F = bigram_matrix(bi)
        print(f"\n{corpus}:")
        for name, p in perms.items():
            P = np.zeros((NL, NL), dtype=bool)
            P[:] = imp[np.ix_(p, p)]
            row = {"korpus": corpus, "düzülüş": name,
                   "C (ms)": round(cost(p, F, T), 2),
                   "C, yalnız model (ms)": round(cost(p, F, model), 2),
                   "B (ms)": round(cost(p, F, D_B), 2),
                   "model xanalarına düşən bigram %": round(100 * float((F * P).sum()), 2)}
            for nm in N_MIN_GRID:
                row[f"C, n_min={nm} (ms)"] = round(cost(p, F, fit_matrix(n, med, nm)[0]), 2)
            for nm, M in neutral.items():
                row[f"C məşqsiz, n_min={nm} (ms)"] = round(cost(p, F, M), 2)
            for nm_i, M in imps.items():
                row[f"C, doldurma: {nm_i} (ms)"] = round(cost(p, F, M), 2)
            Fo = F * obs_s[np.ix_(p, p)]
            row["strata yoxlaması: əhatə %"] = round(100 * float(Fo.sum()), 2)
            row["strata yoxlaması: nisbi IKI"] = round(float(np.nansum(Fo * np.nan_to_num(strat[np.ix_(p, p)])) / Fo.sum()), 4)
            row["strata yoxlaması: xam IKI, yalnız müşahidə (ms)"] = round(float((Fo * np.nan_to_num(med[np.ix_(p, p)])).sum() / Fo.sum()), 2)
            rows.append(row)
            print("  " + "  ".join(f"{k}: {v}" for k, v in row.items() if k != "korpus"))

    # Sıralama yoxlaması: hər variantda (n_min şəbəkəsi və tam model) eyni sıralama
    order = ["Optimal (B)", "Optimal", "QÜERTY+6", "Eyni əl +6", "PÜŞUD", "QÜERTY-Az"]
    for corpus in CORPORA:
        rc = {r["düzülüş"]: r for r in rows if r["korpus"] == corpus}
        for key in (["C (ms)", "C, yalnız model (ms)"] + [f"C, n_min={nm} (ms)" for nm in N_MIN_GRID]
                    + [f"C məşqsiz, n_min={nm} (ms)" for nm in neutral]
                    + [f"C, doldurma: {nm_i} (ms)" for nm_i in imps] + ["strata yoxlaması: nisbi IKI"]):
            got = sorted(rc, key=lambda x: rc[x][key])
            print(f"{corpus:10} {key:40} sıralama: {' < '.join(got)}")
        print(f"{corpus:10} strata yoxlamasının əhatəsi: "
              + ", ".join(f"{k} {rc[k]['strata yoxlaması: əhatə %']}%" for k in rc))

    # Uyğunluq (kitab): C ilə A, C ilə B — robustness.py ilə eyni dəstlər (eyni SEED və N_LAY)
    rng = np.random.default_rng(SEED)
    uni, bi = stats["kitab"]
    F = bigram_matrix(bi)
    u, base, Pa = model_terms(uni)
    q0 = to_perm(QUERTY_AZ)

    def swap(p, a, b):
        p = p.copy()
        p[a], p[b] = p[b], p[a]
        return p
    sets = {"1 dəyişmə (hamısı)": [swap(q0, a, b) for a in range(NL) for b in range(a + 1, NL)]}
    six = []
    for _ in range(N_LAY):
        p = q0.copy()
        for _ in range(6):
            a, b = rng.choice(NL, 2, replace=False)
            p = swap(p, a, b)
        six.append(p)
    sets["6 təsadüfi dəyişmə"] = six
    sets["təsadüfi permutasiya"] = [rng.permutation(NL) for _ in range(N_LAY)]
    agree = []
    for name, ps in sets.items():
        ca = [float(u @ base[p] + (F * Pa[np.ix_(p, p)]).sum()) for p in ps]
        cb = [cost(p, F, D_B) for p in ps]
        cc = [cost(p, F, T) for p in ps]
        cn = [cost(p, F, neutral[N_MIN]) for p in ps]
        r = {"dəst": name, "düzülüş sayı": len(ps),
             "ρ (C, A)": round(float(spearmanr(cc, ca).statistic), 3),
             "ρ (C, B)": round(float(spearmanr(cc, cb).statistic), 3),
             "ρ (C məşqsiz, A)": round(float(spearmanr(cn, ca).statistic), 3),
             "ρ (C məşqsiz, B)": round(float(spearmanr(cn, cb).statistic), 3),
             "ρ (A, B)": round(float(spearmanr(ca, cb).statistic), 3)}
        agree.append(r)
        print(f"Uyğunluq (kitab) {name:22} " + "  ".join(f"{k} {v}" for k, v in r.items() if k.startswith("ρ")))

    mat = [{"birinci": "".join(map(str, POS[i])), "ikinci": "".join(map(str, POS[j])), "n": int(n[i, j]),
            "median (ms)": "" if np.isnan(med[i, j]) else int(med[i, j]),
            "model (ms)": round(float(model[i, j]), 1), "istifadə olunan (ms)": round(float(T[i, j]), 1),
            "model ilə doldurulub": bool(imp[i, j])} for i in range(32) for j in range(32)]
    sk = skipgram_penalty("--rebuild" in sys.argv)
    print("Skipgram (a→c, arada bir basma): " + ", ".join(f"{k}: {v}" for k, v in sk.items()))
    for fname, data in [("cost_c.csv", rows), ("cost_c_agreement.csv", agree), ("cost_c_matrix.csv", mat),
                        ("cost_c_practice.csv", practice), ("skipgram_c.csv", [sk])]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("\nYazıldı: results/cost_c.csv, cost_c_agreement.csv, cost_c_matrix.csv, cost_c_practice.csv, skipgram_c.csv")


if __name__ == "__main__":
    main()
