#!/usr/bin/env python3
"""Azərbaycan dili üçün klaviatura düzülüşlərinin müqayisəsi.

QÜERTY-Az (Windows "Azerbaijani Latin"), PÜŞUD (Windows "Azerbaijani (Standard)",
AMEA, 2013 milli standart) və simulated annealing ilə tapılmış optimal düzülüş
eyni korpus və eyni xərc modeli ilə qiymətləndirilir.

İstifadə: python3 kbd_eval.py corpus.txt
"""
import collections
import math
import random
import sys

# ---- Klaviatura həndəsəsi (ANSI, 32 hərf yeri) ------------------------------
# (sıra, sütun): sıra 0=yuxarı, 1=orta(home), 2=aşağı
ROWS = {
    0: 12,  # Q W E R T Y U I O P [ ]
    1: 11,  # A S D F G H J K L ; '
    2: 9,   # Z X C V B N M , .
}
POS = [(r, c) for r in (0, 1, 2) for c in range(ROWS[r])]

# Barmaq: 0=sol çeçələ,1=sol adsız,2=sol orta,3=sol şəhadət,
#         4=sağ şəhadət,5=sağ orta,6=sağ adsız,7=sağ çeçələ
def finger(pos):
    r, c = pos
    if c <= 3:
        return [0, 1, 2, 3][c]
    if c == 4:
        return 3
    if c == 5:
        return 4
    if c == 6:
        return 4
    if c == 7:
        return 5
    if c == 8:
        return 6
    return 7  # 9,10,11 -> sağ çeçələ

def hand(pos):
    return 0 if finger(pos) <= 3 else 1

# Baza səy (Carpalx ruhunda sadələşdirilmiş): orta sıra şəhadət/orta ən ucuz
BASE = {
    0: [3.0, 2.0, 1.6, 1.8, 2.6, 3.0, 1.8, 1.6, 2.0, 3.0, 3.6, 4.2],
    1: [1.6, 0.6, 0.2, 0.0, 1.0, 1.0, 0.0, 0.2, 0.6, 1.6, 2.4],
    2: [3.2, 2.6, 2.0, 1.6, 2.8, 2.4, 1.6, 2.0, 2.6],
}

def base_effort(pos):
    r, c = pos
    return BASE[r][c]

# ---- Düzülüşlər ---------------------------------------------------------------
def from_rows(top, home, bottom):
    letters = list(top) + list(home) + list(bottom)
    assert len(letters) == len(POS), (len(letters), len(POS))
    return {ch: POS[i] for i, ch in enumerate(letters)}

QUERTY_AZ = from_rows("qüertyuiopöğ", "asdfghjklıə", "zxcvbnmçş")
PUSUD = from_rows("püşudbmyohxj", "gısarnəlicğ", "çfvtkeqzö")

ALPHABET = set("abcçdeəfgğhxıijkqlmnoöprsştuüvyz")
assert set(QUERTY_AZ) == ALPHABET and set(PUSUD) == ALPHABET

# ---- Korpus statistikası ------------------------------------------------------
def az_lower(s):
    """Azərbaycan qaydası ilə kiçik hərf: I → ı, İ → i (str.lower() isə I → i, İ → i + nöqtə verir).
    06.11.2026-dan bütün analizlər bu qaydanı istifadə edir (əvvəl generic lower() idi)."""
    return s.replace("İ", "i").replace("I", "ı").lower()


def load_stats(path):
    uni = collections.Counter()
    bi = collections.Counter()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = az_lower(line)
            for word in line.split():
                w = [ch for ch in word if ch in ALPHABET]
                uni.update(w)
                bi.update(zip(w, w[1:]))
    return uni, bi

# ---- Xərc modeli --------------------------------------------------------------
SFB_PEN = 3.0        # eyni barmaqla ardıcıl iki fərqli hərf
ROW_JUMP_PEN = 1.5   # eyni əldə yuxarı<->aşağı sıra sıçrayışı
SAME_HAND_PEN = 0.3  # eyni əllə ardıcıl basma (alternasiyanın olmaması)

def score(layout, uni, bi):
    U = sum(uni.values())
    B = sum(bi.values())
    base = sum(n * base_effort(layout[ch]) for ch, n in uni.items()) / U
    pen = 0.0
    for (a, b), n in bi.items():
        pa, pb = layout[a], layout[b]
        if hand(pa) != hand(pb):
            continue
        p = SAME_HAND_PEN
        if a != b and finger(pa) == finger(pb):
            p += SFB_PEN
        if abs(pa[0] - pb[0]) == 2:
            p += ROW_JUMP_PEN
        pen += n * p
    return base + pen / B

