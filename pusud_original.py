#!/usr/bin/env python3
"""PÜŞUD-un orijinal dizaynı (Abbasov, Hajiyev, Afandiyev 2009) ilə müqayisə.

1. Məqalənin Fig. 1-indəki düzülüşün kbd_eval.PUSUD (Windows KBDAZST) ilə eyni olduğu yoxlanılır.
2. Mexanizm: PÜŞUD-un eyni barmaq bigramlarının (SFB) nə qədəri sait–samit cütləridir.
   Baza modelin qaydası "samitlər saitlərin ətrafında yerləşdirilir" (səh. 39) idi.
3. Orijinal dizaynda boşluq üç hissəyə bölünür, sol və sağ hissələr "lər" və "lar" yazır (Fig. 1).
   Windows-da bu düymələr yoxdur. Burada onlar sözün içində hər "lər"/"lar" ardıcıllığını
   (soldan sağa, üst-üstə düşmədən) baş barmaqla bir basmaya çevirir: həmin üç hərf və ətrafdakı
   bigramlar hərf statistikasından çıxır (boşluq kimi). Bütün düzülüşlər üçün iki variant hesablanır:
   "adi" və "lər/lar düyməli". Məhdudiyyət: üç hərfin bir basma ilə yığılmasından gələn birbaşa
   qazanc (basma sayının azalması) metriklərə daxil deyil, metriklər hərf başına normallaşdırılıb.

İstifadə: python pusud_original.py
Nəticə: results/pusud_original.csv, results/pusud_cv_sfb.csv
"""
import collections
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS  # noqa: E402
from kbd_eval import ALPHABET, PUSUD, az_lower, finger, from_rows, load_stats, metrics  # noqa: E402
from sa_measured import bigram_matrix, cost, key_matrix, to_perm  # noqa: E402

FIG1 = from_rows("püşudbmyohxj", "gısarnəlicğ", "çfvtkeqzö")   # Abbasov et al. (2009), Fig. 1
VOWELS = set("aeəıioöuü")
SUFFIX = re.compile("lər|lar")


def load_stats_suffix_keys(path):
    """load_stats() ilə eyni, amma "lər"/"lar" ayrıca düymə ilə yığılır (söz həmin yerdə bölünür)."""
    uni, bi = collections.Counter(), collections.Counter()
    presses = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = az_lower(line)
            for word in line.split():
                parts = SUFFIX.split("".join(ch for ch in word if ch in ALPHABET))
                presses += len(parts) - 1
                for p in parts:
                    uni.update(p)
                    bi.update(zip(p, p[1:]))
    return uni, bi, presses


def main():
    assert FIG1 == PUSUD, "Fig. 1 KBDAZST ilə eyni deyil"
    print("Abbasov et al. (2009) Fig. 1 == kbd_eval.PUSUD (KBDAZST): OK")
    D = key_matrix()
    rows, cv_rows = [], []
    for corpus, fname in CORPORA.items():
        path = os.path.join(DATA, fname)
        uni0, bi0 = load_stats(path)
        uni1, bi1, presses = load_stats_suffix_keys(path)
        U0 = sum(uni0.values())
        share = 100 * 3 * presses / U0

        B0 = sum(bi0.values())
        sfb = {(a, b): n for (a, b), n in bi0.items() if a != b and finger(PUSUD[a]) == finger(PUSUD[b])}
        total = sum(sfb.values())
        cv = sum(n for (a, b), n in sfb.items() if (a in VOWELS) != (b in VOWELS))
        cv_rows.append({"korpus": corpus, "PÜŞUD SFB %": round(100 * total / B0, 2),
                        "sait–samit cütlərinin SFB-dəki payı %": round(100 * cv / total, 1)})
        print(f"\n{corpus}: PÜŞUD SFB {100 * total / B0:.2f}%, sait–samit payı {100 * cv / total:.1f}%; "
              f"lər/lar düyməsi ilə yığılan hərflər {share:.2f}% ({presses:,} basma)")

        for variant, uni, bi in (("adi", uni0, bi0), ("lər/lar düyməli", uni1, bi1)):
            F = bigram_matrix(bi)
            for name, lay in LAYOUTS.items():
                m = metrics(lay, uni, bi)
                cb = cost(to_perm(lay), F, D)
                rows.append({"korpus": corpus, "variant": variant, "düzülüş": name,
                             "SFB %": round(m["Eyni barmaq bigram %"], 2),
                             "xərc A": round(m["Xərc (aşağı=yaxşı)"], 3),
                             "xərc B (ms)": round(cb, 1),
                             "lər/lar ilə yığılan hərf %": round(share, 2) if variant != "adi" else 0.0})
                print(f"  {variant:16} {name:10} SFB {m['Eyni barmaq bigram %']:5.2f}  "
                      f"xərc A {m['Xərc (aşağı=yaxşı)']:.3f}  xərc B {cb:6.1f} ms")

        # Əsas sual: lər/lar düyməli PÜŞUD adi QÜERTY+6-dan yaxşıdırmı?
        get = {(r["variant"], r["düzülüş"]): r for r in rows if r["korpus"] == corpus}
        p, q = get[("lər/lar düyməli", "PÜŞUD")], get[("adi", "QÜERTY+6")]
        print(f"  lər/lar düyməli PÜŞUD vs adi QÜERTY+6: SFB {p['SFB %']} vs {q['SFB %']}, "
              f"A {p['xərc A']} vs {q['xərc A']}, B {p['xərc B (ms)']} vs {q['xərc B (ms)']}")
        assert p["SFB %"] > q["SFB %"] and p["xərc A"] > q["xərc A"] and p["xərc B (ms)"] > q["xərc B (ms)"]

    for fname, data in [("pusud_original.csv", rows), ("pusud_cv_sfb.csv", cv_rows)]:
        with open(os.path.join(RESULTS, fname), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("\nYazıldı: results/pusud_original.csv, results/pusud_cv_sfb.csv")


if __name__ == "__main__":
    main()
