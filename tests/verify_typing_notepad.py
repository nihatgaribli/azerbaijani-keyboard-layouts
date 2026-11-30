#!/usr/bin/env python3
"""QÜERTY+6-nın REAL yazı yolu ilə yoxlanması: Notepad + SendInput (skan-kod) + mətnin geri oxunması.

Fiziki klaviatura kimi skan-kod göndərilir (KEYEVENTF_SCANCODE) → Windows → aktiv düzülüş → simvol.
Addımlar:
  1) Notepad açılır, Win+Space ilə QÜERTY+6 (HKL 0xF0D6042C) seçilir (mətn sahəsinin axınında yoxlanılır);
  2) cümlə QÜERTY+6 düymə yerləri ilə "yazılır" (Shift: İ, I, Ə; AltGr: @, ₼) və Notepad-dan oxunur;
  3) Ctrl+A, Ctrl+C (QÜERTY+6-da "a" fiziki K, "c" fiziki C düyməsindədir) → pano = yazılan mətn;
  4) nəzarət: eyni düymələr Azeri Latin (0x042C042C) ilə basılır → fərqli mətn gözlənilir;
  5) mətn silinir, əvvəlki düzülüş bərpa olunur, Notepad bağlanır, əvvəlki pano mətni bərpa olunur.
TƏHLÜKƏSİZLİK: düymələr aktiv pəncərəyə gedir — hər basmadan əvvəl aktiv pəncərənin bizim Notepad
olduğu yoxlanılır, deyilsə test dərhal dayanır. Test zamanı klaviaturaya/siçana toxunmayın.
İstifadə: python tests/verify_typing_notepad.py
"""
import ctypes as C
import os
import subprocess
import sys
import time
from ctypes import wintypes as W

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import LAYOUTS, QUERTY_6  # noqa: E402
from make_keyboards import POS_SC  # noqa: E402

u = C.WinDLL("user32", use_last_error=True)
k32 = C.WinDLL("kernel32", use_last_error=True)

ULONG_PTR = C.c_size_t


