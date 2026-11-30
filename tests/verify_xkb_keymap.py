#!/usr/bin/env python3
"""xkbcli ilə kompilyasiya olunmuş keymap-ların müqayisəsi (Linux faylının yoxlanması).

Kompilyasiya (Docker, Alpine 3.20: xkbcli 1.7.0, xkeyboard-config 2.41):
  xkbcli compile-keymap --include DIR --include-defaults --layout az_qwerty6 > az_qwerty6.xkb
  xkbcli compile-keymap --layout az --variant latin                          > az_latin.xkb
Yoxlanılır: 32 hərf düyməsi = analysis.QUERTY_6 (kiçik + böyük, i/İ və ı/I), qalan BÜTÜN düymələr
az(latin) ilə eyni (rəqəmlər, ₼, durğu işarələri, level3).
İstifadə: python tests/verify_xkb_keymap.py az_qwerty6.xkb az_latin.xkb
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import QUERTY_6  # noqa: E402
from make_keyboards import POS_SC, XKB_NAME, XKB_SYM  # noqa: E402


def symbols(path):
    text = open(path, encoding="utf-8").read()
    sec = text[text.index("xkb_symbols"):]
    out = {}
    for m in re.finditer(r"key <(\w+)>\s*\{(.*?)\};", sec, flags=re.S):
        lst = re.search(r"\[([^\]]*)\]", m.group(2))
        if lst:
            out[m.group(1)] = [s.strip() for s in lst.group(1).split(",")]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    new, ref = symbols(sys.argv[1]), symbols(sys.argv[2])
    want = {}
    for ch, pos in QUERTY_6.items():
        want[XKB_NAME[POS_SC[pos]]] = list(XKB_SYM.get(ch, (ch, ch.upper())))
    bad = {k: (new.get(k, [])[:2], v) for k, v in want.items() if new.get(k, [])[:2] != v}
    print(f"1) 32 hərf düyməsi = QÜERTY+6 (kiçik, böyük): {'OK' if not bad else 'XƏTA ' + str(bad)}")
    others = sorted(set(ref) - set(want))
    diff = {k: (ref[k], new.get(k)) for k in others if ref[k] != new.get(k)}
    print(f"2) Qalan {len(others)} düymə az(latin) ilə eyni: {'OK' if not diff else 'XƏTA ' + str(diff)}")
    print(f"   nümunə: <AE02> {new.get('AE02')}, <AE04> {new.get('AE04')}")
    sys.exit(0 if not bad and not diff else 1)


if __name__ == "__main__":
    main()
