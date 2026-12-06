#!/usr/bin/env python3
"""İstifadəçi testinin dizaynı üçün əlavə simulyasiyalar (beşli rəy, 06.12.2026; docs/review/five_reviewers_2026-12-06.md).

Rəyçilərin narahatlığı: əsas testdə (H1, A − M sinif × sessiya) A sinfinin əl alternasiyası S0 → S5 0% → 90% artır
(M: 50% → 77%). Ona görə SFB-nin özünün heç bir təsiri olmasa belə, alternasiyanın sürətləndirməsi H1-i "dəstəkləyə"
bilər. Burada üç ssenari simulyasiya olunur (power_sim.py-dəki yazı modeli, iştirakçılar və stimul planı ilə):

  real sıfır      — xərc matrisi təmizlənmiş C-dir, amma "eyni barmaq" əmsalı sıfırlanıb (alternasiya, sıra, düymə
                    effektləri qalır); tanışsızlıq yerini dəyişən hərf sayına mütənasibdir (1 + 0,8·n·e^(−0,35(s−1)));
  real sıfır (ikili tanışsızlıq) — eyni matris, tanışsızlıq power_sim.py-dəki kimi (yerini dəyişən hərf var/yox);
  SESOI           — power_sim.py-nin SESOI matrisi (T_k, k sesoi_calibration.csv-dən), ikili tanışsızlıq;
  proqnoz         — təmizlənmiş C (k = 1).

Hər təkrarda n = 40 iştirakçı simulyasiya olunur, analiz ilk 25 və 40 iştirakçı ilə iki modellə aparılır:
  əsas model      — lmm.fit (analyze_study.py-dəki H1);
  kovariatlı model — + əl alternasiyası (bigram həmin sessiyanın düzülüşündə iki əllə yazılırmı) + yerini dəyişən hərf
                    sayı × sessiya (analyze_study.py, "H1 həssaslıq: kovariatlar").
Rədd qaydası: t(n − 1), iki tərəfli α = 0,05 və mənfi işarə (H1-in istiqaməti). Çıxış: results/study_design_checks.csv.
İstifadə: python study_design_checks.py [--reps 1000]   (power_sim.py-dən sonra; 16 nüvədə ~1 saat)
"""
import argparse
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
from kbd_eval import POS, hand  # noqa: E402
from power_sim import MODEL_NOISE, SEED, practice_block  # noqa: E402

MOVED = {c for c in LAYOUTS["QÜERTY-Az"] if LAYOUTS["QÜERTY-Az"][c] != LAYOUTS["QÜERTY+6"][c]}
NS = (25, 40)
UNFAM_PER_LETTER = 0.8


def null_matrix():
    """Təmizlənmiş C (dhakal_cost.fit_practice_neutral ilə eyni), amma proqnozda 'eyni barmaq' əmsalı = 0."""
    import dhakal_cost as dc
    n, med = dc.medians(dc.load_hist()[0])
    X = dc.design()
    obs = n >= dc.N_MIN
    Xf = np.concatenate([X, np.log(np.maximum(n, 1))[..., None]], axis=2)
    w = np.sqrt(np.minimum(n[obs], dc.W_CAP))
    coef, *_ = np.linalg.lstsq(Xf[obs] * w[:, None], np.log(med[obs]) * w, rcond=None)
    Xf[..., -1] = np.log(np.median(n[obs]))
    full = np.exp(Xf @ coef)
    assert np.allclose(full, dc.fit_practice_neutral(n, med, dc.N_MIN)[0])
    c0 = coef.copy()
    c0[65] = 0.0
    return np.exp(Xf @ c0), float(np.exp(coef[65])), full


def type_sentence(rnd, text, lay, layout, s, base, T, ref, code_of, unfam_mode):
    """power_sim._type_sentence ilə eyni (γ = 1), tanışsızlıq rejimi seçilir: 'ikili' və ya 'say'."""
    t, ev, prev = rnd.uniform(400, 900), [], None
    for w_i, word in enumerate(text.split(" ")):
        if w_i:
            t += base * rnd.lognormvariate(0, 0.2)
            ev.append([round(t, 1), " ", "Space"])
            prev = None
        for i, ch in enumerate(word):
            if prev is not None:
                f = T[POS.index(lay[prev]), POS.index(lay[ch])] / ref
                unfam = 1.0
                if layout == "QÜERTY+6":
                    nm = (prev in MOVED) + (ch in MOVED)
                    decay = np.exp(-0.35 * (s - 1))
                    if unfam_mode == "ikili":
                        unfam = 1 + 1.2 * decay if nm else 1.05
                    else:
                        unfam = 1 + UNFAM_PER_LETTER * nm * decay if nm else 1.05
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


