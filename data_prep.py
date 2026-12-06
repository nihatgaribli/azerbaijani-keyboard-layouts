#!/usr/bin/env python3
"""Korpusların yüklənməsi və hazırlanması.

Nəticə faylları (data/ qovluğunda, hər sətir bir mətn vahidi):
  book.txt      — kitab korpusu (NijatZeynalov/..., data/book_sentences_200k.txt), GPL-3.0
  comments.txt  — sosial şəbəkə və e-ticarət şərhləri, birinci sütun (başlıq sətri yoxdur).
                  Y. E. Aykac, evrenaykac/SentimentLabeledComments (.xlsx), MIT
  raw/136m/Keystrokes.zip — 136M Keystrokes (Dhakal et al. 2018), yalnız yüklənir; qeyri-kommersiya
                  tədqiqat lisenziyası, istinad şərti ilə
  wiki.txt      — Azərbaycan Vikipediyası (wikimedia/wikipedia 20231101.az), CC BY-SA 4.0;
                  seed sabit təsadüfi məqalə nümunəsi, ~10 mln hərf; məqalələr boş sətirlə ayrılır

İstifadə: python data_prep.py
Xam fayllar data/raw/ qovluğunda saxlanılır; artıq varsa yenidən yüklənmir.
URL-lər konkret commit/revizyaya bağlanıb və hər faylın SHA-256-ı yoxlanılır (03.11.2026).
"""
import hashlib
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(DATA, "raw")
sys.path.insert(0, ROOT)  # kbd_eval.py (python -P ilə işə salındıqda da)

