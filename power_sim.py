#!/usr/bin/env python3
"""Simulyasiya əsaslı güc analizi (istifadəçi testi).

Cari dizayn (yeddinci rəydən sonra): əsas test qarışıq modeldir (lmm.py; sinif × sessiya əmsalı, Wald statistikası
t(n − 1) ilə), məlumat sessiya 0 (test + 25 cümləlik baza bloku) və sessiya 5 (test + məşqin ilk 25 cümləsi);
iki mərhələli ardıcıl dizayn: aralıq n = 25, yekun n = 40, Lan–DeMets O'Brien–Fleming (sequential()).
SESOI qarışıq modelin əmsalı üzrə −0,05-dir (calibrate_sesoi()).

Faylın əvvəlki hissələri tarixidir və köhnə, indi əlavə olan median testinə aiddir (H1m: Δ = log(IKI_A/IKI_M)_S5 −
log(IKI_A/IKI_M)_S0, yalnız test cümlələri, bir nümunəli t-testi, sabit n): β ssenariləri (power_sim.csv; β = SFB
bigramının yavaşlaması, simulate_study.simulate_trial), model əsaslı proqnozun köhnə median testi ilə gücü (power_model_sim.csv; power_model_pred.csv-dəki küysüz proqnoz −0,1012 və
min_effect_basis.csv isə cari gözlənilən effektin və SESOI-nin əsasıdır), ən kiçik effektin
köhnə gücü (power_min_effect.csv), zənginləşdirilmiş setlər (power_enriched.csv). Bunlar ssenari təhlilidir; pilotun
effekt ölçüsü n-i seçmək üçün istifadə edilmir (pilot sessiya 0-ın müddətini və seçim nisbətini ölçür).

İstifadə: python power_sim.py   (16 nüvədə ~2 saat, 24.11.2026-da run_all.py içində ölçülüb; ayrıca işə salmalarda
          h1_models ~58, enriched ~16, h1_predicted ~15 dəq çəkib)
Nəticə: power_sim.csv, power_sim_anchor.csv (136M datasından β üçün istinad), power_model_pred.csv, power_model_sim.csv,
        power_min_effect.csv, min_effect_basis.csv, power_enriched.csv (köhnə median testi);
        power_h1_models.csv və stimulus_sampling.csv (median testi ilə qarışıq model: güc, H0-da rədd; məşq cümlələri və
        sessiya 0 baza bloku), power_h1_predicted.csv (proqnozlaşdırılan effektdə), power_sequential.csv və
        sesoi_calibration.csv (ardıcıl dizayn; üç nəticə ssenarisi; SESOI-nin əmsal miqyasında kalibrasiyası)
"""
import csv
import os
import random
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
from analysis import LAYOUTS, RESULTS  # noqa: E402

BETAS = [0.25, 0.15, 0.08]           # optimist, orta, pessimist
TAUS = [0.0, 0.05, 0.10]             # iştirakçılar arası SFB effektinin standart sapması: β_i = max(0, β + τ·z)
# Bir basmanın log-IKI küyü. simulate_study.py-nin standartı 0,25-dir (yalnız analiz skriptini sınamaq üçün).
# 136M Keystrokes-da (dhakal_cost.py) düymə cütü daxilində log(IKI)-nin SD-si ~0,55–0,59-dur; bu, insanlar
# arası sürət fərqini də ehtiva edir, yəni bir nəfər daxilindəki küy üçün yuxarı hədddir.
NOISES = [0.25, 0.55]
DESIGNS = [(6, 2, "pilot"), (25, 5, "əsas test")]
REPS = 400
SEED = 2026


def _rep(args):
    from analyze_study import bigram_classes, clean_word_ikis
    from make_typing_test import CODE_POS, build_config
    from simulate_study import simulate_trial
    beta, tau, noise, n, s_post, rep = args
    cfg = build_config()
    cls = bigram_classes()
    rnd = random.Random(SEED * 1_000_003 + int(beta * 1000) * 10_007 + int(tau * 1000) * 7 + int(noise * 100) * 3 + n * 101 + rep)
    deltas = []
    for _ in range(n):
        base = rnd.uniform(140, 230)
        beta_i = max(0.0, beta + tau * rnd.gauss(0, 1))
        lr = {}
        for s in (0, s_post):
            plan = cfg["sessions"][s]
            lay = LAYOUTS[plan["layout"]]
            code_of = {ch: next(c for c, p in CODE_POS.items() if p == lay[ch]) for ch in lay}
            pairs = []
            for text in cfg["sets"][plan["set"]]:
                ev = simulate_trial(text, lay, s, base, beta_i, rnd, code_of, noise)
                pairs += clean_word_ikis({"presented": text, "events": ev})
            a = [i for b, i in pairs if cls(b) == "A"]
            m = [i for b, i in pairs if cls(b) == "M"]
            lr[s] = np.log(np.median(a) / np.median(m))
        deltas.append(lr[s_post] - lr[0])
    d = np.array(deltas)
    t, p = stats.ttest_1samp(d, 0.0)
    return beta, tau, noise, n, d.mean() / d.std(ddof=1), bool(p < 0.05 and d.mean() < 0)


def anchor():
    """β üçün empirik istinad (136M Keystrokes, dhakal_cost.py keşi): bütün xanalar üzrə toplanmış IKI-lərin
    medianı — SFB (eyni barmaq, fərqli düymə), eyni əl fərqli barmaq, əl növbələşməsi; və reqressiyada
    (düymə effektləri, eyni əl, |Δsıra|, |Δsütun|, ± log n) "eyni barmaq" əmsalı exp(γ)."""
    import dhakal_cost as dc
    from kbd_eval import POS, finger, hand
    if not os.path.exists(dc.CACHE):
        print("136M keşi yoxdur (data/dhakal_iki_hist.npz) — empirik istinad atlanır")
        return []
    hist = dc.load_hist()[0]

    def med(mask):
        c = hist[mask].sum(0).cumsum()
        return int(np.searchsorted(c, c[-1] / 2))
    kind = np.zeros((32, 32), dtype="<U3")
    for i, pi in enumerate(POS):
        for j, pj in enumerate(POS):
            kind[i, j] = ("" if i == j else "alt" if hand(pi) != hand(pj) else "sfb" if finger(pi) == finger(pj) else "sh")
    m = {k: med(kind == k) for k in ("sfb", "sh", "alt")}
    m["non"] = med((kind == "sh") | (kind == "alt"))
    rows = [{"istinad": "SFB / bütün qeyri-SFB (xam median)", "nisbət": round(m["sfb"] / m["non"], 3)},
            {"istinad": "SFB / eyni əl, fərqli barmaq (xam median)", "nisbət": round(m["sfb"] / m["sh"], 3)},
            {"istinad": "SFB / əl növbələşməsi (xam median)", "nisbət": round(m["sfb"] / m["alt"], 3)}]
    n, md = dc.medians(hist)
    for adj in (False, True):
        X = dc.design()
        obs = n >= dc.N_MIN
        if adj:
            X = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
        w = np.sqrt(np.minimum(n[obs], dc.W_CAP))
        c, *_ = np.linalg.lstsq(X[obs] * w[:, None], np.log(md[obs]) * w, rcond=None)
        rows.append({"istinad": "reqressiyada 'eyni barmaq' əmsalı" + (" (log n ilə)" if adj else ""),
                     "nisbət": round(float(np.exp(c[65])), 3)})
    print("Median IKI (ms): " + ", ".join(f"{k} {v}" for k, v in m.items()))
    for r in rows:
        print(f"  {r['istinad']}: {r['nisbət']}")
    return rows


