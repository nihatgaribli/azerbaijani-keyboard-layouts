#!/usr/bin/env python3
"""SÜNİ yazı testi məlumatı (yalnız analyze_study.py-ni sınamaq üçün; nəticə deyil!).

study/typing_test.html ilə eyni JSON formatında iştirakçı × sessiya faylları yaradır.
Yazı modeli (məlum effekt):
  IKI = baza_iştirakçı × (1 + SFB_EFF · SFB(bigram, düzülüş)) × tanışsızlıq × lognormal küy
  tanışsızlıq: QÜERTY+6 sessiyalarında yerini dəyişən hərfli bigramlar üçün 1 + 1.2·e^(−0.35(s−1)),
               qalanları 1.05; sessiya 6-da (QÜERTY) 1.02.
  Hər sözdə 4% ehtimalla səhv hərf + Backspace + düzgün hərf.
  Müdaxilə səhvi: yerini dəyişən hərfdə o biri düzülüşdəki yerin basılması + Backspace; ehtimal QÜERTY+6 sessiyalarında
  INTR_P · e^(−0.3(s−1)), sessiya 6-da (QÜERTY) INTR_P6, sessiya 0-da yoxdur.
İstifadə: python tests/simulate_study.py OUT_DIR [--n 25] [--sfb 0.35] [--seed 1] [--bad P99]
"""
import argparse
import csv
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import LAYOUTS  # noqa: E402
from kbd_eval import finger, hand  # noqa: E402
from make_typing_test import CODE_POS, build_config  # noqa: E402

MOVED = {c for c in LAYOUTS["QÜERTY-Az"] if LAYOUTS["QÜERTY-Az"][c] != LAYOUTS["QÜERTY+6"][c]}


INTR_P, INTR_P6 = 0.06, 0.02


def is_sfb(a, b, lay):
    return a != b and hand(lay[a]) == hand(lay[b]) and finger(lay[a]) == finger(lay[b])


def simulate_trial(text, lay, s, base, sfb_eff, rnd, code_of, noise=0.25):
    q6 = lay is LAYOUTS["QÜERTY+6"]
    other = LAYOUTS["QÜERTY-Az" if q6 else "QÜERTY+6"]
    inv = {p: c for c, p in lay.items()}
    p_intr = INTR_P * math.exp(-0.3 * (s - 1)) if q6 else (INTR_P6 if s == 6 else 0.0)
    t, ev = rnd.uniform(400, 900), []
    prev = None
    for w_i, word in enumerate(text.split(" ")):
        if w_i:
            t += base * rnd.lognormvariate(0, 0.2)
            ev.append([round(t, 1), " ", "Space"])
            prev = None
        for i, ch in enumerate(word):
            if prev is not None:
                f = 1 + sfb_eff * is_sfb(prev, ch, lay)
                unfam = 1.0
                if lay is LAYOUTS["QÜERTY+6"]:
                    unfam = 1 + 1.2 * math.exp(-0.35 * (s - 1)) if (prev in MOVED or ch in MOVED) else 1.05
                elif s == 6:
                    unfam = 1.02
                t += base * f * unfam * rnd.lognormvariate(0, noise)
            else:
                t += base * rnd.lognormvariate(0, 0.2)
            if i == 1 and rnd.random() < 0.04:          # səhv + düzəliş
                ev.append([round(t, 1), "x", code_of["x"]])
                t += 250
                ev.append([round(t, 1), "Backspace", "Backspace"])
                t += 150
            if ch in MOVED and rnd.random() < p_intr:     # müdaxilə: o biri düzülüşdəki yer
                pos = other[ch]
                ev.append([round(t, 1), inv[pos], next(c for c, p in CODE_POS.items() if p == pos)])
                t += 250
                ev.append([round(t, 1), "Backspace", "Backspace"])
                t += 150
            ev.append([round(t, 1), ch, code_of[ch]])
            prev = ch
    t += 300
    ev.append([round(t, 1), "Enter", "Enter"])
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--sfb", type=float, default=0.35)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--bad", default=None, help="bu iştirakçının sessiya 2-si səhv düzülüşlə")
    a = ap.parse_args()
    cfg = build_config()
    rnd = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    pids = [f"P{i:02d}" for i in range(1, a.n + 1)] + ([a.bad] if a.bad else [])
    for pid in pids:
        base = rnd.uniform(140, 230)
        for s, plan in cfg["sessions"].items():
            lay = LAYOUTS[plan["layout"]]
            typed_lay = LAYOUTS["QÜERTY-Az"] if (pid == a.bad and s == 2) else lay
            inv = {pos: ch for ch, pos in typed_lay.items()}
            # hansı fiziki düymə basılır: yazılan hərfin typed_lay-dəki yeri
            code_of = {ch: next(c for c, p in CODE_POS.items() if p == typed_lay[ch]) for ch in typed_lay}
            trials, checked, mism = [], 0, 0
            items = [("test", i, t, None) for i, t in enumerate(cfg["sets"][plan["set"]], 1)]
            if s == 5:      # H1 məlumatı: məşqin ilk 25 cümləsi (analyze_study.PRACTICE_K); real proqramda testdən əvvəldir
                items = [("practice", i, cfg["practice"][j], None) for i, j in enumerate(plan["practiceOrder"][:25], 1)] + items
            for k, blk in enumerate(plan.get("baseline", []), 1):      # sessiya 0: testdən sonra baza bloku
                items += [("baseline", i, t, k) for i, t in enumerate(blk, 1)]
            for phase, i, text, blk in items:
                ev = simulate_trial(text, lay, s, base, a.sfb, rnd, code_of)
                exp = cfg["layouts"][plan["layout"]]
                for _, k, code in ev:
                    if code in exp and len(k) == 1:
                        checked += 1
                        mism += exp[code] != k
                trials.append({"phase": phase, "index": i, "presented": text, "transcribed": text,
                               "layout_mismatches": 0, "events": ev, **({"block": blk} if blk else {})})
            d = {"app": "az-typing-test", "version": cfg["version"], "participant": pid, "session": s,
                 "layout": plan["layout"], "set": plan["set"], "started": f"2026-11-{10 + s:02d}T09:00:00Z",
                 "finished": f"2026-11-{10 + s:02d}T09:30:00Z", "user_agent": "simulate_study.py",
                 "layout_check": {"checked": checked, "mismatches": mism}, "trials": trials, "_sünidir": True}
            with open(os.path.join(a.out, f"{pid}_S{s}_sim.json"), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
    del inv
    print(f"Süni məlumat: {len(pids)} iştirakçı × 7 sessiya → {a.out}")


if __name__ == "__main__":
    main()