class KEYBDINPUT(C.Structure):
    _fields_ = [("wVk", W.WORD), ("wScan", W.WORD), ("dwFlags", W.DWORD), ("time", W.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(C.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("mouseData", W.DWORD), ("dwFlags", W.DWORD), ("time", W.DWORD),
                ("dwExtraInfo", ULONG_PTR)]


class _U(C.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(C.Structure):
    _fields_ = [("type", W.DWORD), ("u", _U)]


u.SendInput.argtypes = [W.UINT, C.POINTER(INPUT), C.c_int]
u.GetForegroundWindow.restype = W.HWND
u.FindWindowExW.restype = W.HWND
u.FindWindowExW.argtypes = [W.HWND, W.HWND, W.LPCWSTR, W.LPCWSTR]
u.SendMessageW.restype = C.c_ssize_t
u.SendMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
u.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
u.GetKeyboardLayout.restype = C.c_void_p
u.LoadKeyboardLayoutW.restype = C.c_void_p
u.LoadKeyboardLayoutW.argtypes = [W.LPCWSTR, W.UINT]
u.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, C.c_int]
u.SetForegroundWindow.argtypes = [W.HWND]
k32.GlobalLock.restype = C.c_void_p
k32.GlobalLock.argtypes = [C.c_void_p]
k32.GlobalUnlock.argtypes = [C.c_void_p]
k32.GlobalAlloc.restype = C.c_void_p
u.GetClipboardData.restype = C.c_void_p
u.SetClipboardData.argtypes = [W.UINT, C.c_void_p]

KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE = 0x1, 0x2, 0x8
WM_GETTEXT, WM_GETTEXTLENGTH, WM_CLOSE, WM_INPUTLANGCHANGEREQUEST = 0x0D, 0x0E, 0x10, 0x50
SC_LSHIFT, SC_CTRL, SC_ALT, SC_SPACE, SC_DELETE = 0x2A, 0x1D, 0x38, 0x39, 0x53
CF_UNICODETEXT = 13
HKL_Q6, HKL_AZEL = 0xF0D6042C, 0x042C042C


class Abort(Exception):
    pass


def enum_windows(cls):
    out, h = [], None
    while True:
        h = u.FindWindowExW(None, h, cls, None)
        if not h:
            return out
        out.append(h)


def find_child(hwnd, classes):
    found = []

    @C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(h, _):
        buf = C.create_unicode_buffer(64)
        u.GetClassNameW(h, buf, 64)
        if buf.value in classes:
            found.append(h)
            return False
        return True
    u.EnumChildWindows(hwnd, cb, 0)
    return found[0] if found else None


def get_text(h):
    n = u.SendMessageW(h, WM_GETTEXTLENGTH, 0, 0)
    buf = C.create_unicode_buffer(n + 1)
    u.SendMessageW(h, WM_GETTEXT, n + 1, C.addressof(buf))
    return buf.value.replace("\r\n", "\n").replace("\r", "\n")


def clipboard_get():
    for _ in range(10):
        if u.OpenClipboard(None):
            break
        time.sleep(0.1)
    try:
        h = u.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return None
        p = k32.GlobalLock(h)
        try:
            return C.wstring_at(p)
        finally:
            k32.GlobalUnlock(h)
    finally:
        u.CloseClipboard()


def clipboard_set(text):
    if text is None:
        return
    data = C.create_unicode_buffer(text)
    size = C.sizeof(data)
    h = k32.GlobalAlloc(0x0002, size)
    p = k32.GlobalLock(h)
    C.memmove(p, data, size)
    k32.GlobalUnlock(h)
    for _ in range(10):
        if u.OpenClipboard(None):
            break
        time.sleep(0.1)
    try:
        u.EmptyClipboard()
        u.SetClipboardData(CF_UNICODETEXT, h)
    finally:
        u.CloseClipboard()


class Typist:
    def __init__(self, hwnd):
        self.hwnd = hwnd

    def guard(self):
        if u.GetForegroundWindow() != self.hwnd:
            raise Abort("aktiv pəncərə Notepad deyil — test dayandırıldı (heç bir düymə başqa yerə göndərilmədi)")

    def key(self, sc, up=False, ext=False):
        self.guard()
        flags = KEYEVENTF_SCANCODE | (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if ext else 0)
        inp = INPUT(type=1, u=_U(ki=KEYBDINPUT(0, sc, flags, 0, 0)))
        if u.SendInput(1, C.byref(inp), C.sizeof(INPUT)) != 1:
            raise Abort(f"SendInput uğursuz: {C.get_last_error()}")
        time.sleep(0.012)

    def tap(self, sc, mods=()):
        for m, ext in mods:
            self.key(m, ext=ext)
        self.key(sc)
        self.key(sc, up=True)
        for m, ext in reversed(mods):
            self.key(m, up=True, ext=ext)


SHIFT = ((SC_LSHIFT, False),)
ALTGR = ((SC_CTRL, False), (SC_ALT, True))      # sağ Alt = AltGr (sol Ctrl + extended Alt)
CTRL = ((SC_CTRL, False),)


def keys_for(text, layout):
    """Mətni yazmaq üçün lazım olan (skan-kod, modifikatorlar) ardıcıllığı — verilən düzülüşə görə."""
    lower = {"İ": "i", "I": "ı"}
    seq = []
    for ch in text:
        if ch == " ":
            seq.append((SC_SPACE, ()))
        elif ch == "@":
            seq.append((0x03, ALTGR))
        elif ch == "₼":
            seq.append((0x05, ALTGR))
        elif ch in layout:
            seq.append((POS_SC[layout[ch]], ()))
        else:
            base = lower.get(ch, ch.lower())
            seq.append((POS_SC[layout[base]], SHIFT))
    return seq


SC_LWIN = 0x5B   # extended


def set_layout(typist, edit, hkl, max_steps=6):
    """Windows 11 Notepad-ında mətn sahəsi ayrı axında işləyir və WM_INPUTLANGCHANGEREQUEST-i qəbul etmir.
    Ona görə insan kimi Win+Space ilə keçilir, mətn sahəsinin axınındakı düzülüş yoxlanılır."""
    tid = u.GetWindowThreadProcessId(edit, None)
    cur = lambda: (u.GetKeyboardLayout(tid) or 0) & 0xFFFFFFFF   # noqa: E731
    for _ in range(max_steps):
        if cur() == hkl:
            break
        typist.key(SC_LWIN, ext=True)
        typist.key(SC_SPACE)
        typist.key(SC_SPACE, up=True)
        typist.key(SC_LWIN, up=True, ext=True)
        time.sleep(0.8)
    return cur()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    # Diqqət: Windows 11 Notepad-ının avtomatik düzəlişi "azərbaycan" → "Azərbaycan" edir (adi Azeri Latin
    # düzülüşündə də yoxlanılıb, 03.11.2026). Ona görə cümlədə xüsusi isim yoxdur.
    text = "Əlifba İnsan Işıq dilimizdə yazıram fənn hökm jurnal @ ₼"
    u.LoadKeyboardLayoutW("A001042C", 0)
    u.LoadKeyboardLayoutW("0000042C", 0)
    saved_clip = clipboard_get()
    fg = u.GetForegroundWindow()   # Win+Space düzülüşü bütün sistemdə dəyişir → sonda bərpa olunur
    orig_hkl = (u.GetKeyboardLayout(u.GetWindowThreadProcessId(fg, None)) or 0) & 0xFFFFFFFF
    before = set(enum_windows("Notepad"))
    proc = subprocess.Popen(["notepad.exe"])
    hwnd = None
    for _ in range(50):
        time.sleep(0.2)
        new = [h for h in enum_windows("Notepad") if h not in before]
        if new:
            hwnd = new[0]
            break
    if not hwnd:
        sys.exit("Yeni Notepad pəncərəsi tapılmadı")
    time.sleep(1.0)
    edit = find_child(hwnd, {"RichEditD2DPT", "Edit"})
    u.SetForegroundWindow(hwnd)
    time.sleep(0.5)
    t = Typist(hwnd)
    results = {}
    try:
        lay = set_layout(t, edit, HKL_Q6)
        print(f"0) Notepad-ın aktiv düzülüşü: 0x{lay:08X} ({'QÜERTY+6' if lay == HKL_Q6 else 'GÖZLƏNİLMƏYƏN'})")
        if lay != HKL_Q6:
            raise Abort("düzülüş təyin olunmadı")
        for sc, mods in keys_for(text, QUERTY_6):
            t.tap(sc, mods)
        time.sleep(0.4)
        got = get_text(edit)
        results["typed"] = got == text
        print(f"1) Yazılan mətn: {got!r}\n   gözlənilən:   {text!r}  → {'OK' if results['typed'] else 'XƏTA'}")

        t.tap(POS_SC[QUERTY_6["a"]], CTRL)                     # Ctrl+A (fiziki K düyməsi)
        t.tap(POS_SC[QUERTY_6["c"]], CTRL)                     # Ctrl+C
        time.sleep(0.5)
        clip = clipboard_get()
        results["shortcuts"] = clip == text
        print(f"2) Ctrl+A (fiziki K) + Ctrl+C → pano = mətn: {'OK' if results['shortcuts'] else 'XƏTA ' + repr(clip)}")

        t.key(SC_DELETE, ext=True)                              # seçilmiş mətni sil
        t.key(SC_DELETE, up=True, ext=True)
        time.sleep(0.3)
        lay = set_layout(t, edit, HKL_AZEL)
        ctrl_word = "azərbaycan"
        for sc, mods in keys_for(ctrl_word, QUERTY_6):        # EYNİ fiziki düymələr, başqa düzülüş
            t.tap(sc, mods)
        time.sleep(0.4)
        got0 = get_text(edit)
        exp0 = "".join({v: k for k, v in LAYOUTS["QÜERTY-Az"].items()}[QUERTY_6[c]] for c in ctrl_word)
        results["control"] = got0 == exp0 and got0 != ctrl_word
        print(f"3) Nəzarət (0x{lay:08X} Azeri Latin, eyni düymələr): {got0!r} "
              f"(gözlənilən {exp0!r}) → {'OK' if results['control'] else 'XƏTA'}")
    except Abort as e:
        print("DAYANDIRILDI:", e)
    finally:
        if u.GetForegroundWindow() == hwnd:
            t.tap(POS_SC[LAYOUTS["QÜERTY-Az"]["a"]], CTRL)   # Azeri Latin aktivdir: Ctrl+A fiziki A
            t.key(SC_DELETE, ext=True)
            t.key(SC_DELETE, up=True, ext=True)
            time.sleep(0.3)
            restored = set_layout(t, edit, orig_hkl)
            print(f"   əvvəlki düzülüş bərpa olundu: 0x{restored:08X} ({'OK' if restored == orig_hkl else 'DİQQƏT'})")
        left = get_text(edit) if edit else ""
        u.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        time.sleep(1.0)
        clipboard_set(saved_clip)
        print(f"4) Təmizlik: Notepad mətni silindi ({'boş' if left == '' else repr(left)}), pəncərə bağlandı, "
              f"pano bərpa olundu ({'mətn' if saved_clip is not None else 'əvvəl boş idi'})")
    ok = results.get("typed") and results.get("shortcuts") and results.get("control")
    print("NƏTİCƏ:", "BÜTÜN YOXLAMALAR KEÇDİ" if ok else "XƏTA VAR")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