# ---- Modelə əsaslanan proqnoz (üçüncü rəy): β fərziyyəsi əvəzinə xərc matrisinin özü ---------------------
# IKI(a→b) ∝ T[yer(a), yer(b)]^γ_i: SFB statusu ilə yanaşı düymə mövqelərinin dəyişməsi də nəzərə alınır.
GAMMA_TAU = [0.0, 0.5]               # iştirakçının xərc matrisinə həssaslığı: γ_i ~ N(1, τ_γ), ≥ 0
MODEL_N = [6, 25, 40]
MODEL_NOISE = 0.55


def cost_matrices():
    """Proqnoz üçün düymə cütü matrisləri (POS sırası ilə): təmizlənmiş C (əsas), xam C və B."""
    import dhakal_cost as dc
    from sa_measured import key_matrix
    hist = dc.load_hist()[0]
    n, med = dc.medians(hist)
    return {"C məşqsiz": dc.fit_practice_neutral(n, med, dc.N_MIN)[0], "C xam": dc.fit_matrix(n, med, dc.N_MIN)[0],
            "B": key_matrix()}


def predicted_delta(T, sets_pre, sets_post):
    """Stimul cümlələrində səhvsiz yazıda gözlənilən Δ = log(med A / med M)_QÜERTY+6 − log(med A / med M)_QÜERTY-Az."""
    from analyze_study import bigram_classes
    from kbd_eval import POS
    cls = bigram_classes()

    def lr(texts, lay):
        a, m = [], []
        for text in texts:
            for w in text.split():
                for x, y in zip(w, w[1:]):
                    c = cls(x + y)
                    v = T[POS.index(lay[x]), POS.index(lay[y])]
                    (a if c == "A" else m if c == "M" else []).append(v)
        return np.log(np.median(a) / np.median(m))
    return lr(sets_post, LAYOUTS["QÜERTY+6"]) - lr(sets_pre, LAYOUTS["QÜERTY-Az"])


def _rep_model(args):
    from analyze_study import bigram_classes, clean_word_ikis
    from make_typing_test import CODE_POS, build_config
    from kbd_eval import POS
    from simulate_study import MOVED
    gtau, n, s_post, rep, T = args[:5]
    texts = args[5] if len(args) > 5 else None      # (sessiya 0 mətnləri, sonrakı sessiya mətnləri) — zənginləşdirilmiş setlər
    cfg = build_config()
    cls = bigram_classes()
    ref = float(np.median(T))
    rnd = random.Random(SEED * 7_919 + int(gtau * 100) * 101 + n * 13 + rep)
    deltas = []
    for _ in range(n):
        base = rnd.uniform(140, 230)
        g = max(0.0, 1 + gtau * rnd.gauss(0, 1))
        lr = {}
        for s in (0, s_post):
            plan = cfg["sessions"][s]
            lay = LAYOUTS[plan["layout"]]
            code_of = {ch: next(c for c, p in CODE_POS.items() if p == lay[ch]) for ch in lay}
            pairs = []
            for text in (cfg["sets"][plan["set"]] if texts is None else texts[0 if s == 0 else 1]):
                # simulate_study.simulate_trial ilə eyni quruluş, yalnız SFB çarpanı əvəzinə (T/ref)^γ
                t, ev, prev = rnd.uniform(400, 900), [], None
                for w_i, word in enumerate(text.split(" ")):
                    if w_i:
                        t += base * rnd.lognormvariate(0, 0.2)
                        ev.append([round(t, 1), " ", "Space"])
                        prev = None
                    for i, ch in enumerate(word):
                        if prev is not None:
                            f = (T[POS.index(lay[prev]), POS.index(lay[ch])] / ref) ** g
                            unfam = 1.0
                            if plan["layout"] == "QÜERTY+6":
                                unfam = 1 + 1.2 * np.exp(-0.35 * (s - 1)) if (prev in MOVED or ch in MOVED) else 1.05
                            t += base * f * unfam * rnd.lognormvariate(0, MODEL_NOISE)
                        else:
                            t += base * rnd.lognormvariate(0, 0.2)
                        if i == 1 and rnd.random() < 0.04:
                            ev.append([round(t, 1), "x", code_of["x"]])
                            t += 250
                            ev.append([round(t, 1), "Backspace", "Backspace"])
                            t += 150
                        ev.append([round(t, 1), ch, code_of[ch]])
                        prev = ch
                ev.append([round(t + 300, 1), "Enter", "Enter"])
                pairs += clean_word_ikis({"presented": text, "events": ev})
            a = [i for b, i in pairs if cls(b) == "A"]
            m = [i for b, i in pairs if cls(b) == "M"]
            lr[s] = np.log(np.median(a) / np.median(m))
        deltas.append(lr[s_post] - lr[0])
    d = np.array(deltas)
    t_, p = stats.ttest_1samp(d, 0.0)
    return gtau, n, float(d.mean()), d.mean() / d.std(ddof=1), bool(p < 0.05 and d.mean() < 0)


