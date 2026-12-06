#!/usr/bin/env python3
"""Dörd sabit düzülüşün üç korpusda müqayisəsi (yenidən optimallaşdırma yoxdur).

Düzülüşlər CLAUDE.md-dəki hazır cədvəldən götürülür:
  QÜERTY-Az, PÜŞUD, QÜERTY+6 dəyişmə, Optimal (SA, kitab korpusu).
Metriklər kbd_eval.metrics() ilə, bütün söz daxili bigramlar üzərində hesablanır.
Kodda təsadüfilik yoxdur, nəticə deterministikdir.

İstifadə: python analysis.py   (əvvəlcə: python data_prep.py)
Nəticələr: results/metrics_long.csv, results/metrics_wide.csv, results/corpus_stats.csv,
           results/sfb_top_bigrams.csv
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)  # kbd_eval.py (python -P ilə işə salındıqda da)
from kbd_eval import ALPHABET, PUSUD, QUERTY_AZ, az_lower, finger, from_rows, load_stats, metrics  # noqa: E402

DATA = os.path.join(ROOT, "data")
RESULTS = os.path.join(ROOT, "results")

CORPORA = {
    "kitab": "book.txt",
    "şərh": "comments.txt",
    "vikipediya": "wiki.txt",
}

SWAPS = [("f", "n"), ("a", "k"), ("j", "ə"), ("m", "ü"), ("e", "y"), ("h", "i")]
QUERTY_6 = from_rows("qmyrteuhopöğ", "ksdngiəalıj", "zxcvbfüçş")
# v1: kbd_eval.anneal (4 seed × 60k, top-600 bigram); 2-opt ilə belə yaxşılaşır → optimum deyil.
OPTIMAL_V1 = from_rows("fgüoöçzsşvxp", "tiaəemnrldk", "cğuıjqbyh")
# v2: sa_model.py, təkrarları silinməmiş kitab korpusunda (03.11.2026; kitab xərci 1,15725)
OPTIMAL_V2 = from_rows("gveüöxksycçf", "tiəaımnrldz", "pğoujqbşh")
# v3 (06.12.2026): eyni axtarış təkrarları silinmiş kitab korpusunda (SA 16 × 5 mln + 2-opt, bütün bigramlar;
# ILS 14/16 təsadüfi başlanğıc eyni nəticə; kitab xərci 1,15511). v2-dən fərq: e↔ü, a↔ə.
OPTIMAL = from_rows("gvüeöxksycçf", "tiaəımnrldz", "pğoujqbşh")

LAYOUTS = {
    "QÜERTY-Az": QUERTY_AZ,
    "PÜŞUD": PUSUD,
    "QÜERTY+6": QUERTY_6,
    "Optimal": OPTIMAL,
}


def apply_swaps(layout, swaps):
    lay = dict(layout)
    for a, b in swaps:
        lay[a], lay[b] = lay[b], lay[a]
    return lay


def sfb_top(layout, bi, n=10):
    """Ən böyük eyni barmaq bigramları: [(bigram, bütün bigramların %-i)], metrics() ilə eyni tərif."""
    B = sum(bi.values())
    sfb = [(a + b, c) for (a, b), c in bi.items() if a != b and finger(layout[a]) == finger(layout[b])]
    sfb.sort(key=lambda x: -x[1])
    return [(g, 100 * c / B) for g, c in sfb[:n]]


def capital_i_check(path, uni, bi):
    """Böyük I-nin payı və alternativ qaydanın (I → i, ingilis klaviaturasında İ əvəzinə yazılan I) təsiri:
    4 düzülüşün bütün faiz metrikləri üzrə ən böyük mütləq fərq (faiz bəndi). Əsas qayda: kbd_eval.az_lower."""
    text = open(path, encoding="utf-8").read()
    cap = text.count("I")
    if not cap:
        return 0, 0.0
    alt = collections.Counter(), collections.Counter()
    for line in text.replace("I", "İ").splitlines():
        for word in az_lower(line).split():
            w = [ch for ch in word if ch in ALPHABET]
            alt[0].update(w)
            alt[1].update(zip(w, w[1:]))
    diff = 0.0
    for lay in LAYOUTS.values():
        m0, m1 = metrics(lay, uni, bi), metrics(lay, *alt)
        diff = max(diff, max(abs(m0[k] - m1[k]) for k in m0 if k.endswith("%")))
    return cap, diff


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    assert set(QUERTY_6) == ALPHABET and set(OPTIMAL) == ALPHABET and set(OPTIMAL_V1) == ALPHABET
    assert apply_swaps(QUERTY_AZ, SWAPS) == QUERTY_6, "QÜERTY+6 CLAUDE.md-dəki dəyişmələrə uyğun deyil"
    os.makedirs(RESULTS, exist_ok=True)

    long_rows, stat_rows, top_rows = [], [], []
    for corpus, fname in CORPORA.items():
        uni, bi = load_stats(os.path.join(DATA, fname))
        U, B = sum(uni.values()), sum(bi.values())
        cap_i, alt_diff = capital_i_check(os.path.join(DATA, fname), uni, bi)
        stat_rows.append({
            "korpus": corpus,
            "fayl": fname,
            "hərf": U,
            "bigram": B,
            "ə payı %": round(100 * uni["ə"] / U, 4),
            "böyük I payı %": round(100 * cap_i / U, 4),
            "I → i qaydası ilə maks. fərq (faiz bəndi)": round(alt_diff, 4),
        })
        print(f"\n== {corpus}: {U:,} hərf, {B:,} bigram, ə = {100 * uni['ə'] / U:.2f}%")
        res = {name: metrics(lay, uni, bi) for name, lay in LAYOUTS.items()}
        keys = list(next(iter(res.values())))
        print(f"{'Metrika':24}" + "".join(f"{n:>12}" for n in LAYOUTS))
        for k in keys:
            print(f"{k:24}" + "".join(f"{res[n][k]:>12.2f}" for n in LAYOUTS))
            for n in LAYOUTS:
                long_rows.append({"korpus": corpus, "düzülüş": n, "metrika": k,
                                  "dəyər": round(res[n][k], 4)})
        for n, lay in LAYOUTS.items():
            for rank, (g, share) in enumerate(sfb_top(lay, bi), start=1):
                top_rows.append({"korpus": corpus, "düzülüş": n, "sıra": rank, "bigram": g,
                                 "bütün bigramların %-i": round(share, 4)})
        print("PÜŞUD-da ən böyük SFB: " + ", ".join(f"{g} {v:.2f}%" for g, v in sfb_top(PUSUD, bi, 6)))
        cost = {n: res[n]["Xərc (aşağı=yaxşı)"] for n in LAYOUTS}
        print("Xərc sıralaması: " + " < ".join(sorted(cost, key=cost.get)))

    # utf-8-sig: Excel Azərbaycan hərflərini düzgün açsın
    with open(os.path.join(RESULTS, "metrics_long.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["korpus", "düzülüş", "metrika", "dəyər"])
        w.writeheader()
        w.writerows(long_rows)

    cols = [(c, n) for c in CORPORA for n in LAYOUTS]
    metric_names = list(dict.fromkeys(r["metrika"] for r in long_rows))
    val = {(r["korpus"], r["düzülüş"], r["metrika"]): r["dəyər"] for r in long_rows}
    with open(os.path.join(RESULTS, "metrics_wide.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metrika"] + [f"{n} ({c})" for c, n in cols])
        for m in metric_names:
            w.writerow([m] + [f"{val[(c, n, m)]:.2f}" for c, n in cols])

    with open(os.path.join(RESULTS, "corpus_stats.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(stat_rows[0]))
        w.writeheader()
        w.writerows(stat_rows)
    with open(os.path.join(RESULTS, "sfb_top_bigrams.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(top_rows[0]))
        w.writeheader()
        w.writerows(top_rows)
    print(f"\nYazıldı: {RESULTS}")


if __name__ == "__main__":
    main()
