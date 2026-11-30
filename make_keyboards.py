#!/usr/bin/env python3
"""QÜERTY+6 klaviatura fayllarının yaradılması (Windows MSKLC, Linux xkb, macOS keylayout).

Mənbə: Windows "Azerbaijani Latin" (KBDAZEL) — kbdlayout.info KLC ixracı
(data/raw/KBDAZEL_kbdlayout.info.klc, UTF-16) və xkeyboard-config symbols/az
(data/raw/xkb_symbols_az). Hərf olmayan bütün düymələr (rəqəmlər, durğu, AltGr: @ ₼)
KBDAZEL-dən olduğu kimi götürülür; yalnız 6 cüt hərf dəyişdirilir (analysis.SWAPS).
Hər hərf öz kiçik/böyük forması ilə köçür (i/İ və ı/I cütləri qorunur); Windows-da VK kodu
da hərflə köçür, beləliklə Ctrl+C kimi qısayollar hərfə bağlı qalır.

Yoxlamalar: KLC-dən oxunan baza düzülüş = kbd_eval.QUERTY_AZ; yaradılan hər fayl geri
oxunur və hərf yerləri analysis.QUERTY_6 ilə müqayisə olunur.

İstifadə: python make_keyboards.py
Nəticə: keyboards/windows/KBDAZQ6.klc, keyboards/linux/az_qwerty6, keyboards/macos/Azerbaijani-QWERTY6.keylayout
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import QUERTY_6  # noqa: E402
from kbd_eval import POS, QUERTY_AZ  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "keyboards")

# (sıra, sütun) → Windows skan-kodu
ROW_SC = {0: 0x10, 1: 0x1E, 2: 0x2C}
POS_SC = {(r, c): ROW_SC[r] + c for (r, c) in POS}
SC_POS = {v: k for k, v in POS_SC.items()}

# Windows skan-kodu → xkb düymə adı / macOS virtual düymə kodu (ANSI/ISO)
XKB_NAME = {**{0x10 + i: f"AD{i + 1:02d}" for i in range(12)},
            **{0x1E + i: f"AC{i + 1:02d}" for i in range(11)},
            **{0x2C + i: f"AB{i + 1:02d}" for i in range(10)}}
MAC_CODE = {0x02: 18, 0x03: 19, 0x04: 20, 0x05: 21, 0x06: 23, 0x07: 22, 0x08: 26, 0x09: 28,
            0x0A: 25, 0x0B: 29, 0x0C: 27, 0x0D: 24,
            0x10: 12, 0x11: 13, 0x12: 14, 0x13: 15, 0x14: 17, 0x15: 16, 0x16: 32, 0x17: 34,
            0x18: 31, 0x19: 35, 0x1A: 33, 0x1B: 30,
            0x1E: 0, 0x1F: 1, 0x20: 2, 0x21: 3, 0x22: 5, 0x23: 4, 0x24: 38, 0x25: 40, 0x26: 37,
            0x27: 41, 0x28: 39, 0x29: 50, 0x2B: 42,
            0x2C: 6, 0x2D: 7, 0x2E: 8, 0x2F: 9, 0x30: 11, 0x31: 45, 0x32: 46, 0x33: 43, 0x34: 47,
            0x35: 44, 0x39: 49, 0x56: 10}
XKB_SYM = {"ü": ("udiaeresis", "Udiaeresis"), "ö": ("odiaeresis", "Odiaeresis"),
           "ğ": ("gbreve", "Gbreve"), "ı": ("idotless", "I"), "i": ("i", "Iabovedot"),
           "ə": ("schwa", "SCHWA"), "ç": ("ccedilla", "Ccedilla"), "ş": ("scedilla", "Scedilla")}

NAME = "Azerbaijani QWERTY+6 (experimental)"
AUTHOR = "Nihat Garibli"


# ---- KLC ---------------------------------------------------------------------
def klc_char(tok):
    """KLC xanası → simvol (None = yoxdur)."""
    if tok == "-1":
        return None
    if len(tok) == 1:
        return tok
    return chr(int(tok.rstrip("@"), 16))


def read_klc(path):
    text = open(path, "rb").read().decode("utf-16")
    lines = text.splitlines()
    i0 = lines.index("LAYOUT\t\t// an extra '@' at the end is a dead key")
    i1 = next(i for i in range(i0, len(lines)) if lines[i].startswith("KEYNAME"))
    rows = {}
    for ln in lines[i0 + 1:i1]:
        if not ln.strip() or ln.startswith("//"):
            continue
        body, _, comment = ln.partition("//")
        f = body.split()
        sc = int(f[0], 16)
        rows[sc] = {"vk": f[1], "cap": f[2], "cells": f[3:], "comment": comment.strip(), "line": ln}
    return lines, i0, i1, rows


def base_letters(rows):
    """KLC-dən hərf → skan-kodu (yalnız 32 hərf yeri)."""
    out = {}
    for sc in POS_SC.values():
        out[klc_char(rows[sc]["cells"][0])] = sc
    return out


def permuted_rows(rows):
    """QÜERTY+6: hər hərf yerinə həmin hərfin KBDAZEL sətri (VK, Cap, simvollar) gəlir."""
    src = base_letters(rows)
    new = dict(rows)
    for ch, pos in QUERTY_6.items():
        new[POS_SC[pos]] = rows[src[ch]]
    return new


def write_klc(lines, i0, i1, rows, new, path):
    out = [f"; {NAME}",
           "; Windows \"Azerbaijani Latin\" (KBDAZEL) əsasında; 6 cüt dəyişmə: "
           "f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i.",
           "; Mənbə: kbdlayout.info KLC ixracı (kbdazel.dll 10.0.29667.1000). make_keyboards.py ilə yaradılıb.",
           ""]
    header = lines[:i0]
    hdr = "\n".join(header)
    hdr = re.sub(r"^;.*\n", "", hdr, flags=re.M)              # köhnə şərhlər
    hdr = re.sub(r'^KBD\t.*$', f'KBD\tKBDAZQ6\t"{NAME}"', hdr, flags=re.M)
    hdr = re.sub(r'^COPYRIGHT\t.*$', f'COPYRIGHT\t"(c) 2026 {AUTHOR}"', hdr, flags=re.M)
    hdr = re.sub(r'^COMPANY\t.*$', f'COMPANY\t\t"{AUTHOR}"', hdr, flags=re.M)
    out += hdr.lstrip("\n").split("\n")
    out.append(lines[i0])
    for ln in lines[i0 + 1:i1]:
        if not ln.strip() or ln.startswith("//"):
            out.append(ln)
            continue
        sc = int(ln.split()[0], 16)
        r = new[sc]
        if r is rows[sc]:
            out.append(ln)
        else:
            out.append(f"{sc:02x}\t{r['vk']}\t\t{r['cap']}\t" + "\t".join(r["cells"]) + f"\t// {r['comment']}")
    tail = lines[i1:]
    end = tail.index("ENDKBD")
    tail = tail[:end] + ["DESCRIPTIONS", "", f"0409\t{NAME}", "",
                         "LANGUAGENAMES", "", "0409\tAzerbaijani (Latin, Azerbaijan)", "", "ENDKBD", ""]
    out += tail
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write("\r\n".join(out).encode("utf-16"))   # BOM + UTF-16LE, MSKLC formatı


# ---- xkb ---------------------------------------------------------------------
def write_xkb(rows, new, path):
    def syms(ch):
        return XKB_SYM.get(ch, (ch, ch.upper()))

    lines = ["// " + NAME,
             "// xkeyboard-config symbols/az(latin) əsasında; 6 cüt dəyişmə: f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i.",
             "// make_keyboards.py ilə yaradılıb.",
             "default partial alphanumeric_keys",
             'xkb_symbols "qwerty6" {',
             '  include "az(latin)"',
             f'  name[Group1]= "{NAME}";',
             ""]
    for sc in sorted(POS_SC.values()):
        ch = klc_char(new[sc]["cells"][0])
        lo, up = syms(ch)
        lines.append(f"  key <{XKB_NAME[sc]}> {{[ {lo:<11}, {up:<11} ]}};")
    lines.append("};")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


# ---- macOS -------------------------------------------------------------------
# Hərf/rəqəm olmayan xüsusi düymələr (Apple standart keylayout dəyərləri)
MAC_SPECIAL = {36: "&#x000D;", 48: "&#x0009;", 51: "&#x0008;", 53: "&#x001B;", 76: "&#x0003;",
               71: "&#x001B;", 117: "&#x007F;", 115: "&#x0001;", 119: "&#x0004;", 116: "&#x000B;",
               121: "&#x000C;", 114: "&#x0005;", 123: "&#x001C;", 124: "&#x001D;", 125: "&#x001F;",
               126: "&#x001E;", 65: ".", 67: "*", 69: "+", 75: "/", 78: "-", 81: "=", 82: "0",
               83: "1", 84: "2", 85: "3", 86: "4", 87: "5", 88: "6", 89: "7", 91: "8", 92: "9",
               **{k: "&#x0010;" for k in (96, 97, 98, 99, 100, 101, 103, 105, 107, 109, 111, 113,
                                           118, 120, 122)}}


def mac_maps(new):
    """index → {mac kodu: simvol}: 0 baza, 1 Shift, 2 Caps, 3 Option, 4 Shift+Option, 5 Command, 6 Control."""
    base, shift, caps, opt = {}, {}, {}, {}
    for sc, code in MAC_CODE.items():
        r = new[sc]
        c0, c1 = klc_char(r["cells"][0]), klc_char(r["cells"][1])
        c6 = klc_char(r["cells"][3]) if len(r["cells"]) > 3 else None   # Ctrl+Alt (AltGr)
        base[code] = c0
        shift[code] = c1 if c1 is not None else c0
        caps[code] = c1 if r["cap"] == "1" else c0
        opt[code] = c6 if c6 is not None else c0
    return {0: base, 1: shift, 2: caps, 3: opt, 4: shift, 5: base, 6: base}


def write_keylayout(new, path):
    maps = mac_maps(new)
    out = ['<?xml version="1.1" encoding="UTF-8"?>',
           '<!DOCTYPE keyboard SYSTEM "file://localhost/System/Library/DTDs/KeyboardLayout.dtd">',
           f'<!-- {NAME}. KBDAZEL əsasında, make_keyboards.py ilə yaradılıb. -->',
           f'<keyboard group="126" id="-22606" name="{escape(NAME)}" maxout="1">',
           '  <layouts>',
           '    <layout first="0" last="17" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="18" last="18" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="21" last="23" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="30" last="30" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="194" last="194" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="197" last="197" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="200" last="201" modifiers="Modifiers" mapSet="ANSI"/>',
           '    <layout first="206" last="207" modifiers="Modifiers" mapSet="ANSI"/>',
           '  </layouts>',
           '  <modifierMap id="Modifiers" defaultIndex="0">',
           '    <keyMapSelect mapIndex="0"><modifier keys=""/></keyMapSelect>',
           '    <keyMapSelect mapIndex="1"><modifier keys="anyShift caps?"/></keyMapSelect>',
           '    <keyMapSelect mapIndex="2"><modifier keys="caps"/></keyMapSelect>',
           '    <keyMapSelect mapIndex="3"><modifier keys="anyOption caps?"/></keyMapSelect>',
           '    <keyMapSelect mapIndex="4"><modifier keys="anyShift anyOption caps?"/></keyMapSelect>',
           '    <keyMapSelect mapIndex="5"><modifier keys="command anyShift? anyOption? caps?"/></keyMapSelect>',
           '    <keyMapSelect mapIndex="6"><modifier keys="anyControl anyShift? anyOption? command? caps?"/></keyMapSelect>',
           '  </modifierMap>',
           '  <keyMapSet id="ANSI">']
    for idx in range(7):
        out.append(f'    <keyMap index="{idx}">')
        keys = {code: escape(ch, {'"': "&quot;"}) for code, ch in maps[idx].items() if ch is not None}
        keys.update(MAC_SPECIAL)
        for code in sorted(keys):
            out.append(f'      <key code="{code}" output="{keys[code]}"/>')
        out.append('    </keyMap>')
    out += ['  </keyMapSet>', '</keyboard>', '']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


# ---- Yoxlamalar --------------------------------------------------------------
def check_outputs(rows, src_lines, klc_path, xkb_path, mac_path):
    want = {POS_SC[pos]: ch for ch, pos in QUERTY_6.items()}

    _, _, _, got = read_klc(klc_path)
    assert {sc: klc_char(got[sc]["cells"][0]) for sc in want} == want, "KLC hərf yerləri"
    # VK-lar yalnız yerini dəyişir (permutasiya); çoxluq KBDAZEL ilə eyni qalmalıdır
    assert sorted(r["vk"] for r in got.values()) == sorted(r["vk"] for r in rows.values()), "VK çoxluğu"
    for sc, r in rows.items():
        if sc not in want:
            assert got[sc]["cells"] == r["cells"], f"hərf olmayan düymə dəyişib: {sc:02x}"
    n_changed = sum(got[sc]["cells"] != rows[sc]["cells"] for sc in want)
    print(f"  KLC: 32 hərf yeri = QÜERTY+6; hərf olmayan {len(rows) - 32} düymə KBDAZEL ilə eyni; "
          f"dəyişən düymə {n_changed}  OK")

    sym_ch = {lo: ch for ch, (lo, _) in XKB_SYM.items()}           # keysym → hərf
    text = open(xkb_path, encoding="utf-8").read()
    name_sc = {v: k for k, v in XKB_NAME.items()}
    got_x = {name_sc[m.group(1)]: sym_ch.get(m.group(2), m.group(2))
             for m in re.finditer(r"key <(\w+)> \{\[ (\w+)\s*, (\w+)\s*\]\};", text)}
    assert got_x == want, "xkb hərf yerləri"
    print("  xkb: 32 hərf yeri = QÜERTY+6  OK")

    raw = open(mac_path, encoding="utf-8").read()
    # ElementTree XML 1.0 qəbul edir: başlığı və idarəetmə simvolu istinadlarını yalnız yoxlama üçün dəyiş
    probe = raw.replace('version="1.1"', 'version="1.0"', 1)
    probe = re.sub(r"&#x00(0[0-9A-F]|1[0-9A-F]);", "?", probe)
    probe = re.sub(r"<!DOCTYPE[^>]*>", "", probe)
    tree = ET.fromstring(probe)
    km0 = next(k for k in tree.iter("keyMap") if k.get("index") == "0")
    mac = {int(k.get("code")): k.get("output") for k in km0.iter("key")}
    code_sc = {v: k for k, v in MAC_CODE.items()}
    got_m = {code_sc[c]: o for c, o in mac.items() if c in code_sc and code_sc[c] in want}
    assert got_m == want, "macOS hərf yerləri"
    km2 = next(k for k in tree.iter("keyMap") if k.get("index") == "2")
    caps = {int(k.get("code")): k.get("output") for k in km2.iter("key")}
    i_code = MAC_CODE[POS_SC[QUERTY_6["i"]]]
    assert caps[i_code] == "İ", "Caps Lock + i → İ olmalıdır"
    print("  macOS: XML düzgün; 32 hərf yeri = QÜERTY+6; Caps+i = İ  OK")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lines, i0, i1, rows = read_klc(os.path.join(RAW, "KBDAZEL_kbdlayout.info.klc"))
    src = base_letters(rows)
    assert {ch: SC_POS[sc] for ch, sc in src.items()} == QUERTY_AZ, "KBDAZEL ≠ kbd_eval.QUERTY_AZ"
    print("KBDAZEL (KLC) hərf düzülüşü = kbd_eval.QUERTY_AZ  OK")
    xkb_src = open(os.path.join(RAW, "xkb_symbols_az"), encoding="utf-8").read()
    assert 'xkb_symbols "latin"' in xkb_src
    new = permuted_rows(rows)

    klc = os.path.join(OUT, "windows", "KBDAZQ6.klc")
    xkb = os.path.join(OUT, "linux", "az_qwerty6")
    mac = os.path.join(OUT, "macos", "Azerbaijani-QWERTY6.keylayout")
    write_klc(lines, i0, i1, rows, new, klc)
    write_xkb(rows, new, xkb)
    write_keylayout(new, mac)
    print("Yaradıldı:\n  " + "\n  ".join(os.path.relpath(p, ROOT) for p in (klc, xkb, mac)))
    print("Geri oxuma yoxlamaları:")
    check_outputs(rows, lines, klc, xkb, mac)


if __name__ == "__main__":
    main()
