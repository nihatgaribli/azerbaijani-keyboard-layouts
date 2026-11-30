#!/usr/bin/env python3
"""Trigram metrikləri (klaviatura düzülüşü icmasında standart olanlar), sözlər daxilində.

Hər trigram (a, b, c) üçün, hərflərin barmaq və əlinə görə:
  * SFS (same-finger skipgram) — a ≠ c və a ilə c eyni barmaqdadır (b nə olursa olsun);
  * SFS, SFB-siz — SFS, amma a–b və b–c eyni barmaq deyil (yalnız "atlanan" eyni barmaq yükü);
  * 2-roll — iki ardıcıl hərf eyni əldə, fərqli barmaqlarla, üçüncü hərf o biri əldə; içəri (çeçələdən
    şəhadətə doğru) və çölə ayrıca;
  * alternasiya — əllər L R L və ya R L R;
  * bir əl — üç hərf də eyni əldə, ardıcıl barmaqlar fərqli: istiqaməti dəyişməyənlər "bir əl rollu",
    dəyişənlər "redirect" (məs. adsız → şəhadət → orta).
Faizlər bütün trigramlara nisbətəndir. Düzülüşlər: əsas 4, eyni əl +6 və ən yaxşı 6 (A).

Həssaslıq: xərc A-ya SFS cəzası əlavə olunur: A + w · SFB_PEN · (SFS, SFB-siz payı), w ∈ SFS_W
(w = 1: atlanan eyni barmaq cütü SFB qədər bahadır). Sıralamanın dəyişib-dəyişmədiyi yoxlanılır.

İstifadə: python trigram_metrics.py
Nəticə: results/trigram_metrics.csv
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS, apply_swaps  # noqa: E402
from kbd_eval import ALPHABET, QUERTY_AZ, SFB_PEN, az_lower, finger, hand, load_stats, metrics  # noqa: E402

SFS_W = [0.25, 0.5, 1.0]


def load_trigrams(path):
    tri = collections.Counter()
    with open(path, encoding="utf-8") as f:
        for line in f:
            for word in az_lower(line).split():
                w = [ch for ch in word if ch in ALPHABET]
                tri.update(zip(w, w[1:], w[2:]))
    return tri


def inward(f1, f2):
    """Barmaqlar 0…7 (sol çeçələ … sağ çeçələ). İçəri: əlin mərkəzinə (şəhadətə) doğru."""
    return f2 > f1 if f1 <= 3 else f2 < f1


def tri_metrics(layout, tri):
    T = sum(tri.values())
    acc = collections.Counter()
    for (a, b, c), n in tri.items():
        fa, fb, fc = (finger(layout[x]) for x in (a, b, c))
        ha, hb, hc = (hand(layout[x]) for x in (a, b, c))
        if a != c and fa == fc:
            acc["SFS"] += n
            if hb != ha:
                acc["SFS, orta hərf o biri əldə"] += n
            if not ((a != b and fa == fb) or (b != c and fb == fc)):
                acc["SFS, SFB-siz"] += n
        if ha != hb and hb != hc:
            acc["alternasiya"] += n
        elif ha == hb == hc:
            if fa != fb and fb != fc:
                if (fb - fa) * (fc - fb) > 0:
                    acc["bir əl rollu"] += n
                else:
                    acc["redirect"] += n
        else:
            # tam olaraq bir ardıcıl cüt eyni əldədir
            x, y = (fa, fb) if ha == hb else (fb, fc)
            if x != y:
                acc["2-roll, içəri" if inward(x, y) else "2-roll, çölə"] += n
    out = {k: 100 * acc[k] / T for k in ("SFS", "SFS, SFB-siz", "2-roll, içəri", "2-roll, çölə",
                                          "alternasiya", "bir əl rollu", "redirect")}
    out["2-roll"] = out["2-roll, içəri"] + out["2-roll, çölə"]
    out["SFS-lərin orta hərfi o biri əldə (SFS-in %-i)"] = 100 * acc["SFS, orta hərf o biri əldə"] / acc["SFS"]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lays = dict(LAYOUTS)
    with open(os.path.join(RESULTS, "learning_burden.csv"), encoding="utf-8-sig") as f:
        sh = next(r["dəyişmələr"] for r in csv.DictReader(f) if r["seriya"] == "acgöz, eyni əl" and r["k"] == "6")
    lays["Eyni əl +6"] = apply_swaps(QUERTY_AZ, [tuple(s.split("↔")) for s in sh.split("+")])
    with open(os.path.join(RESULTS, "kswap_optimal.csv"), encoding="utf-8-sig") as f:
        cyc = next(r["ən yaxşı dövrlər"] for r in csv.DictReader(f) if r["model"] == "A" and r["k"] == "6")
    pairs = [tuple(c.strip("()").split()) for c in cyc.split(") (")]
    assert all(len(x) == 2 for x in pairs), cyc     # k=6 (A): yalnız cüt dəyişmələr
    lays["Ən yaxşı 6 (A)"] = apply_swaps(QUERTY_AZ, pairs)

    rows = []
    for corpus, fname in CORPORA.items():
        tri = load_trigrams(os.path.join(DATA, fname))
        print(f"\n{corpus}: {sum(tri.values()):,} trigram")
        uni, bi = load_stats(os.path.join(DATA, fname))
        for name, lay in lays.items():
            m = tri_metrics(lay, tri)
            a = metrics(lay, uni, bi)["Xərc (aşağı=yaxşı)"]
            pen = {f"xərc A + SFS, w={w}": round(a + w * SFB_PEN * m["SFS, SFB-siz"] / 100, 4) for w in SFS_W}
            rows.append({"korpus": corpus, "düzülüş": name, **{k: round(v, 2) for k, v in m.items()}, **pen})
            print(f"  {name:15} " + "  ".join(f"{k} {v:5.2f}" for k, v in m.items()) + "  " + "  ".join(f"{v}" for v in pen.values()))
        for w in SFS_W:
            k = f"xərc A + SFS, w={w}"
            rc = {r["düzülüş"]: r[k] for r in rows if r["korpus"] == corpus}
            print(f"  w={w}: " + " < ".join(sorted(rc, key=rc.get)))
    with open(os.path.join(RESULTS, "trigram_metrics.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("\nYazıldı: results/trigram_metrics.csv")


if __name__ == "__main__":
    main()