def _rep(args):
    import lmm
    from analyze_study import bigram_classes, clean_word_ikis
    from make_typing_test import CODE_POS
    label, unfam_mode, rep, T, st = args
    rnd = random.Random(SEED * 9_973 + zlib.crc32(label.encode()) % 7919 * 41 + rep)
    cls = bigram_classes()
    ref = float(np.median(T))
    plan = {-0.5: ("QÜERTY-Az", st["pre"] + st["pre_x"]), 0.5: ("QÜERTY+6", st["post"] + st["post_x"])}
    tok = []
    for pid in range(NS[-1]):
        base = rnd.uniform(140, 230)
        for sv, (layout, texts) in plan.items():
            lay = LAYOUTS[layout]
            s = 0 if sv < 0 else 5
            code_of = {ch: next(c for c, p in CODE_POS.items() if p == lay[ch]) for ch in lay}
            for text in texts:
                for b, iki in clean_word_ikis(type_sentence(rnd, text, lay, layout, s, base, T, ref, code_of, unfam_mode)):
                    k = cls(b)
                    if k in ("A", "M"):
                        alt = float(hand(lay[b[0]]) != hand(lay[b[1]]))
                        nm = (b[0] in MOVED) + (b[1] in MOVED)
                        tok.append((pid, b, 0.5 if k == "A" else -0.5, sv, np.log(iki), alt, nm * sv))
    out = [label, unfam_mode, rep]
    for n in NS:
        d = [t for t in tok if t[0] < n]
        cols = list(zip(*d))
        for cov in (False, True):
            f = lmm.fit(cols[4], cols[0], cols[1], cols[2], cols[3], starts=1,
                        covars=np.column_stack([cols[5], cols[6]]) if cov else None)
            b, se = float(f["beta"][3]), float(f["se"][3])
            out += [b, se, float(2 * stats.t.sf(abs(b / se), n - 1))]
    return tuple(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=1000)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from make_typing_test import build_config
    from power_sim import cost_matrices
    cfg = build_config()
    st = {"pre": cfg["sets"][cfg["sessions"][0]["set"]], "post": cfg["sets"][cfg["sessions"][5]["set"]],
          "pre_x": [t for b in cfg["sessions"][0]["baseline"] for t in b], "post_x": practice_block(cfg)}
    T0, sf, full = null_matrix()
    T = cost_matrices()["C məşqsiz"]
    assert np.allclose(T, full)
    k = float(next(csv.DictReader(open(os.path.join(RESULTS, "sesoi_calibration.csv"), encoding="utf-8-sig")))["k (əmsal üzrə)"])
    ref = float(np.median(T))
    print(f"Təmizlənmiş C-də 'eyni barmaq' əmsalı: × {sf:.4f}; real sıfırda × 1. SESOI k = {k}")
    # alternasiyanın təsiri: real sıfır matrisində eyni əl / iki əl orta nisbəti
    alt = np.array([[hand(p) != hand(q) for q in POS] for p in POS])
    print(f"Real sıfır matrisi: iki əl xanalarının ortası / eyni əl xanalarının ortası (i ≠ j) = "
          f"{T0[alt].mean() / T0[~alt & ~np.eye(32, dtype=bool)].mean():.4f}")
    scen = [("real sıfır", "say", T0), ("real sıfır (ikili tanışsızlıq)", "ikili", T0),
            ("SESOI", "ikili", ref * (T / ref) ** k), ("proqnoz (k = 1)", "ikili", T)]
    jobs = [(lab, um, r, Tm, st) for lab, um, Tm in scen for r in range(a.reps)]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(_rep, jobs, chunksize=2))
    rows = []
    for lab, um, _ in scen:
        sel = [x for x in out if x[0] == lab]
        for ni, n in enumerate(NS):
            for ci, model in enumerate(("əsas model", "kovariatlı model")):
                j = 3 + 6 * ni + 3 * ci
                b = np.array([x[j] for x in sel])
                p = np.array([x[j + 2] for x in sel])
                rej = (p < 0.05) & (b < 0)
                rows.append({"ssenari": lab, "tanışsızlıq": um, "n": n, "model": model, "təkrar": len(sel),
                             "orta əmsal": round(float(b.mean()), 4), "əmsalın SD-si": round(float(b.std(ddof=1)), 4),
                             "rədd (p < 0,05, əmsal < 0)": round(float(rej.mean()), 4),
                             "MC xətası (±1,96·SE)": round(float(1.96 * np.sqrt(rej.mean() * (1 - rej.mean()) / len(sel))), 4)})
                print("  ".join(f"{q}: {v}" for q, v in rows[-1].items()))
    with open(os.path.join(RESULTS, "study_design_checks.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("Yazıldı: results/study_design_checks.csv")


if __name__ == "__main__":
    main()