def metrics(layout, uni, bi):
    U = sum(uni.values())
    B = sum(bi.values())
    row = collections.Counter()
    fing = collections.Counter()
    for ch, n in uni.items():
        row[layout[ch][0]] += n
        fing[finger(layout[ch])] += n
    sfb = alt = jump = 0
    for (a, b), n in bi.items():
        pa, pb = layout[a], layout[b]
        if hand(pa) != hand(pb):
            alt += n
        else:
            if a != b and finger(pa) == finger(pb):
                sfb += n
            if abs(pa[0] - pb[0]) == 2:
                jump += n
    left = sum(fing[i] for i in range(4))
    return {
        "Orta sıra %": 100 * row[1] / U,
        "Yuxarı sıra %": 100 * row[0] / U,
        "Aşağı sıra %": 100 * row[2] / U,
        "Sol əl %": 100 * left / U,
        "Çeçələ barmaqlar %": 100 * (fing[0] + fing[7]) / U,
        "Eyni barmaq bigram %": 100 * sfb / B,
        "Əl alternasiyası %": 100 * alt / B,
        "Sıra sıçrayışı %": 100 * jump / B,
        "Xərc (aşağı=yaxşı)": score(layout, uni, bi),
    }

# ---- Optimallaşdırma ---------------------------------------------------------
def anneal(uni, bi, start, iters=60000, t0=0.3, seed=0):
    rnd = random.Random(seed)
    letters = sorted(start)
    cur = dict(start)
    cur_s = score(cur, uni, bi)
    best, best_s = dict(cur), cur_s
    for i in range(iters):
        t = t0 * (1 - i / iters) + 1e-4
        a, b = rnd.sample(letters, 2)
        cur[a], cur[b] = cur[b], cur[a]
        s = score(cur, uni, bi)
        if s < cur_s or rnd.random() < math.exp((cur_s - s) / t):
            cur_s = s
            if s < best_s:
                best, best_s = dict(cur), s
        else:
            cur[a], cur[b] = cur[b], cur[a]
    return best, best_s

def greedy_swaps(uni, bi, start, k):
    """QÜERTY-dən başlayaraq ən faydalı k cüt dəyişikliyi."""
    cur = dict(start)
    letters = sorted(cur)
    steps = []
    for _ in range(k):
        base_s = score(cur, uni, bi)
        best = None
        for i, a in enumerate(letters):
            for b in letters[i + 1:]:
                cur[a], cur[b] = cur[b], cur[a]
                s = score(cur, uni, bi)
                cur[a], cur[b] = cur[b], cur[a]
                if best is None or s < best[0]:
                    best = (s, a, b)
        if best[0] >= base_s:
            break
        _, a, b = best
        cur[a], cur[b] = cur[b], cur[a]
        steps.append((a, b, best[0]))
    return cur, steps

def render(layout):
    inv = {v: k for k, v in layout.items()}
    out = []
    for r in (0, 1, 2):
        out.append(" " * r + " ".join(inv.get((r, c), "·") for c in range(ROWS[r])))
    return "\n".join(out)

if __name__ == "__main__":
    uni, bi = load_stats(sys.argv[1])
    # Bigramları top-N ilə sürətləndir (kütlənin ~99%-i)
    top_bi = collections.Counter(dict(bi.most_common(600)))
    cover = sum(top_bi.values()) / sum(bi.values())
    print(f"Hərf: {sum(uni.values()):,}  Bigram: {sum(bi.values()):,}  (top-600 örtüyü {cover:.1%})\n")

    best = None
    for seed in range(4):
        lay, s = anneal(uni, top_bi, QUERTY_AZ, seed=seed)
        if best is None or s < best[1]:
            best = (lay, s)
    OPT = best[0]

    swap_lay, steps = greedy_swaps(uni, top_bi, QUERTY_AZ, 6)

    layouts = {"QÜERTY-Az": QUERTY_AZ, "PÜŞUD": PUSUD, "QÜERTY+6 dəyişmə": swap_lay, "Optimal (SA)": OPT}
    rows = {name: metrics(l, uni, bi) for name, l in layouts.items()}
    keys = list(next(iter(rows.values())).keys())
    print(f"{'Metrika':24}" + "".join(f"{n:>18}" for n in layouts))
    for k in keys:
        print(f"{k:24}" + "".join(f"{rows[n][k]:>18.2f}" for n in layouts))

    print("\nQÜERTY-dən ən faydalı dəyişmələr:")
    for a, b, s in steps:
        print(f"  {a} <-> {b}   xərc -> {s:.3f}")
    for name, l in layouts.items():
        print(f"\n{name}:\n{render(l)}")
