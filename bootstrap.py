#!/usr/bin/env python3
"""Bootstrap 95% güvən intervalları (faiz/percentile üsulu), 3 korpus × 4 düzülüş.

Yenidən seçim vahidi mətn vahididir, hərf deyil:
  kitab — cümlə (fayl əlifba sırasındadır, kitab mənsubiyyəti itib),
  şərh — şərh, vikipediya — məqalə (wiki.txt-də boş sətirlə ayrılır).
Hər vahid üçün kifayət edən statistikalar (baza səy cəmi, SFB sayı və s.) bir dəfə
hesablanır; hər təkrar yalnız çəkili cəmdir. Fərqlər cütləşmişdir (eyni nümunə).

İstifadə: python bootstrap.py
Nəticə: results/bootstrap_ci.csv
"""
import csv
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import kbd_eval  # noqa: E402
from analysis import CORPORA, DATA, LAYOUTS, RESULTS  # noqa: E402
from kbd_eval import ALPHABET, az_lower, base_effort, finger, hand, load_stats, metrics  # noqa: E402

SEED = 42
N_BOOT = 2000
UNITS = {"kitab": "line", "şərh": "line", "vikipediya": "blank"}  # vahid ayırıcısı
CHARS = sorted(ALPHABET)
CH2ID = {ch: i for i, ch in enumerate(CHARS)}
NC = len(CHARS)
COLS = ["base", "row0", "row1", "row2", "left", "pinky", "sfb", "alt", "jump", "pen"]
DIFFS = [("QÜERTY+6", "PÜŞUD"), ("QÜERTY+6", "QÜERTY-Az"), ("PÜŞUD", "QÜERTY-Az")]


def read_units(path, mode):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if mode == "blank":
        return [u for u in text.split("\n\n") if u.strip()]
    return [u for u in text.split("\n") if u.strip()]


def encode(units):
    """load_stats() ilə eyni tokenləşmə; hər hərf/bigram üçün (vahid, id) cütləri."""
    u_unit, u_id, b_unit, b_id = [], [], [], []
    for k, unit in enumerate(units):
        for line in unit.split("\n"):
            line = az_lower(line)
            for word in line.split():
                w = [CH2ID[ch] for ch in word if ch in ALPHABET]
                if not w:
                    continue
                u_id.extend(w)
                u_unit.extend([k] * len(w))
                b_id.extend(a * NC + b for a, b in zip(w, w[1:]))
                b_unit.extend([k] * (len(w) - 1))
    return (np.array(u_unit), np.array(u_id), np.array(b_unit), np.array(b_id))


def layout_weights(layout):
    """Hər hərf və bigram üçün kbd_eval.metrics()/score() ilə eyni çəkilər."""
    wu = {c: np.zeros(NC) for c in COLS[:6]}
    wb = {c: np.zeros(NC * NC) for c in COLS[6:]}
    for ch, pos in layout.items():
        i = CH2ID[ch]
        wu["base"][i] = base_effort(pos)
        wu[f"row{pos[0]}"][i] = 1
        wu["left"][i] = finger(pos) <= 3
        wu["pinky"][i] = finger(pos) in (0, 7)
    for a, pa in layout.items():
        for b, pb in layout.items():
            j = CH2ID[a] * NC + CH2ID[b]
            if hand(pa) != hand(pb):
                wb["alt"][j] = 1
                continue
            sfb = a != b and finger(pa) == finger(pb)
            jump = abs(pa[0] - pb[0]) == 2
            wb["sfb"][j] = sfb
            wb["jump"][j] = jump
            wb["pen"][j] = (kbd_eval.SAME_HAND_PEN + kbd_eval.SFB_PEN * sfb
                            + kbd_eval.ROW_JUMP_PEN * jump)
    return wu, wb