SOURCES = {
    "book_sentences_200k.txt": "https://raw.githubusercontent.com/NijatZeynalov/"
        "norvig-s-spell-checker-algorithm-for-azerbaijani-language/9b9037163379745764f8f12413487f309c12d65b/"
        "data/book_sentences_200k.txt",
    "SentimentLabeledCommentsTwoDomainsMerged.xlsx": "https://raw.githubusercontent.com/"
        "evrenaykac/SentimentLabeledComments/777fc5a4eada49906878612a0c5093f2924b227e/"
        "SentimentLabeledCommentsTwoDomainsMerged.xlsx",
    "azwiki_20231101.parquet": "https://huggingface.co/datasets/wikimedia/wikipedia/"
        "resolve/b04c8d1ceb2f5cd4588862100d08de323dccfbaa/20231101.az/train-00000-of-00001.parquet",
    # 136M Keystrokes (Dhakal et al., CHI 2018), xərc modeli C üçün (dhakal_cost.py); 1,5 GB.
    # URL versiyalı deyil, ona görə SHA-256 yoxlanışı xüsusilə vacibdir (06.11.2026-da yüklənib).
    "136m/Keystrokes.zip": "https://userinterfaces.aalto.fi/136Mkeystrokes/data/Keystrokes.zip",
}
SHA256 = {
    "book_sentences_200k.txt": "d1b57e1899d5d5a19b6f3111f035c954c4c8b8599d22162c04343bb65d68d870",
    "SentimentLabeledCommentsTwoDomainsMerged.xlsx": "62ac03e9a988a30782137668c6c52b45aed0530cc26291dc916956671f2cb9e6",
    "azwiki_20231101.parquet": "e89a396f96447068c2cdd878beb8c3a582504c43ee922e7d6d5408908b213532",
    "136m/Keystrokes.zip": "5fb217e0e1273017a6789c5c7ebcc00eed624f2f6426c284da2077a88e270420",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(name):
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print(f"Yüklənir: {name}")
        urllib.request.urlretrieve(SOURCES[name], path)
    got = sha256(path)
    assert got == SHA256[name], f"{name}: SHA-256 uyğun deyil ({got}); faylı silib yenidən yükləyin"
    print(f"{name}: SHA-256 OK")
    return path


# Təkrarların təmizlənməsi (beşli rəy, 06.12.2026): hər korpusda tam eyni vahid (kitab cümləsi, şərh, Vikipediya
# sətri) yalnız ilk dəfə saxlanılır. Kitabda təkrarların çoxu səs-küydür (yükləmə su nişanı, müəllif adları, hər
# səhifədə təkrarlanan başlıqlar). Stimul setləri 03.11.2026-da təkrarlar silinməmiş fayllardan sabit seed ilə
# seçilib və ön qeydiyyatın materiallarıdır; onları dəyişməmək üçün make_stimuli.py həmin nüsxələri oxuyur:
# data/stimuli_source_book.txt və data/stimuli_source_wiki.txt (köhnə book.txt və wiki.txt ilə bayt-bayt eyni).


def prep_book():
    src = download("book_sentences_200k.txt")
    dst = os.path.join(DATA, "book.txt")
    raw = os.path.join(DATA, "stimuli_source_book.txt")
    n = kept = chars = chars_kept = 0
    seen = set()
    with open(src, encoding="utf-8", errors="replace") as f, open(dst, "w", encoding="utf-8") as g, \
            open(raw, "w", encoding="utf-8") as r:
        for line in f:
            line = line.strip()
            if line:
                r.write(line + "\n")
                n += 1
                chars += len(line)
                if line not in seen:
                    seen.add(line)
                    g.write(line + "\n")
                    kept += 1
                    chars_kept += len(line)
    print(f"book.txt: {kept:,} sətir ({n - kept:,} təkrar silindi, {n:,} sətirdən; sətirlərin {100 * (n - kept) / n:.1f}%-i, "
          f"simvolların {100 * (chars - chars_kept) / chars:.1f}%-i)")


def prep_comments():
    import openpyxl

    src = download("SentimentLabeledCommentsTwoDomainsMerged.xlsx")
    dst = os.path.join(DATA, "comments.txt")
    wb = openpyxl.load_workbook(src, read_only=True)
    n = kept = 0
    seen = set()
    with open(dst, "w", encoding="utf-8") as g:
        for comment, _label in wb.active.iter_rows(values_only=True):
            text = " ".join(("" if comment is None else str(comment)).split())
            if text:
                n += 1
                if text not in seen:
                    seen.add(text)
                    g.write(text + "\n")
                    kept += 1
    print(f"comments.txt: {kept:,} şərh ({n - kept:,} təkrar silindi)")


# ---- Vikipediya --------------------------------------------------------------
# Azərbaycan Vikipediyası, 2023-11-01 dampı (wikimedia/wikipedia, Hugging Face), CC BY-SA 4.0.
WIKI_SEED = 42
WIKI_TARGET_LETTERS = 10_000_000   # kitab korpusu ilə müqayisəli həcm (8,9 mln)
WIKI_MIN_ARTICLE_CHARS = 1000      # qaralama (bot stub) məqalələri at
WIKI_MIN_LINE_CHARS = 40           # başlıq və siyahı sətirlərini at, nəsri saxla
WIKI_STOP_SECTIONS = {"istinadlar", "xarici keçidlər", "ədəbiyyat", "həmçinin bax",
                      "mənbə", "mənbələr", "qeydlər"}


def wiki_article_lines(text):
    for line in text.split("\n"):
        line = line.strip()
        if line.lower().replace("i̇", "i") in WIKI_STOP_SECTIONS:
            break
        if len(line) >= WIKI_MIN_LINE_CHARS:
            yield " ".join(line.split())


def prep_wiki():
    import random
    import pyarrow.parquet as pq
    from kbd_eval import ALPHABET

    path = download("azwiki_20231101.parquet")
    table = pq.read_table(path, columns=["title", "text"])
    titles = table.column("title").to_pylist()
    texts = table.column("text").to_pylist()

    idx = [i for i in range(len(texts))
           if len(texts[i]) >= WIKI_MIN_ARTICLE_CHARS and "(dəqiqləşdirmə)" not in titles[i]]
    random.Random(WIKI_SEED).shuffle(idx)

    def write(dst, dedup):
        letters = articles = dropped = 0
        seen = set()
        with open(dst, "w", encoding="utf-8") as g:
            for i in idx:
                lines = list(wiki_article_lines(texts[i]))
                if dedup:
                    new = [ln for ln in lines if ln not in seen]
                    dropped += len(lines) - len(new)
                    seen.update(new)
                    lines = new
                if not lines:
                    continue
                if articles:
                    g.write("\n")  # məqalələr arasında boş sətir (bootstrap vahidi = məqalə)
                for line in lines:
                    g.write(line + "\n")
                    letters += sum(ch in ALPHABET for ch in line.lower())
                articles += 1
                if letters >= WIKI_TARGET_LETTERS:
                    break
        print(f"{os.path.basename(dst)}: {articles:,} məqalə (namizəd {len(idx):,}), ~{letters:,} hərf"
              + (f", {dropped:,} təkrar sətir silindi" if dedup else ""))
    write(os.path.join(DATA, "stimuli_source_wiki.txt"), dedup=False)
    write(os.path.join(DATA, "wiki.txt"), dedup=True)



if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    prep_book()
    prep_comments()
    prep_wiki()
    if "--no-136m" not in sys.argv:
        download("136m/Keystrokes.zip")   # emal dhakal_cost.py-dədir