def model_based():
    from make_typing_test import build_config
    cfg = build_config()
    mats = cost_matrices()
    pre, post = cfg["sets"][cfg["sessions"][0]["set"]], cfg["sets"][cfg["sessions"][5]["set"]]
    allsets = [s for k in sorted(cfg["sets"]) for s in cfg["sets"][k]]
    pred = []
    for name, T in mats.items():
        pred.append({"matris": name, "Δ proqnozu (set 0 → set 5)": round(float(predicted_delta(T, pre, post)), 4),
                     "Δ proqnozu (bütün setlər)": round(float(predicted_delta(T, allsets, allsets)), 4)})
        print(f"Proqnoz {name:10}: Δ = {pred[-1]['Δ proqnozu (set 0 → set 5)']} (set 0 → 5), "
              f"{pred[-1]['Δ proqnozu (bütün setlər)']} (bütün setlər)")
    T = mats["C məşqsiz"]
    jobs = [(g, n, 5 if n > 6 else 2, r, T) for g in GAMMA_TAU for n in MODEL_N for r in range(REPS)]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(_rep_model, jobs, chunksize=8))
    rows = []
    for g in GAMMA_TAU:
        for n in MODEL_N:
            sel = [x for x in out if x[0] == g and x[1] == n]
            dz = np.array([x[3] for x in sel])
            rows.append({"matris": "C məşqsiz", "τ_γ": g, "log-IKI küyü": MODEL_NOISE, "n": n,
                         "sessiyalar": f"0 → {5 if n > 6 else 2}", "təkrar": REPS,
                         "orta Δ": round(float(np.mean([x[2] for x in sel])), 4), "median d_z": round(float(np.median(dz)), 2),
                         "d_z 10%": round(float(np.percentile(dz, 10)), 2), "d_z 90%": round(float(np.percentile(dz, 90)), 2),
                         "güc": round(float(np.mean([x[4] for x in sel])), 2)})
            print("  ".join(f"{k}: {v}" for k, v in rows[-1].items()))
    for fname, data in [("power_model_pred.csv", pred), ("power_model_sim.csv", rows)]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)


MIN_EFFECT = -0.05      # maraq doğuran ən kiçik effekt: sessiya 0 → 5 orta Δ (müşahidə olunan, log vahidi)


