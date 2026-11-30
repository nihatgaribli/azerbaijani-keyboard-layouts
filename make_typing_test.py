#!/usr/bin/env python3
"""Yazı testi proqramının (study/typing_test.html) yığılması.

Şablon: study/typing_test_template.html. Ona stimullar (docs/stimuli/stimuli.csv),
məşq hovuzu (practice.csv), düzülüş xəritələri (KeyboardEvent.code → hərf; düzülüş
yoxlaması üçün) və sessiya planı yerləşdirilir. Nəticə tək, oflayn işləyən HTML faylıdır.

Sessiya planı (docs/user_study_plan.md):
  0: QÜERTY-Az, 3 isinmə cümləsi + set 0
  1–5: QÜERTY+6, 15 dəq məşq + set 1–5 (məşq cümlələri sessiyalar arasında təkrarlanmır)
  6: QÜERTY-Az, 3 isinmə cümləsi + set 6

İstifadə: python make_typing_test.py
"""
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import LAYOUTS  # noqa: E402
from kbd_eval import POS  # noqa: E402

VERSION = "1.1"
STIM = os.path.join(ROOT, "docs", "stimuli")
TEMPLATE = os.path.join(ROOT, "study", "typing_test_template.html")
OUT = os.path.join(ROOT, "study", "typing_test.html")
PRACTICE_MIN = 15
WARMUP_N = 3
BREAK_SEC = 60       # sessiya 0: test → fasilə → baza hissəsi 1 → fasilə → baza hissəsi 2
PRACTICE_STEP = 70   # sessiya başına məşq hovuzunda sürüşmə (15 dəq ≈ 30–40 cümlə)

# KeyboardEvent.code → (sıra, sütun)
CODES = [["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY", "KeyU", "KeyI", "KeyO", "KeyP",
          "BracketLeft", "BracketRight"],
         ["KeyA", "KeyS", "KeyD", "KeyF", "KeyG", "KeyH", "KeyJ", "KeyK", "KeyL", "Semicolon", "Quote"],
         ["KeyZ", "KeyX", "KeyC", "KeyV", "KeyB", "KeyN", "KeyM", "Comma", "Period"]]
CODE_POS = {CODES[r][c]: (r, c) for (r, c) in POS}


def code_map(layout):
    inv = {pos: ch for ch, pos in layout.items()}
    return {code: inv[pos] for code, pos in CODE_POS.items()}


def read_sets():
    sets = {}
    with open(os.path.join(STIM, "stimuli.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            sets.setdefault(int(r["set"]), []).append(r["cümlə"])
    return sets


def read_practice():
    with open(os.path.join(STIM, "practice.csv"), encoding="utf-8-sig") as f:
        return [r["cümlə"] for r in csv.DictReader(f)]


def read_baseline():
    """Sessiya 0 baza bloku (make_baseline_block.py): hissələr üzrə siyahılar."""
    parts = {}
    with open(os.path.join(STIM, "baseline_block.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            parts.setdefault(int(r["hissə"]), []).append(r["cümlə"])
    return [parts[k] for k in sorted(parts)]


def build_config(baseline=True):
    sets = read_sets()
    practice = read_practice()
    assert len(sets) == 7 and all(len(v) == 15 for v in sets.values()), "7 × 15 set gözlənilir"
    n_main = len(practice) - 2 * WARMUP_N               # sonuncu 6 cümlə isinmə üçün
    assert 5 * PRACTICE_STEP <= n_main
    sessions = {0: {"layout": "QÜERTY-Az", "set": 0, "practiceMin": 0,
                    "warmup": practice[n_main:n_main + WARMUP_N]},
                6: {"layout": "QÜERTY-Az", "set": 6, "practiceMin": 0,
                    "warmup": practice[n_main + WARMUP_N:]}}
    for s in range(1, 6):
        off = (s - 1) * PRACTICE_STEP
        sessions[s] = {"layout": "QÜERTY+6", "set": s, "practiceMin": PRACTICE_MIN, "warmup": [],
                       "practiceOrder": list(range(off, n_main)) + list(range(0, off))}
    if baseline:      # altıncı rəy: test setindən sonra fasilələrlə sabit baza bloku (yalnız sessiya 0)
        sessions[0].update({"baseline": read_baseline(), "breakSec": BREAK_SEC})
        flat = [t for b in sessions[0]["baseline"] for t in b]
        assert not set(flat) & ({t for v in sets.values() for t in v} | set(practice)), "baza bloku test/məşq ilə kəsişir"
    layouts = {n: code_map(LAYOUTS[n]) for n in ("QÜERTY-Az", "QÜERTY+6")}
    # yoxlama: iki düzülüş tam olaraq 12 düymədə fərqlənməlidir
    diff = [c for c in CODE_POS if layouts["QÜERTY-Az"][c] != layouts["QÜERTY+6"][c]]
    assert len(diff) == 12, diff
    return {"version": VERSION, "sets": sets, "practice": practice, "layouts": layouts,
            "sessions": dict(sorted(sessions.items()))}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = build_config()
    tpl = open(TEMPLATE, encoding="utf-8").read()
    marker = "/*__CONFIG__*/null"
    assert tpl.count(marker) == 1
    payload = json.dumps(cfg, ensure_ascii=False)
    assert "</" not in payload
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(tpl.replace(marker, payload))
    print(f"Yazıldı: {os.path.relpath(OUT, ROOT)} (versiya {VERSION}; "
          f"{sum(len(v) for v in cfg['sets'].values())} test, {len(cfg['practice'])} məşq, "
          f"{sum(len(b) for b in cfg['sessions'][0]['baseline'])} baza cümləsi)")


if __name__ == "__main__":
    main()