def to_metrics(T, U, B):
    """T: {sütun: massiv} cəmlər → kbd_eval.metrics() açarları ilə metriklər."""
    return {
        "Orta sıra %": 100 * T["row1"] / U,
        "Yuxarı sıra %": 100 * T["row0"] / U,
        "Aşağı sıra %": 100 * T["row2"] / U,
        "Sol əl %": 100 * T["left"] / U,
        "Çeçələ barmaqlar %": 100 * T["pinky"] / U,
        "Eyni barmaq bigram %": 100 * T["sfb"] / B,
        "Əl alternasiyası %": 100 * T["alt"] / B,
        "Sıra sıçrayışı %": 100 * T["jump"] / B,
        "Xərc (aşağı=yaxşı)": T["base"] / U + T["pen"] / B,
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    weights = {n: layout_weights(lay) for n, lay in LAYOUTS.items()}
    rows = []
    for c, fname in CORPORA.items():
        path = os.path.join(DATA, fname)
        units = read_units(path, UNITS[c])
        n = len(units)
        u_unit, u_id, b_unit, b_id = encode(units)

        # Vahid × sütun matrisi: [U, B, (düzülüş başına COLS)]
        names = ["U", "B"] + [f"{lay}|{col}" for lay in LAYOUTS for col in COLS]
        S = np.empty((n, len(names)))
        S[:, 0] = np.bincount(u_unit, minlength=n)
        S[:, 1] = np.bincount(b_unit, minlength=n)
        j = 2
        for lay in LAYOUTS:
            wu, wb = weights[lay]
            for col in COLS:
                if col in wu:
                    S[:, j] = np.bincount(u_unit, weights=wu[col][u_id], minlength=n)
                else:
                    S[:, j] = np.bincount(b_unit, weights=wb[col][b_id], minlength=n)
                j += 1

        def metrics_from(tot):
            out = {}
            for lay in LAYOUTS:
                T = {col: tot[..., names.index(f"{lay}|{col}")] for col in COLS}
                out[lay] = to_metrics(T, tot[..., 0], tot[..., 1])
            return out

        point = metrics_from(S.sum(axis=0))
        uni, bi = load_stats(path)
        for lay, layout in LAYOUTS.items():
            ref = metrics(layout, uni, bi)
            for key, v in point[lay].items():
                assert abs(v - ref[key]) < 1e-9, (c, lay, key, v, ref[key])

        rng = np.random.default_rng(SEED)
        boot = np.empty((N_BOOT, len(names)))
        for r in range(N_BOOT):
            counts = np.bincount(rng.integers(0, n, n), minlength=n)
            boot[r] = counts @ S
        bm = metrics_from(boot)

        print(f"\n== {c}: {n:,} vahid, {N_BOOT} təkrar")
        for lay in LAYOUTS:
            for key in point[lay]:
                lo, hi = np.percentile(bm[lay][key], [2.5, 97.5])
                rows.append({"korpus": c, "vahid sayı": n, "müqayisə": lay, "metrika": key,
                             "nöqtə": round(float(point[lay][key]), 4),
                             "CI 2.5%": round(float(lo), 4), "CI 97.5%": round(float(hi), 4),
                             "SE": round(float(bm[lay][key].std(ddof=1)), 4)})
            sfb, cost = "Eyni barmaq bigram %", "Xərc (aşağı=yaxşı)"
            print(f"  {lay:10} SFB {point[lay][sfb]:6.2f} "
                  f"[{np.percentile(bm[lay][sfb], 2.5):6.2f}, {np.percentile(bm[lay][sfb], 97.5):6.2f}]"
                  f"   xərc {point[lay][cost]:.3f} "
                  f"[{np.percentile(bm[lay][cost], 2.5):.3f}, {np.percentile(bm[lay][cost], 97.5):.3f}]")
        for a, b in DIFFS:
            for key in point[a]:
                d = bm[a][key] - bm[b][key]
                lo, hi = np.percentile(d, [2.5, 97.5])
                rows.append({"korpus": c, "vahid sayı": n, "müqayisə": f"{a} − {b}", "metrika": key,
                             "nöqtə": round(float(point[a][key] - point[b][key]), 4),
                             "CI 2.5%": round(float(lo), 4), "CI 97.5%": round(float(hi), 4),
                             "SE": round(float(d.std(ddof=1)), 4)})
                if key in ("Eyni barmaq bigram %", "Xərc (aşağı=yaxşı)", "Orta sıra %",
                           "Çeçələ barmaqlar %"):
                    print(f"  {a} − {b}: {key:22} {point[a][key] - point[b][key]:+8.3f} "
                          f"[{lo:+.3f}, {hi:+.3f}]{'' if lo <= 0 <= hi else '  *'}")

    with open(os.path.join(RESULTS, "bootstrap_ci.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\n* = 95% CI sıfırı əhatə etmir.  Yazıldı: {os.path.join(RESULTS, 'bootstrap_ci.csv')}")


if __name__ == "__main__":
    main()
