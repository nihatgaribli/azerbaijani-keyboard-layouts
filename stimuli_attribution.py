#!/usr/bin/env python3
"""Stimul cümlələrinin mənbəyi (CC BY-SA 4.0 atribusiyası): hər cümlənin götürüldüyü Vikipediya məqaləsi.

docs/stimuli/ və study/typing_test.html Azərbaycan Vikipediyasından (wikimedia/wikipedia, 20231101.az) götürülmüş
cümlələrdən ibarətdir. Bu skript data_prep.py-nin məqalə sırasını (WIKI_SEED) və make_stimuli.py-nin cümlə
ayırma/normallaşdırma qaydasını təkrarlayır və hər stimulu ilk rast gəlindiyi məqaləyə bağlayır.

Çıxış: docs/stimuli/sources.csv (fayl, yer, cümlə, məqalə, URL).
İstifadə: python stimuli_attribution.py   (data_prep.py və make_stimuli.py-dən sonra)
"""
import csv
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import data_prep as dp  # noqa: E402
from kbd_eval import ALPHABET  # noqa: E402
from make_stimuli import ALLOWED, ROMAN, az_lower  # noqa: E402

STIM = os.path.join(ROOT, "docs", "stimuli")


def normalise(line):
    """make_stimuli.candidates ilə eyni: cümlələrə böl, süzgəcin formal hissəsi, kiçilt və durğu işarələrini at."""
    for sent in re.split(r"(?<=[.!?])\s+", line.strip()):
        if not sent or any(ch not in ALLOWED for ch in sent):
            continue
        if any(ROMAN.match(tok.strip(".,;:—–-")) for tok in sent.split()):
            continue
        s = " ".join(re.sub(r"[.,;:—–-]", " ", az_lower(sent)).split())
        if s:
            yield s


def main():
    import pyarrow.parquet as pq
    sys.stdout.reconfigure(encoding="utf-8")
    path = os.path.join(dp.RAW, "azwiki_20231101.parquet")
    table = pq.read_table(path, columns=["title", "text", "url"])
    titles, texts, urls = (table.column(c).to_pylist() for c in ("title", "text", "url"))
    idx = [i for i in range(len(texts))
           if len(texts[i]) >= dp.WIKI_MIN_ARTICLE_CHARS and "(dəqiqləşdirmə)" not in titles[i]]
    random.Random(dp.WIKI_SEED).shuffle(idx)

    # data_prep.prep_wiki(dedup=False) ilə eyni məqalə ardıcıllığı (stimuli_source_wiki.txt)
    src, letters = {}, 0
    for i in idx:
        lines = list(dp.wiki_article_lines(texts[i]))
        if not lines:
            continue
        for line in lines:
            for s in normalise(line):
                src.setdefault(s, i)     # ilk rast gəlinən məqalə (make_stimuli-dəki "seen" kimi)
            letters += sum(ch in ALPHABET for ch in line.lower())
        if letters >= dp.WIKI_TARGET_LETTERS:
            break

    rows, missing = [], []
    for fname, keycols in (("stimuli.csv", ("set", "nömrə")), ("practice.csv", ("nömrə",)),
                           ("baseline_block.csv", ("hissə", "nömrə"))):
        with open(os.path.join(STIM, fname), encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                s = r["cümlə"]
                i = src.get(s)
                if i is None:
                    missing.append((fname, s))
                    continue
                rows.append({"fayl": fname, "yer": "/".join(r[k] for k in keycols), "cümlə": s,
                             "məqalə": titles[i], "URL": urls[i]})
    assert not missing, f"mənbəsi tapılmayan cümlələr: {missing[:5]} ({len(missing)})"
    with open(os.path.join(STIM, "sources.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["fayl", "yer", "cümlə", "məqalə", "URL"])
        w.writeheader()
        w.writerows(rows)
    print(f"Yazıldı: docs/stimuli/sources.csv ({len(rows)} cümlə, {len({r['məqalə'] for r in rows})} məqalə)")


if __name__ == "__main__":
    main()
