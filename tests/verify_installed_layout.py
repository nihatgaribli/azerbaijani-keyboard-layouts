#!/usr/bin/env python3
"""Windows-a QURAŞDIRILMIŞ QÜERTY+6 düzülüşünün əməliyyat sistemi səviyyəsində yoxlanması.

LoadKeyboardLayoutW(KLID) → HKL; hər düymə üçün MapVirtualKeyExW (skan-kod → VK) və ToUnicodeEx
(VK + Shift/AltGr vəziyyəti → simvol) — Windows-un yazarkən etdiyi çevirmənin eynisi.
Yoxlanılır: HKL həqiqətən bizim düzülüşdür (Layout Id 0x00D6 → HKL 0xF0D6042C, ehtiyat düzülüş yox);
32 hərf (adi + Shift) = QÜERTY+6; ASCII hərflərdə VK = hərf; rəqəmlər; AltGr+2 = @, AltGr+4 = ₼.
İstifadə: python tests/verify_installed_layout.py [KLID]   (default a001042c)
"""
import ctypes as C
import os
import sys
from ctypes import wintypes as W

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import QUERTY_6  # noqa: E402
from make_keyboards import POS_SC  # noqa: E402

u = C.WinDLL("user32", use_last_error=True)
u.LoadKeyboardLayoutW.restype = C.c_void_p
u.LoadKeyboardLayoutW.argtypes = [W.LPCWSTR, W.UINT]
u.MapVirtualKeyExW.restype = W.UINT
u.MapVirtualKeyExW.argtypes = [W.UINT, W.UINT, C.c_void_p]
u.ToUnicodeEx.restype = C.c_int
u.ToUnicodeEx.argtypes = [W.UINT, W.UINT, C.POINTER(C.c_ubyte), W.LPWSTR, C.c_int, W.UINT, C.c_void_p]
u.UnloadKeyboardLayout.argtypes = [C.c_void_p]
KLF_NOTELLSHELL, MAPVK_VSC_TO_VK_EX = 0x80, 3
VK_SHIFT, VK_CONTROL, VK_MENU = 0x10, 0x11, 0x12


def type_char(hkl, sc, shift=False, altgr=False):
    vk = u.MapVirtualKeyExW(sc, MAPVK_VSC_TO_VK_EX, hkl)
    ks = (C.c_ubyte * 256)()
    if shift:
        ks[VK_SHIFT] = 0x80
    if altgr:
        ks[VK_CONTROL] = ks[VK_MENU] = 0x80
    buf = C.create_unicode_buffer(8)
    n = u.ToUnicodeEx(vk, sc, ks, buf, 8, 4, hkl)      # flag 4: klaviatura vəziyyətini dəyişmə
    return vk, (buf.value[:n] if n > 0 else None)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    klid = sys.argv[1] if len(sys.argv) > 1 else "a001042c"
    hkl = u.LoadKeyboardLayoutW(klid, KLF_NOTELLSHELL)
    hkl_v = (hkl or 0) & 0xFFFFFFFF
    ok_hkl = hkl_v == 0xF0D6042C
    print(f"0) LoadKeyboardLayout({klid}) → HKL 0x{hkl_v:08X}  ({'OK, QÜERTY+6' if ok_hkl else 'XƏTA: gözlənilən 0xF0D6042C'})")
    upper = lambda ch: {"i": "İ", "ı": "I"}.get(ch, ch.upper())   # noqa: E731
    bad, vk_bad = [], []
    for ch, pos in QUERTY_6.items():
        sc = POS_SC[pos]
        vk, lo = type_char(hkl, sc)
        _, up = type_char(hkl, sc, shift=True)
        if (lo, up) != (ch, upper(ch)):
            bad.append((ch, f"sc {sc:02x}", lo, up))
        if ch.isascii() and vk != ord(ch.upper()):
            vk_bad.append((ch, hex(vk)))
    print(f"1) 32 hərf (adi + Shift) = QÜERTY+6: {'OK' if not bad else 'XƏTA ' + str(bad)}")
    print(f"2) ASCII hərflərdə VK = hərf (qısayollar): {'OK' if not vk_bad else 'XƏTA ' + str(vk_bad)}")
    digits = {0x02: ("1", "!"), 0x03: ("2", '"'), 0x04: ("3", "№"), 0x05: ("4", ";"), 0x06: ("5", "%"),
              0x07: ("6", ":"), 0x08: ("7", "?"), 0x09: ("8", "*"), 0x0A: ("9", "("), 0x0B: ("0", ")")}
    d_bad = [(sc, type_char(hkl, sc)[1], type_char(hkl, sc, True)[1]) for sc, e in digits.items()
             if (type_char(hkl, sc)[1], type_char(hkl, sc, True)[1]) != e]
    ag = (type_char(hkl, 0x03, altgr=True)[1], type_char(hkl, 0x05, altgr=True)[1])
    print(f"3) Rəqəm sırası: {'OK' if not d_bad else 'XƏTA ' + str(d_bad)};  AltGr+2 = {ag[0]}, AltGr+4 = {ag[1]} "
          f"({'OK' if ag == ('@', '₼') else 'XƏTA'})")
    word = "".join(type_char(hkl, POS_SC[QUERTY_6[c]])[1] for c in "azərbaycan")
    print(f"4) 'azərbaycan' sözünün düymələri → {word!r} ({'OK' if word == 'azərbaycan' else 'XƏTA'})")
    sys.exit(0 if ok_hkl and not bad and not vk_bad and not d_bad and ag == ("@", "₼") else 1)


if __name__ == "__main__":
    main()
