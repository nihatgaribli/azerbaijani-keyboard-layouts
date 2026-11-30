#!/usr/bin/env python3
"""Yığılmış Windows klaviatura DLL-inin (kbdutool -m, 64-bit) cədvəllərini oxuyub yoxlayır.

DLL quraşdırılmır: LoadLibrary + KbdLayerDescriptor() → KBDTABLES (kbd.h strukturları, 64-bit).
Windows-un özü də düymə → simvol çevirməsini bu cədvəllərdən edir.
Yoxlanılır:
  1) 32 hərf yeri: skan-kod → VK → (adi, Shift) simvollar = analysis.QUERTY_6 (i/İ, ı/I daxil);
  2) ASCII hərflər üçün VK = hərfin özü (Ctrl+C və s. qısayollar hərfə bağlıdır);
  3) AltGr (Ctrl+Alt): 2 → @, 4 → ₼; rəqəmlər sırası və Shift simvolları KBDAZEL ilə eyni (! " № ; % : ? * ( )).
İstifadə: python tests/verify_kbd_dll.py path/to/KBDAZQ6.dll   (yalnız 64-bit Windows Python)
"""
import ctypes as C
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import QUERTY_6  # noqa: E402
from make_keyboards import POS_SC  # noqa: E402

P = C.c_void_p


class KBDTABLES(C.Structure):
    _fields_ = [("pCharModifiers", P), ("pVkToWcharTable", P), ("pDeadKey", P), ("pKeyNames", P),
                ("pKeyNamesExt", P), ("pKeyNamesDead", P), ("pusVSCtoVK", P), ("bMaxVSCtoVK", C.c_ubyte),
                ("pVSCtoVK_E0", P), ("pVSCtoVK_E1", P), ("fLocaleFlags", C.c_uint32), ("nLgMax", C.c_ubyte),
                ("cbLgEntry", C.c_ubyte), ("pLigature", P), ("dwType", C.c_uint32), ("dwSubType", C.c_uint32)]


class VK_TO_WCHAR_TABLE(C.Structure):
    _fields_ = [("pVkToWchars", P), ("nModifications", C.c_ubyte), ("cbSize", C.c_ubyte)]


class MODIFIERS(C.Structure):
    _fields_ = [("pVkToBit", P), ("wMaxModBits", C.c_uint16)]


WCH_NONE = 0xF000
KBDSHIFT, KBDCTRL, KBDALT = 1, 2, 4


def read_tables(dll_path):
    assert C.sizeof(P) == 8, "64-bit Python lazımdır"
    dll = C.WinDLL(os.path.abspath(dll_path))
    fn = dll.KbdLayerDescriptor
    fn.restype = C.POINTER(KBDTABLES)
    t = fn().contents
    mods = MODIFIERS.from_address(t.pCharModifiers)
    # kbd.h: BYTE ModNumber[] wMaxModBits-dən dərhal sonra gəlir (ofset 8 + 2 = 10), struktur doldurmasından əvvəl
    modnum = (C.c_ubyte * (mods.wMaxModBits + 1)).from_address(t.pCharModifiers + MODIFIERS.wMaxModBits.offset + 2)
    col = {bits: modnum[bits] for bits in range(mods.wMaxModBits + 1)}
    vsc = (C.c_uint16 * (t.bMaxVSCtoVK + 1)).from_address(t.pusVSCtoVK)
    sc_vk = {sc: vsc[sc] & 0xFF for sc in range(t.bMaxVSCtoVK + 1)}
    vk_chars = {}
    addr = t.pVkToWcharTable
    while True:
        tab = VK_TO_WCHAR_TABLE.from_address(addr)
        if not tab.pVkToWchars:
            break
        e = tab.pVkToWchars
        while True:
            vk = C.c_ubyte.from_address(e).value
            if vk == 0:
                break
            w = (C.c_uint16 * tab.nModifications).from_address(e + 2)
            vk_chars.setdefault(vk, [None if x in (WCH_NONE, 0xF001, 0xF002) or x < 0x20 else chr(x) for x in w])
            e += tab.cbSize
        addr += C.sizeof(VK_TO_WCHAR_TABLE)
    return sc_vk, vk_chars, col


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sc_vk, vk_chars, col = read_tables(sys.argv[1])
    sh, altgr = col[KBDSHIFT], col[KBDCTRL | KBDALT]

    def chars(sc):
        v = vk_chars.get(sc_vk[sc], [])
        get = lambda i: v[i] if i < len(v) else None   # noqa: E731
        return get(0), get(sh), get(altgr)

    upper = lambda ch: {"i": "İ", "ı": "I"}.get(ch, ch.upper())   # noqa: E731
    bad = []
    for ch, pos in QUERTY_6.items():
        sc = POS_SC[pos]
        b, s, _ = chars(sc)
        if (b, s) != (ch, upper(ch)):
            bad.append((ch, f"sc {sc:02x}", b, s))
    print(f"1) 32 hərf (adi + Shift) = QÜERTY+6: {'OK' if not bad else 'XƏTA ' + str(bad)}")

    vk_bad = [(ch, hex(sc_vk[POS_SC[pos]])) for ch, pos in QUERTY_6.items()
              if ch.isascii() and sc_vk[POS_SC[pos]] != ord(ch.upper())]
    print(f"2) ASCII hərflərdə VK = hərf (qısayollar): {'OK' if not vk_bad else 'XƏTA ' + str(vk_bad)}")

    digits = {0x02: ("1", "!"), 0x03: ("2", '"'), 0x04: ("3", "№"), 0x05: ("4", ";"), 0x06: ("5", "%"),
              0x07: ("6", ":"), 0x08: ("7", "?"), 0x09: ("8", "*"), 0x0A: ("9", "("), 0x0B: ("0", ")")}
    d_bad = [(sc, chars(sc)[:2]) for sc, exp in digits.items() if chars(sc)[:2] != exp]
    ag = (chars(0x03)[2], chars(0x05)[2])
    print(f"3) Rəqəm sırası (adi + Shift): {'OK' if not d_bad else 'XƏTA ' + str(d_bad)};  "
          f"AltGr+2 = {ag[0]}, AltGr+4 = {ag[1]} ({'OK' if ag == ('@', '₼') else 'XƏTA'})")
    sys.exit(0 if not bad and not vk_bad and not d_bad and ag == ("@", "₼") else 1)


if __name__ == "__main__":
    main()
