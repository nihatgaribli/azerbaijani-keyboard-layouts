#!/usr/bin/env python3
"""macOS .keylayout faylının Apple DTD-yə (TN2056) və əlavə qaydalara görə yoxlanması (Mac olmadan).

1) DTD: tests/KeyboardLayout_TN2056.dtd (lxml). Fayl XML 1.1-dir (idarəetmə simvolları, məs.
   &#x0008;, yalnız 1.1-də icazəlidir); libxml2 1.1-i tam dəstəkləmədiyi üçün yalnız yoxlama
   zamanı başlıq 1.0-a, idarəetmə simvolu istinadları isə yer tutucuya dəyişdirilir.
2) TN2056 qaydaları: group = 126 (Unicode), id mənfi, IDREF-lər mövcud, hər keyMap-da kod təkrarlanmır,
   modifierMap-dakı hər mapIndex üçün keyMap var, hər çıxış ≤ maxout UTF-16 vahidi.
3) Məzmun: əsas xəritədə 32 hərf yeri analysis.QUERTY_6 ilə eynidir (make_keyboards.MAC_CODE).

İstifadə: python tests/validate_keylayout.py [keyboards/macos/Azerbaijani-QWERTY6.keylayout]
"""
import html
import os
import re
import sys

from lxml import etree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import QUERTY_6  # noqa: E402
from make_keyboards import MAC_CODE, POS_SC  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "keyboards", "macos", "Azerbaijani-QWERTY6.keylayout")
    raw = open(path, encoding="utf-8").read()
    assert raw.startswith('<?xml version="1.1"'), "XML 1.1 başlığı gözlənilir"
    probe = raw.replace('version="1.1"', 'version="1.0"', 1)
    probe = re.sub(r"&#x00(0[0-9A-Fa-f]|1[0-9A-Fa-f]);", "", probe)    # yalnız yoxlama üçün
    probe = re.sub(r"<!DOCTYPE[^>]*>", "", probe)
    doc = etree.fromstring(probe.encode("utf-8"))
    dtd = etree.DTD(os.path.join(ROOT, "tests", "KeyboardLayout_TN2056.dtd"))
    ok = dtd.validate(doc)
    print(f"1) DTD (TN2056): {'OK' if ok else 'XƏTA'}")
    for e in dtd.error_log.filter_from_errors():
        print("   ", e)

    errs = []
    if doc.get("group") != "126":
        errs.append("group 126 deyil")
    if not doc.get("id", "0").startswith("-"):
        errs.append("id mənfi deyil")
    maxout = int(doc.get("maxout", "1"))
    sel = {s.get("mapIndex") for s in doc.iter("keyMapSelect")}
    maps = {}
    for km in doc.iter("keyMap"):
        codes = [k.get("code") for k in km.iter("key")]
        if len(codes) != len(set(codes)):
            errs.append(f"keyMap {km.get('index')}: təkrarlanan kod")
        maps[km.get("index")] = {int(k.get("code")): k.get("output") for k in km.iter("key")}
    if sel != set(maps):
        errs.append(f"mapIndex {sorted(sel)} ≠ keyMap {sorted(maps)}")
    for k in re.finditer(r'output="([^"]*)"', raw):
        out = html.unescape(k.group(1))
        if len(out.encode("utf-16-le")) // 2 > maxout:
            errs.append(f"maxout aşılır: {out!r}")
    print(f"2) TN2056 qaydaları (group, id, kodlar, mapIndex, maxout): {'OK' if not errs else 'XƏTA'}")
    for e in errs:
        print("   ", e)

    want = {MAC_CODE[POS_SC[pos]]: ch for ch, pos in QUERTY_6.items()}
    base = maps["0"]
    bad = {c: (base.get(c), ch) for c, ch in want.items() if base.get(c) != ch}
    print(f"3) Əsas xəritədə 32 hərf = QÜERTY+6: {'OK' if not bad else 'XƏTA'} {bad if bad else ''}")
    shift = maps["1"]
    i_up = shift[MAC_CODE[POS_SC[QUERTY_6['i']]]]
    dotless_up = shift[MAC_CODE[POS_SC[QUERTY_6['ı']]]]
    print(f"   Shift+i = {i_up}, Shift+ı = {dotless_up}  ({'OK' if (i_up, dotless_up) == ('İ', 'I') else 'XƏTA'})")
    sys.exit(0 if ok and not errs and not bad and (i_up, dotless_up) == ("İ", "I") else 1)


if __name__ == "__main__":
    main()