def min_effect_power():
    """Ən kiçik maraqlı effekt üçün güc (dördüncü rəy). Təmizlənmiş C matrisinin log-sapması k dəfə zəiflədilir:
    T_k = ref · (T/ref)^k. k elə seçilir ki, simulyasiyada müşahidə olunan orta Δ (τ_γ = 0, n = 25, 200 təkrar)
    MIN_EFFECT olsun (biseksiya); proqnozlaşdırılan Δ yox, testin gördüyü Δ hədəfdir. Sonra n = 25 və 40 üçün güc.
    Tarixi: köhnə median testinə aiddir. Əsas testin (qarışıq model) SESOI kalibrasiyası calibrate_sesoi()-dədir."""
    from make_typing_test import build_config
    cfg = build_config()
    T = cost_matrices()["C məşqsiz"]
    ref = float(np.median(T))
    pre, post = cfg["sets"][cfg["sessions"][0]["set"]], cfg["sets"][cfg["sessions"][5]["set"]]

    def mean_delta(k, reps=200):
        Tk = ref * (T / ref) ** k
        with ProcessPoolExecutor() as ex:
            out = list(ex.map(_rep_model, [(0.0, 25, 5, 10_000 + r, Tk) for r in range(reps)], chunksize=8))
        return float(np.mean([x[2] for x in out]))
    lo, hi = 0.0, 1.0
    for _ in range(8):
        mid = (lo + hi) / 2
        if mean_delta(mid) > MIN_EFFECT:      # Δ mənfidir: hələ kiçikdir → k artır
            lo = mid
        else:
            hi = mid
    k = (lo + hi) / 2
    Tk = ref * (T / ref) ** k
    pred = float(predicted_delta(Tk, pre, post))
    print(f"Ən kiçik maraqlı effekt {MIN_EFFECT}: k = {k:.4f}, proqnozlaşdırılan Δ = {pred:.4f}")
    jobs = [(g, n, 5, r, Tk) for g in GAMMA_TAU for n in (25, 40) for r in range(REPS)]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(_rep_model, jobs, chunksize=8))
    rows = []
    for g in GAMMA_TAU:
        for n in (25, 40):
            sel = [x for x in out if x[0] == g and x[1] == n]
            dz = np.array([x[3] for x in sel])
            rows.append({"hədəf orta Δ": MIN_EFFECT, "k": round(k, 4), "proqnozlaşdırılan Δ": round(pred, 4), "τ_γ": g, "n": n,
                         "təkrar": REPS, "orta Δ": round(float(np.mean([x[2] for x in sel])), 4),
                         "median d_z": round(float(np.median(dz)), 2), "güc": round(float(np.mean([x[4] for x in sel])), 2)})
            print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    # Analitik nəticə (power_analysis.py, qeyri-mərkəzi t): Δ-nın iştirakçılar arası SD-si simulyasiyadan
    # (τ_γ = 0,5, n = 25 sətri: SD = |orta Δ| / |median d_z|); bundan 0,80 güc üçün lazım olan n və
    # n = 25 ilə 0,80 güclə aşkarlanan ən kiçik |Δ| (MDE).
    from power_analysis import n_needed, power_paired
    r0 = next(r for r in rows if r["τ_γ"] == 0.5 and r["n"] == 25)
    sd = abs(r0["orta Δ"]) / abs(r0["median d_z"])
    dz_min = abs(MIN_EFFECT) / sd
    d25 = next(d / 1000 for d in range(1, 3000) if power_paired(25, d / 1000) >= 0.8)
    for r in rows:
        r.update({"Δ SD (təxmini)": round(sd, 4), "0,80 güc üçün n (Δ = hədəf)": n_needed(power_paired, dz_min, 0.8),
                  "n = 25 ilə MDE |Δ| (güc 0,80)": round(d25 * sd, 3)})
    print(f"Δ-nın SD-si ≈ {sd:.4f}; |Δ| = {abs(MIN_EFFECT)} üçün 0,80 güc: n = {n_needed(power_paired, dz_min, 0.8)}; "
          f"n = 25 ilə MDE |Δ| = {d25 * sd:.3f} (d_z = {d25:.3f})")
    with open(os.path.join(RESULTS, "power_min_effect.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


ENRICH_MIN_A = [0, 2, 3, 4]      # cümlədə ən azı neçə A sinfi bigram (0 = süzgəcsiz təsadüfi seçim)
ENRICH_SIZES = [15, 30]           # setdəki cümlə sayı


def enriched_power():
    """Beşinci rəy: A bigramları ilə zənginləşdirilmiş setlər pilotdan əvvəl simulyasiya olunur. Eyni "həqiqi" effekt
    (power_min_effect.csv-dəki k: cari setlərdə müşahidə olunan Δ ≈ MIN_EFFECT) saxlanılır, yalnız stimullar dəyişir.
    Setlər make_stimuli.candidates() hovuzundan (cari test setləri xaric) sabit seed ilə, kəsişmədən seçilir."""
    from analyze_study import bigram_classes
    from make_stimuli import candidates
    from make_typing_test import build_config
    cfg = build_config()
    cls = bigram_classes()
    used = {t for k in cfg["sets"] for t in cfg["sets"][k]}
    pool = [s for s in candidates() if s not in used]
    a_cnt = lambda t: sum(cls(x + y) == "A" for w in t.split() for x, y in zip(w, w[1:]))  # noqa: E731
    k = float(next(csv.DictReader(open(os.path.join(RESULTS, "power_min_effect.csv"), encoding="utf-8-sig")))["k"])
    T = cost_matrices()["C məşqsiz"]
    ref = float(np.median(T))
    Tk = ref * (T / ref) ** k
    designs = [("cari setlər (0 və 5)", cfg["sets"][cfg["sessions"][0]["set"]], cfg["sets"][cfg["sessions"][5]["set"]])]
    for size in ENRICH_SIZES:
        for m in ENRICH_MIN_A:
            elig = [s for s in pool if a_cnt(s) >= m]
            rnd = random.Random(SEED + 31 * size + m)
            pick = rnd.sample(elig, 2 * size)
            designs.append((f"{size} cümlə, cümlədə A ≥ {m}", pick[:size], pick[size:]))
    rows = []
    for name, pre, post in designs:
        jobs = [(g, n, 5, r, Tk, (pre, post)) for g in GAMMA_TAU for n in (25, 40) for r in range(REPS)]
        with ProcessPoolExecutor() as ex:
            out = list(ex.map(_rep_model, jobs, chunksize=8))
        for g in GAMMA_TAU:
            for n in (25, 40):
                sel = [x for x in out if x[0] == g and x[1] == n]
                rows.append({"dizayn": name, "cümlə/set": len(pre), "A bigram/set": round((a_cnt(" ".join(pre)) + a_cnt(" ".join(post))) / 2, 1),
                             "k": round(k, 4), "τ_γ": g, "n": n, "təkrar": REPS,
                             "orta Δ": round(float(np.mean([x[2] for x in sel])), 4),
                             "median d_z": round(float(np.median([x[3] for x in sel])), 2),
                             "güc": round(float(np.mean([x[4] for x in sel])), 2)})
                print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    with open(os.path.join(RESULTS, "power_enriched.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ---- Altıncı rəy (1–2): qarışıq model, sabit məşq cümlələri, stimul seçimindən asılılıq -------------------------
from analyze_study import PRACTICE_K  # noqa: E402  (sessiya 5 məşqinin ilk K cümləsi: 20 WPM ilə 15 dəqiqədə 26-ya çatılır)
H1_REPS = 400


def practice_block(cfg, k=PRACTICE_K):
    """Sessiya 5-in məşq sırasındakı ilk k cümlə (sıra bütün iştirakçılar üçün eynidir, make_typing_test)."""
    return [cfg["practice"][i] for i in cfg["sessions"][5]["practiceOrder"][:k]]


def _type_sentence(rnd, text, lay, layout, s, base, g, T, ref, code_of):
    """_rep_model-dəki ilə eyni yazı modeli: (T/ref)^γ · tanışsızlıq · log-normal küy, 4% səhv + Backspace."""
    from kbd_eval import POS
    from simulate_study import MOVED
    t, ev, prev = rnd.uniform(400, 900), [], None
    for w_i, word in enumerate(text.split(" ")):
        if w_i:
            t += base * rnd.lognormvariate(0, 0.2)
            ev.append([round(t, 1), " ", "Space"])
            prev = None
        for i, ch in enumerate(word):
            if prev is not None:
                f = (T[POS.index(lay[prev]), POS.index(lay[ch])] / ref) ** g
                unfam = 1.0
                if layout == "QÜERTY+6":
                    unfam = 1 + 1.2 * np.exp(-0.35 * (s - 1)) if (prev in MOVED or ch in MOVED) else 1.05
                t += base * f * unfam * rnd.lognormvariate(0, MODEL_NOISE)
            else:
                t += base * rnd.lognormvariate(0, 0.2)
            if i == 1 and rnd.random() < 0.04:
                ev.append([round(t, 1), "x", code_of["x"]])
                t += 250
                ev.append([round(t, 1), "Backspace", "Backspace"])
                t += 150
            ev.append([round(t, 1), ch, code_of[ch]])
            prev = ch
    ev.append([round(t + 300, 1), "Enter", "Enter"])
    return {"presented": text, "events": ev}


H1_SUBSETS = [("test", {"test"}), ("test + məşq S5", {"test", "x5"}), ("test + məşq S5 + blok S0", {"test", "x5", "x0"})]


def _sim_tokens(rnd, n, gtau, T, st):
    """n iştirakçı sessiya 0 (QÜERTY-Az) və 5 (st["post_layout"]) yazır; A və M tokenləri:
    (iştirakçı, bigram, c, s, log IKI, hissə)."""
    from analyze_study import bigram_classes, clean_word_ikis
    from make_typing_test import CODE_POS
    cls = bigram_classes()
    ref = float(np.median(T))
    plan = {0: ("QÜERTY-Az", [("test", x) for x in st["pre"]] + [("x0", x) for x in st.get("pre_x", [])]),
            5: (st.get("post_layout", "QÜERTY+6"), [("test", x) for x in st["post"]] + [("x5", x) for x in st.get("post_x", [])])}
    tok = []
    for pid in range(n):
        base = rnd.uniform(140, 230)
        g = max(0.0, 1 + gtau * rnd.gauss(0, 1))
        for s, (layout, texts) in plan.items():
            lay = LAYOUTS[layout]
            code_of = {ch: next(c for c, p in CODE_POS.items() if p == lay[ch]) for ch in lay}
            for part, text in texts:
                for b, iki in clean_word_ikis(_type_sentence(rnd, text, lay, layout, s, base, g, T, ref, code_of)):
                    k = cls(b)
                    if k in ("A", "M"):
                        tok.append((pid, b, 0.5 if k == "A" else -0.5, 0.5 if s == 5 else -0.5, np.log(iki), part))
    return tok


def _rep_h1(args):
    """Bir təkrar: n iştirakçı sessiya 0 (QÜERTY-Az) və 5 (post_layout) yazır; hər alt çoxluq üçün iki test:
    median nisbəti (Δ, bir nümunəli t) və qarışıq model (lmm.fit, c:s əmsalı, Wald z və t(n−1))."""
    import lmm
    label, gtau, n, rep, T, st = args
    rnd = random.Random(SEED * 104_729 + zlib.crc32(label.encode()) % 9973 * 31 + int(gtau * 100) * 101 + n * 13 + rep)
    tok = _sim_tokens(rnd, n, gtau, T, st)
    out = []
    for sub, parts in H1_SUBSETS:
        if not parts <= {"test"} | ({"x0"} if st.get("pre_x") else set()) | ({"x5"} if st.get("post_x") else set()):
            continue
        d = [t for t in tok if t[5] in parts]
        P = np.array([t[0] for t in d])
        C = np.array([t[2] for t in d])
        S = np.array([t[3] for t in d])
        Y = np.array([t[4] for t in d])
        deltas = []
        for pid in range(n):
            lr = {}
            for sv in (-0.5, 0.5):
                m = (P == pid) & (S == sv)
                lr[sv] = np.log(np.median(np.exp(Y[m & (C > 0)])) / np.median(np.exp(Y[m & (C < 0)])))
            deltas.append(lr[0.5] - lr[-0.5])
        dl = np.array(deltas)
        pm = stats.ttest_1samp(dl, 0.0).pvalue
        f = lmm.fit(Y, P, [t[1] for t in d], C, S, starts=1)
        b, z = f["beta"][3], f["z"][3]
        pt = 2 * stats.t.sf(abs(z), n - 1)
        out.append((label, gtau, n, sub, float(dl.mean()), float(dl.mean() / dl.std(ddof=1)), float(pm),
                    float(b), float(z), float(f["p"][3]), float(pt), f["ok"]))
    return out


def stimulus_sampling(Tk, pool, reps=1000):
    """Küysüz (T-nin özü) Δ: təsadüfi kəsişməyən set cütlərində iki statistika — median nisbəti və orta log —
    həm həqiqi dəyişmədə (QÜERTY-Az → QÜERTY+6), həm də düzülüş dəyişmədikdə (QÜERTY-Az → QÜERTY-Az, həqiqi Δ = 0)."""
    from analyze_study import bigram_classes
    from kbd_eval import POS
    cls = bigram_classes()

    def vals(texts, lay):
        a, m = [], []
        for text in texts:
            for w in text.split():
                for x, y in zip(w, w[1:]):
                    c = cls(x + y)
                    if c in ("A", "M"):
                        (a if c == "A" else m).append(Tk[POS.index(lay[x]), POS.index(lay[y])])
        return np.array(a), np.array(m)

    def delta(pre, post, post_lay):
        a0, m0 = vals(pre, LAYOUTS["QÜERTY-Az"])
        a5, m5 = vals(post, LAYOUTS[post_lay])
        med = np.log(np.median(a5) / np.median(m5)) - np.log(np.median(a0) / np.median(m0))
        mlog = (np.log(a5).mean() - np.log(m5).mean()) - (np.log(a0).mean() - np.log(m0).mean())
        return med, mlog
    rnd = random.Random(SEED + 977)
    rows = []
    for size in ENRICH_SIZES:
        res = {lay: [] for lay in ("QÜERTY+6", "QÜERTY-Az")}
        for _ in range(reps):
            pick = rnd.sample(pool, 2 * size)
            for lay in res:
                res[lay].append(delta(pick[:size], pick[size:], lay))
        for lay, v in res.items():
            v = np.array(v)
            for j, stat in enumerate(("median nisbəti", "orta log")):
                rows.append({"cümlə/set": size, "sessiya 5 düzülüşü": lay, "statistika": stat, "set cütü": reps,
                             "orta Δ": round(float(v[:, j].mean()), 4), "SD": round(float(v[:, j].std(ddof=1)), 4),
                             "2,5%": round(float(np.percentile(v[:, j], 2.5)), 4),
                             "97,5%": round(float(np.percentile(v[:, j], 97.5)), 4)})
                print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    return rows


def h1_models():
    """Altıncı rəy (1–2): median nisbəti ilə qarışıq modelin gücü və I növ xətası; sabit məşq cümlələri; stimul seçimi.
    Çıxışlar: power_h1_models.csv (simulyasiya), stimulus_sampling.csv (küysüz Δ-nın setdən asılılığı)."""
    from analyze_study import bigram_classes
    from make_stimuli import candidates
    from make_typing_test import build_config
    cfg = build_config()
    cls = bigram_classes()
    a_cnt = lambda t: sum(cls(x + y) == "A" for w in t.split() for x, y in zip(w, w[1:]))  # noqa: E731
    k = float(next(csv.DictReader(open(os.path.join(RESULTS, "power_min_effect.csv"), encoding="utf-8-sig")))["k"])
    T = cost_matrices()["C məşqsiz"]
    ref = float(np.median(T))
    Tk = ref * (T / ref) ** k
    used = {t for v in cfg["sets"].values() for t in v} | set(cfg["practice"])
    pool = [s for s in candidates() if s not in used]
    samp = stimulus_sampling(Tk, pool)
    pre, post = cfg["sets"][cfg["sessions"][0]["set"]], cfg["sets"][cfg["sessions"][5]["set"]]
    x5 = practice_block(cfg)
    x0 = [t for b in cfg["sessions"][0]["baseline"] for t in b]    # sessiya 0 baza bloku (make_baseline_block.py)
    rnd_sets = {}
    for size in ENRICH_SIZES:     # enriched_power()-dəki "A ≥ 0" setləri (eyni seed)
        pick = random.Random(SEED + 31 * size + 0).sample([s for s in candidates() if s not in
                                                           {t for v in cfg["sets"].values() for t in v}], 2 * size)
        rnd_sets[size] = (pick[:size], pick[size:])
    designs = [("cari setlər", {"pre": pre, "post": post, "pre_x": x0, "post_x": x5}, GAMMA_TAU, (25, 40)),
               ("təsadüfi 15 cümlə", {"pre": rnd_sets[15][0], "post": rnd_sets[15][1]}, [0.5], (25,)),
               ("təsadüfi 30 cümlə", {"pre": rnd_sets[30][0], "post": rnd_sets[30][1]}, [0.5], (25,))]
    null = [("H0 (Δ = 0): cari setlər", {"pre": pre, "post": post, "pre_x": x0, "post_x": x5, "post_layout": "QÜERTY-Az"}, [0.5], (25,)),
            ("H0 (Δ = 0): təsadüfi 15 cümlə", {"pre": rnd_sets[15][0], "post": rnd_sets[15][1], "post_layout": "QÜERTY-Az"}, [0.5], (25,)),
            ("H0 (Δ = 0): təsadüfi 30 cümlə", {"pre": rnd_sets[30][0], "post": rnd_sets[30][1], "post_layout": "QÜERTY-Az"}, [0.5], (25,))]
    jobs = [(lab, g, n, r, Tk, st) for lab, st, gs, ns in designs + null for g in gs for n in ns for r in range(H1_REPS)]
    with ProcessPoolExecutor() as ex:
        out = [x for res in ex.map(_rep_h1, jobs, chunksize=4) for x in res]
    rows = []
    for lab, st, gs, ns in designs + null:
        is_null = lab.startswith("H0")
        for g in gs:
            for n in ns:
                for sub, _ in H1_SUBSETS:
                    sel = [x for x in out if x[0] == lab and x[1] == g and x[2] == n and x[3] == sub]
                    if not sel:
                        continue
                    A = (sum(a_cnt(t) for t in st["pre"]) + sum(a_cnt(t) for t in st["post"])) / 2
                    row = {"dizayn": lab, "məlumat": sub, "A bigram/sessiya (test)": A, "k": round(k, 4), "τ_γ": g, "n": n,
                           "təkrar": len(sel),
                           "median: orta Δ": round(float(np.mean([x[4] for x in sel])), 4),
                           "median: median d_z": round(float(np.median([x[5] for x in sel])), 2),
                           "LMM: orta β": round(float(np.mean([x[7] for x in sel])), 4),
                           "LMM: median z": round(float(np.median([x[8] for x in sel])), 2),
                           "LMM yığıldı": round(float(np.mean([x[11] for x in sel])), 3)}
                    if is_null:
                        row.update({"median: rədd (iki tərəfli)": round(float(np.mean([x[6] < 0.05 for x in sel])), 3),
                                    "LMM z: rədd (iki tərəfli)": round(float(np.mean([x[9] < 0.05 for x in sel])), 3),
                                    "LMM t(n−1): rədd (iki tərəfli)": round(float(np.mean([x[10] < 0.05 for x in sel])), 3)})
                    else:
                        row.update({"median: güc": round(float(np.mean([x[6] < 0.05 and x[4] < 0 for x in sel])), 2),
                                    "LMM z: güc": round(float(np.mean([x[9] < 0.05 and x[7] < 0 for x in sel])), 2),
                                    "LMM t(n−1): güc": round(float(np.mean([x[10] < 0.05 and x[7] < 0 for x in sel])), 2)})
                    rows.append(row)
                    print("  ".join(f"{a}: {b}" for a, b in row.items()))
    fields = list(dict.fromkeys(f for r in rows for f in r))
    for fname, data, fl in [("power_h1_models.csv", rows, fields), ("stimulus_sampling.csv", samp, list(samp[0]))]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fl, restval="")
            w.writeheader()
            w.writerows(data)


def h1_predicted():
    """Əsas test (qarışıq model) proqnozlaşdırılan effektdə: təmizlənmiş C tam (k = 1), cari setlər; məlumat: test,
    test + sessiya 5 məşqi, test + sessiya 5 məşqi + sessiya 0 baza bloku (əsas dizayn). Çıxış: power_h1_predicted.csv."""
    from make_typing_test import build_config
    cfg = build_config()
    T = cost_matrices()["C məşqsiz"]
    st = {"pre": cfg["sets"][cfg["sessions"][0]["set"]], "post": cfg["sets"][cfg["sessions"][5]["set"]],
          "post_x": practice_block(cfg), "pre_x": [t for b in cfg["sessions"][0]["baseline"] for t in b]}
    jobs = [("proqnoz (k = 1)", g, n, r, T, st) for g in GAMMA_TAU for n in (25,) for r in range(H1_REPS)]
    with ProcessPoolExecutor() as ex:
        out = [x for res in ex.map(_rep_h1, jobs, chunksize=4) for x in res]
    rows = []
    for g in GAMMA_TAU:
        for sub, _ in H1_SUBSETS:
            sel = [x for x in out if x[1] == g and x[3] == sub]
            rows.append({"dizayn": "cari setlər, proqnoz (k = 1)", "məlumat": sub, "τ_γ": g, "n": 25, "təkrar": len(sel),
                         "median: orta Δ": round(float(np.mean([x[4] for x in sel])), 4),
                         "median: güc": round(float(np.mean([x[6] < 0.05 and x[4] < 0 for x in sel])), 2),
                         "LMM: orta β": round(float(np.mean([x[7] for x in sel])), 4),
                         "LMM z: güc": round(float(np.mean([x[9] < 0.05 and x[7] < 0 for x in sel])), 2),
                         "LMM t(n−1): güc": round(float(np.mean([x[10] < 0.05 and x[7] < 0 for x in sel])), 2)})
            print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    with open(os.path.join(RESULTS, "power_h1_predicted.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ---- Yeddinci rəy: iki mərhələli ardıcıl dizayn (n = 25 aralıq, n = 40 yekun) və nəticənin üç ssenarisi ------------
SEQ_N = (25, 40)
SEQ_ALPHA = 0.05
SEQ_REPS = 1000          # beşli rəy (06.12.2026): 400 → 1000; H0 ssenarisi üçün SEQ_REPS_H0
SEQ_REPS_H0 = 2000


from analyze_study import classify, obf_bounds  # noqa: E402  (eyni qayda analizdə və simulyasiyada)


from analyze_study import SESOI  # noqa: E402  (qarışıq model əmsalı üzrə ən kiçik maraqlı effekt, −0,05)
CAL_REPS = 120
CAL_N = 25


def _rep_coef(args):
    """Kalibrasiya təkrarı: CAL_N iştirakçı, əsas dizayn məlumatı (test + məşq S5 + blok S0), τ_γ = 0; qarışıq model
    əmsalı. Təsadüfi ədədlər yalnız rep-dən asılıdır (ortaq təsadüfi ədədlər): bütün k üçün eyni iştirakçılar və küy."""
    import lmm
    k, rep, T, st = args
    ref = float(np.median(T))
    rnd = random.Random(SEED * 6_151 + rep)
    tok = _sim_tokens(rnd, CAL_N, 0.0, ref * (T / ref) ** k, st)
    f = lmm.fit([t[4] for t in tok], [t[0] for t in tok], [t[1] for t in tok], [t[2] for t in tok], [t[3] for t in tok], starts=1)
    return float(f["beta"][3])


def calibrate_sesoi(T, st, lo=0.15, hi=0.45, iters=8):
    """k elə seçilir ki, əsas testin əmsalının ortası (CAL_REPS təkrar) SESOI = −0,05 olsun (biseksiya, T_k = ref·(T/ref)^k).
    Köhnə kalibrasiya (power_min_effect.csv, k ≈ 0,357) median göstəricisi üzrə idi; orada əmsalın ortası ≈ −0,056 idi."""
    def mean_beta(k):
        with ProcessPoolExecutor() as ex:
            out = list(ex.map(_rep_coef, [(k, r, T, st) for r in range(CAL_REPS)], chunksize=2))
        return float(np.mean(out))
    for _ in range(iters):
        mid = (lo + hi) / 2
        mb = mean_beta(mid)
        print(f"  kalibrasiya: k = {mid:.4f}, orta əmsal = {mb:.4f}")
        if mb > SESOI:          # əmsal mənfidir: hələ kiçikdir → k artır
            lo = mid
        else:
            hi = mid
    k = (lo + hi) / 2
    return k, mean_beta(k)


def _rep_seq(args):
    """Bir təkrar: SEQ_N[-1] iştirakçı simulyasiya olunur; aralıq analiz ilk SEQ_N[0] iştirakçı ilə, yekun hamısı ilə.
    Hər mərhələdə qarışıq model (test + məşq S5 + blok S0), t(n − 1) p-dəyəri, 90% CI-nin aşağı həddi (TOST, −0,05)."""
    import lmm
    label, gtau, rep, T, st = args
    rnd = random.Random(SEED * 7_877 + zlib.crc32(label.encode()) % 9973 * 37 + int(gtau * 100) * 103 + rep)
    tok = _sim_tokens(rnd, SEQ_N[-1], gtau, T, st)
    res = [label, gtau]
    for n in SEQ_N:
        d = [t for t in tok if t[0] < n]
        f = lmm.fit([t[4] for t in d], [t[0] for t in d], [t[1] for t in d], [t[2] for t in d], [t[3] for t in d], starts=1)
        b, se = float(f["beta"][3]), float(f["se"][3])
        res += [b, se, float(2 * stats.t.sf(abs(b / se), n - 1))]
    return tuple(res)


def sequential():
    """İki mərhələli dizaynın əməliyyat xüsusiyyətləri: I növ xəta, güc, 25-də dayanma ehtimalı, gözlənilən n,
    ssenarilərin payı. Effektlər: H0 (düzülüş dəyişmir), SESOI (əmsal = −0,05, calibrate_sesoi), proqnoz (k = 1).
    Çıxışlar: power_sequential.csv, sesoi_calibration.csv."""
    from make_typing_test import build_config
    cfg = build_config()
    k_med = float(next(csv.DictReader(open(os.path.join(RESULTS, "power_min_effect.csv"), encoding="utf-8-sig")))["k"])
    T = cost_matrices()["C məşqsiz"]
    ref = float(np.median(T))
    st = {"pre": cfg["sets"][cfg["sessions"][0]["set"]], "post": cfg["sets"][cfg["sessions"][5]["set"]],
          "pre_x": [t for b in cfg["sessions"][0]["baseline"] for t in b], "post_x": practice_block(cfg)}
    k, k_beta = calibrate_sesoi(T, st)
    print(f"SESOI kalibrasiyası (əsas testin əmsalı): k = {k:.4f}, orta əmsal = {k_beta:.4f} (köhnə, median üzrə k = {k_med:.4f})")
    fr = [n / SEQ_N[-1] for n in SEQ_N]
    zb, pb, spend = obf_bounds(fr)
    print(f"O'Brien–Fleming (Lan–DeMets): informasiya {fr}, |z| sərhədləri {[round(z, 3) for z in zb]}, "
          f"nominal p {[round(p, 4) for p in pb]}, kumulyativ α {[round(a, 4) for a in spend]}")
    scen = [("H0 (Δ = 0)", ref * (T / ref) ** 0, dict(st, post_layout="QÜERTY-Az"), [0.5]),
            ("SESOI (β = −0,05)", ref * (T / ref) ** k, st, GAMMA_TAU),
            ("proqnoz (k = 1)", T, st, GAMMA_TAU)]
    jobs = [(lab, g, r, Tm, s_) for lab, Tm, s_, gs in scen for g in gs
            for r in range(SEQ_REPS_H0 if lab.startswith("H0") else SEQ_REPS)]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(_rep_seq, jobs, chunksize=2))
    rows = []
    for lab, _, _, gs in scen:
        for g in gs:
            sel = [x for x in out if x[0] == lab and x[1] == g]
            stop1 = [x[4] < pb[0] and x[2] < 0 for x in sel]
            cls_ = []
            for x, s1 in zip(sel, stop1):
                if s1:
                    cls_.append(classify(x[2], x[3], x[4], SEQ_N[0], pb[0]))
                else:
                    cls_.append(classify(x[5], x[6], x[7], SEQ_N[1], pb[1]))
            null = lab.startswith("H0")
            rows.append({"ssenari": lab, "τ_γ": g, "təkrar": len(sel), "n (aralıq / yekun)": f"{SEQ_N[0]} / {SEQ_N[1]}",
                         "nominal p sərhədi (aralıq)": round(pb[0], 4), "nominal p sərhədi (yekun)": round(pb[1], 4),
                         "25-də dayanma": round(float(np.mean(stop1)), 3),
                         "gözlənilən n": round(float(np.mean([SEQ_N[0] if s1 else SEQ_N[1] for s1 in stop1])), 1),
                         "rədd (iki tərəfli, cəmi)" if null else "güc (cəmi)":
                             round(float(np.mean([(x[4] < pb[0]) or (x[7] < pb[1]) for x in sel])), 3) if null
                             else round(float(np.mean([c == "dəstəklənir" for c in cls_])), 3),
                         "sabit n = 25 (α = 0,05)": round(float(np.mean([x[4] < 0.05 and (null or x[2] < 0) for x in sel])), 3),
                         "sabit n = 40 (α = 0,05)": round(float(np.mean([x[7] < 0.05 and (null or x[5] < 0) for x in sel])), 3),
                         "dəstəklənir": round(float(np.mean([c == "dəstəklənir" for c in cls_])), 3),
                         "qeyri-müəyyən": round(float(np.mean([c == "qeyri-müəyyən" for c in cls_])), 3),
                         "maraq doğuran effekt yoxdur": round(float(np.mean([c == "maraq doğuran effekt yoxdur" for c in cls_])), 3),
                         "orta β (yekun n)": round(float(np.mean([x[5] for x in sel])), 4)})
            print("  ".join(f"{a}: {b}" for a, b in rows[-1].items()))
    fields = list(dict.fromkeys(f for r in rows for f in r))
    with open(os.path.join(RESULTS, "power_sequential.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(rows)
    # SESOI-nin əsas testin miqyasında proqnoza nisbəti (eyni simulyasiya, yekun n = 40, hər iki τ_γ)
    pred_beta = float(np.mean([x[5] for x in out if x[0].startswith("proqnoz")]))
    cal = {"SESOI (əmsal)": SESOI, "k (əmsal üzrə)": round(k, 4), "kalibrasiyada orta əmsal": round(k_beta, 4),
           "kalibrasiya təkrarı": CAL_REPS, "kalibrasiyada n": CAL_N, "k (köhnə, median Δ üzrə)": round(k_med, 4),
           "proqnozda orta əmsal (k = 1, yekun n)": round(pred_beta, 4), "SESOI / proqnoz (əmsal miqyası)": round(SESOI / pred_beta, 3)}
    print("  ".join(f"{a}: {b}" for a, b in cal.items()))
    with open(os.path.join(RESULTS, "sesoi_calibration.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cal))
        w.writeheader()
        w.writerow(cal)


def min_effect_basis():
    """Altıncı rəy (3): Δ = −0,05 seçiminin əsası. (a) median nisbəti miqyasında, küysüz modelin proqnozu (−0,1012) ilə
    nisbət (qeyd: bu, iki miqyası qarışdırır; əsas testin miqyasında nisbət sesoi_calibration.csv-dədir); (b) ms ilə:
    sessiya 0 setində A bigramlarının median IKI-si (təmizlənmiş C, QÜERTY-Az) × (1 − e^Δ); (c) 136M reqressiyasındakı
    "eyni barmaq" əmsalının log-u ilə müqayisə (SFB statusunun özünün ölçülmüş xərci). Çıxış: min_effect_basis.csv."""
    from analyze_study import bigram_classes
    from kbd_eval import POS
    from make_typing_test import build_config
    cfg = build_config()
    cls = bigram_classes()
    T = cost_matrices()["C məşqsiz"]
    lay = LAYOUTS["QÜERTY-Az"]
    a_iki = [T[POS.index(lay[x]), POS.index(lay[y])] for t in cfg["sets"][cfg["sessions"][0]["set"]]
             for w in t.split() for x, y in zip(w, w[1:]) if cls(x + y) == "A"]
    med_a = float(np.median(a_iki))
    pred = float(next(r for r in csv.DictReader(open(os.path.join(RESULTS, "power_model_pred.csv"), encoding="utf-8-sig"))
                      if r["matris"] == "C məşqsiz")["Δ proqnozu (set 0 → set 5)"])
    sf = float(next(r for r in csv.DictReader(open(os.path.join(RESULTS, "power_sim_anchor.csv"), encoding="utf-8-sig"))
                    if r["istinad"] == "reqressiyada 'eyni barmaq' əmsalı")["nisbət"])
    a_share = sum(float(r["kitab payı %"]) for r in csv.DictReader(open(os.path.join(RESULTS, "bigram_classes.csv"), encoding="utf-8-sig"))
                  if r["sinif"].startswith("A"))
    row = {"ən kiçik maraqlı Δ": MIN_EFFECT, "proqnozlaşdırılan Δ (təmizlənmiş C)": pred,
           "Δ / proqnoz": round(MIN_EFFECT / pred, 3),
           "A bigramlarının median IKI-si, set 0, QÜERTY-Az (ms)": round(med_a, 1),
           "Δ-ya uyğun A bigramı qazancı (ms)": round(med_a * (1 - np.exp(MIN_EFFECT)), 1),
           "proqnoza uyğun A bigramı qazancı (ms)": round(med_a * (1 - np.exp(pred)), 1),
           "A sinfinin kitab payı (%)": round(a_share, 2),
           "Δ-ya uyğun qazanc, orta bigram başına (ms)": round(med_a * (1 - np.exp(MIN_EFFECT)) * a_share / 100, 2),
           "136M 'eyni barmaq' əmsalı": sf, "|Δ| / log(əmsal)": round(abs(MIN_EFFECT) / np.log(sf), 3)}
    print("  ".join(f"{a}: {b}" for a, b in row.items()))
    with open(os.path.join(RESULTS, "min_effect_basis.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        w.writeheader()
        w.writerow(row)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    anc = anchor()
    jobs = [(b, t, z, n, s, r) for b in BETAS for t in TAUS for z in NOISES for n, s, _ in DESIGNS for r in range(REPS)]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(_rep, jobs, chunksize=8))
    rows = []
    labels = dict(zip(BETAS, ("optimist", "orta", "pessimist")))
    for b, t, z in [(b, t, z) for b in BETAS for t in TAUS for z in NOISES]:
        for n, s, design in DESIGNS:
            sel = [x for x in out if x[:4] == (b, t, z, n)]
            dz = np.array([x[4] for x in sel])
            row = {"ssenari": labels[b], "β (SFB yavaşlaması)": b, "τ (fərdi fərq SD)": t, "log-IKI küyü": z,
                   "dizayn": design, "n": n, "sessiyalar": f"0 → {s}", "təkrar": REPS,
                   "median d_z": round(float(np.median(dz)), 2),
                   "d_z 10%": round(float(np.percentile(dz, 10)), 2), "d_z 90%": round(float(np.percentile(dz, 90)), 2),
                   "güc": round(float(np.mean([x[5] for x in sel])), 2)}
            rows.append(row)
            print("  ".join(f"{k}: {v}" for k, v in row.items()))
    with open(os.path.join(RESULTS, "power_sim.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    if anc:
        with open(os.path.join(RESULTS, "power_sim_anchor.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(anc[0]))
            w.writeheader()
            w.writerows(anc)
        model_based()     # 136M keşi lazımdır
        min_effect_power()
        min_effect_basis()
        enriched_power()
        h1_models()
        h1_predicted()
        sequential()
    print("Yazıldı: results/power_sim.csv, results/power_sim_anchor.csv")


if __name__ == "__main__":
    main()
