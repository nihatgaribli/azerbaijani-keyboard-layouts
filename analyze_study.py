#!/usr/bin/env python3
"""İstifadəçi testinin təhlili (docs/user_study_plan.md, bölmə 5–6).

Giriş: study/typing_test.html-in yaratdığı JSON faylları (hər iştirakçı × sessiya bir fayl).
Ölçülər ("test" fazası; H1 qarışıq modelinə sessiya 5 məşqinin ilk PRACTICE_K cümləsi də daxildir):
  WPM  = (|T| − 1) / S × 60 / 5; S — ilk və sonuncu simvol düyməsi arası (Enter daxil deyil).
  MSD  = Levenshtein(təqdim olunan, yazılan); düzəldilməmiş səhv dərəcəsi = MSD / max(|P|, |T|).
  TER  = (MSD + IF) / (C + MSD + IF), C = max(|P|, |T|) − MSD  (Soukoreff & MacKenzie 2003);
         IF ≈ Backspace sayı (hər silinən simvol səhv sayılır — yaxınlaşma).
  IKI  — yalnız səhvsiz yazılmış sözlərdə (söz yazılarkən Backspace olmayıb və təqdim olunan
         sözlə eynidir), ardıcıl iki simvol düyməsi arası, 0 < IKI ≤ 2000 ms.
Bigram sinifləri: A — QÜERTY-Az-da SFB, QÜERTY+6-da yox; B — əksinə (results/bigram_classes.csv);
M — yerini dəyişən hərf (a e f h i j k m n y ü ə) var, SFB statusu dəyişmir; S — qalan hamısı.
A və B bigramlarının hamısında yerini dəyişən hərf var; ona görə əsas müqayisə qrupu M-dir
(yeni hərf yerinin tanışsızlığı A/B və M-də eynidir, fərq yalnız SFB statusundadır).
Fərziyyələr:
  H1  (əsas) qarışıq model lmm.fit: log(IKI) ~ sinif × sessiya
      + (1 + sinif + sessiya + sinif:sessiya || iştirakçı) + (1 + sessiya || bigram), yalnız A və M tokenləri,
      sessiya 0 (test + baza bloku) və sessiya 5 (test + məşqin ilk PRACTICE_K cümləsi); sinif × sessiya < 0,
      Wald statistikası t(n − 1) paylanması ilə. İki mərhələli ardıcıl dizayn (--stage): aralıq n = 25 (nominal p həddi
      0,0132), yekun n = 40 (0,0450); işə götürmə 40-dan tez bitsə yekun hədd seq_p_bound ilə hesablanır; aralıqda yalnız
      effektivlik üçün dayanma. Nəticə üç ssenari ilə (classify: dəstəklənir / qeyri-müəyyən / maraq doğuran effekt yoxdur,
      SESOI = −0,05); aralıqda dəstəklənmirsə qərar "davam et"-dir.
      Həssaslıq: baza blokunun 2-ci hissəsi xaric; yalnız test cümlələri. Yorğunluq: S0-da sinif × hissə (qarışıq model).
  H1m (əlavə, əvvəlki əsas test) log(median IKI_A / median IKI_M): sessiya 5 − sessiya 0 < 0  (bir nümunəli t-testi)
  H1b eyni qarışıq model B və M tokenləri ilə, > 0 (H1bm: median versiyası);  əlavə: S ilə müqayisə (tanışsızlıqla qarışıq).
      Ardıcıl yoxlama (gatekeeping, beşli rəy 06.12.2026): H1b yalnız H1 dəstəklənəndə təsdiqedici test kimi qiymətləndirilir.
  H1 həssaslıq (kovariatlar): eyni model + əl alternasiyası (bigram həmin sessiyanın düzülüşündə iki əllə yazılırmı) və
      yerini dəyişən hərf sayı × sessiya; A sinfində alternasiya S0 → S5 0% → 90% artır, ona görə əsas test SFB-ni
      alternasiyadan ayırmır (beşli rəy).
  Müdaxilə səhvləri (kəşfiyyat): yerini dəyişən hərfin hədəf olduğu basmalarda o biri düzülüşdəki yerinin basılma payı
      (sessiya 0 — şans səviyyəsi, çünki QÜERTY+6 hələ öyrənilməyib); intrusions.csv.
  H2  sessiya 1–5 WPM meyli > 0, TER meyli < 0 (iştirakçı meylləri üzrə t-testi)
  H3  WPM sessiya 6 − sessiya 0 (kəşfiyyat: cütləşmiş fərq və 95% CI; istiqamətli proqnoz yoxdur)
  Əlavə: sessiya 5-də bigram median IKI ilə İşeri–Ekşioğlu Table 6 xərci arasında Spearman ρ.
Keyfiyyət: düzülüş uyğunsuzluğu > 5% olan sessiyalar xaric edilir (səhv düzülüş).

İstifadə: python analyze_study.py --stage aralıq|yekun [--data data/study] [--out results/study]
          python analyze_study.py --stage yekun --post 2 --data data/pilot   (pilot: sessiya 0 → 2, yalnız təsviri)
"""
import argparse
import csv
import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import lmm  # noqa: E402
from analysis import LAYOUTS  # noqa: E402
from kbd_eval import hand  # noqa: E402
from make_typing_test import CODE_POS  # noqa: E402
from measured_cost import KEYNUM, load_table6  # noqa: E402

MAX_IKI = 2000.0
MAX_MISMATCH = 0.05
PRACTICE_K = 25            # H1: sessiya 5 məşqinin ilk 25 cümləsi (20 WPM ilə 15 dəqiqədə 26-ya çatılır; power_sim.py)
WPM_RANGE = (5.0, 250.0)   # bu aralıqdan kənar cümlələr (məs. ilişmiş düymə) WPM ortasına daxil edilmir


def az_lower(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def char_events(trial):
    return [(t, k) for t, k, _ in trial["events"] if len(k) == 1]


def trial_measures(tr):
    P, T = tr["presented"], tr["transcribed"]
    ch = char_events(tr)
    wpm = None
    if len(ch) >= 2 and len(T) >= 2 and ch[-1][0] > ch[0][0]:
        wpm = (len(T) - 1) / ((ch[-1][0] - ch[0][0]) / 1000) * 60 / 5
    msd = levenshtein(P, T)
    n_bs = sum(k == "Backspace" for _, k, _ in tr["events"])
    c = max(len(P), len(T)) - msd
    return {"wpm": wpm, "msd": msd, "uer": msd / max(len(P), len(T)),
            "ter": (msd + n_bs) / (c + msd + n_bs), "backspace": n_bs}


def clean_word_ikis(tr):
    """Səhvsiz yazılmış sözlərdən (bigram, IKI) cütləri."""
    words = tr["presented"].split(" ")
    out, cur, dirty, wi = [], [], False, 0
    for t, k, _ in tr["events"]:
        if k == "Backspace":
            if not cur:            # boşluq silindi → seqmentasiya etibarsızdır, qalanını at
                return out
            dirty = True
            cur.pop()
            continue
        if k in (" ", "Enter"):
            if cur and not dirty and wi < len(words) and "".join(c for c, _ in cur) == words[wi]:
                for (c1, t1), (c2, t2) in zip(cur, cur[1:]):
                    iki = t2 - t1
                    if 0 < iki <= MAX_IKI:
                        out.append((az_lower(c1 + c2), iki))
            if cur:
                wi += 1
            cur, dirty = [], False
            continue
        if len(k) == 1:
            cur.append((az_lower(k), t))
    return out


def load_sessions(data_dir):
    files = sorted(glob.glob(os.path.join(data_dir, "*.json")))
    by_key = {}
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        assert d.get("app") == "az-typing-test", f
        key = (d["participant"], d["session"])
        if key in by_key:
            print(f"  DİQQƏT: {key} üçün bir neçə fayl; sonuncu (finished) götürülür")
            if d["finished"] < by_key[key]["finished"]:
                continue
        by_key[key] = d
    return by_key


MOVED = {c for c in LAYOUTS["QÜERTY-Az"] if LAYOUTS["QÜERTY-Az"][c] != LAYOUTS["QÜERTY+6"][c]}
CLASSES = "ABMS"


def bigram_classes():
    ab = {}
    with open(os.path.join(ROOT, "results", "bigram_classes.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            ab[r["bigram"]] = r["sinif"][0]

    def cls(b):
        if b in ab:
            return ab[b]
        return "M" if b[0] in MOVED or b[1] in MOVED else "S"
    return cls


def intrusions(d):
    """Müdaxilə səhvləri (bir sessiya, test cümlələri): hədəf hərf yerini dəyişən hərfdir, ona qədər yazılan mətn
    təqdim olunanla eynidir və basılan fiziki düymə hədəf hərfin o biri düzülüşdəki yeridir. Qaytarır: hədəf sayı,
    hədəfdə səhv, müdaxilə."""
    cur = d["layout"]
    other = LAYOUTS["QÜERTY+6" if cur == "QÜERTY-Az" else "QÜERTY-Az"]
    targets = errors = intr = 0
    for tr in d["trials"]:
        if tr["phase"] != "test":
            continue
        P = az_lower(tr["presented"])
        typed = []
        for _, k, code in tr["events"]:
            if k == "Backspace":
                if typed:
                    typed.pop()
                continue
            if not (len(k) == 1):
                continue
            i = len(typed)
            if i < len(P) and P[i] in MOVED and "".join(typed) == P[:i]:
                targets += 1
                if az_lower(k) != P[i]:
                    errors += 1
                    intr += CODE_POS.get(code) == other[P[i]]
            typed.append(az_lower(k))
    return targets, errors, intr


def ttest_summary(name, x, expect):
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return {"test": name, "n": n, "qeyd": "kifayət qədər iştirakçı yoxdur"}
    m, sd = x.mean(), x.std(ddof=1)
    se = sd / np.sqrt(n)
    tcrit = stats.t.ppf(0.975, n - 1)
    t, p = stats.ttest_1samp(x, 0.0)
    return {"test": name, "n": n, "orta": round(m, 5), "CI 2.5%": round(m - tcrit * se, 5),
            "CI 97.5%": round(m + tcrit * se, 5), "d_z": round(m / sd, 3) if sd > 0 else None,
            "t": round(t, 3), "p (iki tərəfli)": round(p, 5),
            **({"gözlənilən istiqamət": expect, "istiqamət uyğundur": bool((m < 0) if expect == "<0" else (m > 0))}
               if expect else {})}


SEQ_N = (25, 40)          # ardıcıl dizayn: aralıq və planlaşdırılan yekun analiz (yeddinci rəy)
SEQ_ALPHA = 0.05
SESOI = -0.05             # ən kiçik maraqlı effekt (H1 əmsalı, log vahidi)


def obf_bounds(fracs, alpha=SEQ_ALPHA):
    """Lan–DeMets O'Brien–Fleming tipli α xərcləmə, α(t) = 2 − 2Φ(z_{α/2}/√t), iki tərəfli.
    Qaytarır: |z| sərhədləri, nominal iki tərəfli p hədləri, kumulyativ α. Z_j, Z_k korrelyasiyası √(t_j/t_k)."""
    from scipy.optimize import brentq
    from scipy.stats import multivariate_normal, norm
    za = norm.ppf(1 - alpha / 2)
    spend = [float(2 - 2 * norm.cdf(za / np.sqrt(t))) for t in fracs]
    bounds = [float(norm.ppf(1 - spend[0] / 2))]
    for k in range(1, len(fracs)):
        cov = np.array([[np.sqrt(min(a, b) / max(a, b)) for b in fracs[:k + 1]] for a in fracs[:k + 1]])
        mvn = multivariate_normal(mean=np.zeros(k + 1), cov=cov)

        def cum_reject(c):
            hi = np.array(bounds + [c])
            tot = 0.0
            for mask in range(2 ** (k + 1)):          # qutu ehtimalı: inklüziya-ekskluziya
                corner = np.where([(mask >> j) & 1 for j in range(k + 1)], -hi, hi)
                tot += (-1) ** bin(mask).count("1") * mvn.cdf(corner)
            return 1 - tot
        bounds.append(float(brentq(lambda c: cum_reject(c) - spend[k], 0.5, 10)))
    return bounds, [float(2 * (1 - norm.cdf(b))) for b in bounds], spend


def final_p_given_interim(z1, rho, alpha=SEQ_ALPHA):
    """Aralıqda |z| sərhədi z1 artıq istifadə olunub; Z1 ilə yekun Z2 arasında korrelyasiya rho = √(n_aralıq/n_yekun).
    Yekun |z| sərhədi c elə seçilir ki, P(|Z1| ≥ z1 və ya |Z2| ≥ c) = alpha (iki tərəfli). Qaytarır: nominal p həddi."""
    from scipy.optimize import brentq
    from scipy.stats import multivariate_normal, norm
    mvn = multivariate_normal(mean=[0.0, 0.0], cov=[[1.0, rho], [rho, 1.0]])

    def box(c):                                   # P(|Z1| < z1, |Z2| < c)
        return (mvn.cdf([z1, c]) - mvn.cdf([-z1, c]) - mvn.cdf([z1, -c]) + mvn.cdf([-z1, -c]))
    c = brentq(lambda c: (1 - box(c)) - alpha, 0.5, 10)
    return float(2 * (1 - norm.cdf(c)))


def seq_p_bound(stage, n, n_interim=SEQ_N[0], n_max=SEQ_N[1]):
    """Bu analizin nominal iki tərəfli p həddi (ön qeydiyyat, Sample size).
    Aralıq: Lan–DeMets O'Brien–Fleming, informasiya payı n_interim/n_max (25/40 → 0,0132).
    Yekun: aralıqda faktiki istifadə olunan sərhəd saxlanılır və yekun hədd həqiqi korrelyasiya √(n_interim/n) ilə
    ümumi α = 0,05 olacaq şəkildə həll edilir (n = 40 → 0,0450; işə götürmə 40-dan tez bitsə hədd bir az yüksəlir).
    n ≤ n_interim (aralıq analiz aparılmayıb): tək analiz, α = 0,05."""
    z1, p1 = [x[0] for x in obf_bounds([n_interim / n_max, 1.0])[:2]]
    if stage == "aralıq":
        return p1
    if n <= n_interim:
        return SEQ_ALPHA
    return final_p_given_interim(z1, np.sqrt(n_interim / n))


def classify(b, se, p, n, p_bound, sesoi=SESOI):
    """Ön qeydiyyatdakı üç ssenari (H1, gözlənilən istiqamət mənfi):
    'dəstəklənir' — p < sərhəd və b < 0;
    'maraq doğuran effekt yoxdur' — dəstəklənmir və 90% CI-nin aşağı həddi > SESOI (bir tərəfli α = 0,05);
    'qeyri-müəyyən' — qalan bütün hallar: dəstəklənmir və 90% CI-nin aşağı həddi ≤ SESOI (adətən CI həm 0-ı, həm də
    SESOI-ni əhatə edir; p mərhələ həddi ilə 0,05 arasında olanda adi 95% CI 0-ı istisna edə bilər)."""
    if p < p_bound and b < 0:
        return "dəstəklənir"
    if b - stats.t.ppf(0.95, n - 1) * se > sesoi:
        return "maraq doğuran effekt yoxdur"
    return "qeyri-müəyyən"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "study"))
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "study"))
    ap.add_argument("--stage", choices=["aralıq", "yekun"], required=True,
                    help=f"ardıcıl dizayn: aralıq (n = {SEQ_N[0]}) və ya yekun analiz; H1/H1b üçün p həddi buna görə seçilir. "
                         "Aralıqda yalnız 'dəstəklənir' tədqiqatı dayandırır, başqa nəticə 'davam et' deməkdir (boşluq üçün dayanma yoxdur)")
    ap.add_argument("--post", type=int, choices=[2, 3, 4, 5], default=5,
                    help="müqayisə sessiyası: əsas test 5; pilot 2 (yalnız təsviri, qərar verilmir)")
    args = ap.parse_args()
    POST = args.post
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(args.out, exist_ok=True)

    sessions = load_sessions(args.data)
    print(f"Fayl: {len(sessions)} (iştirakçı × sessiya), iştirakçı: {len({p for p, _ in sessions})}")
    cls = bigram_classes()
    T6 = load_table6()

    trial_rows, ps_rows, iki_by, lmm_tok, intr_rows = [], {}, {}, [], []
    excluded = []
    for (pid, s), d in sorted(sessions.items()):
        lc = d["layout_check"]
        rate = lc["mismatches"] / lc["checked"] if lc["checked"] else 0.0
        if rate > MAX_MISMATCH:
            excluded.append((pid, s, rate))
            continue
        tests = [t for t in d["trials"] if t["phase"] == "test"]
        ms = [trial_measures(t) for t in tests]
        for t, m in zip(tests, ms):
            trial_rows.append({"iştirakçı": pid, "sessiya": s, "düzülüş": d["layout"], "cümlə": t["index"], **m})
        pairs = [pc for t in tests for pc in clean_word_ikis(t)]
        iki_by[(pid, s)] = pairs
        if s in (0, POST):
            prac = [t for t in d["trials"] if t["phase"] == "practice" and t["index"] <= PRACTICE_K] if s == POST else []
            blk = {k: [t for t in d["trials"] if t["phase"] == "baseline" and t.get("block") == k] for k in (1, 2)} if s == 0 else {}
            for part, trs in (("test", tests), ("məşq", prac), ("blok1", blk.get(1, [])), ("blok2", blk.get(2, []))):
                for t in trs:
                    for b, i in clean_word_ikis(t):
                        if cls(b) in ("A", "B", "M"):
                            L = LAYOUTS[d["layout"]]
                            alt = float(hand(L[b[0]]) != hand(L[b[1]])) if b[0] in L and b[1] in L else 0.0
                            nm = (b[0] in MOVED) + (b[1] in MOVED)
                            lmm_tok.append((pid, b, cls(b), 0.5 if s == POST else -0.5, np.log(i), part, alt, nm))
        wpms = [m["wpm"] for m in ms if m["wpm"] is not None and WPM_RANGE[0] <= m["wpm"] <= WPM_RANGE[1]]
        n_bad = sum(m["wpm"] is None or not WPM_RANGE[0] <= m["wpm"] <= WPM_RANGE[1] for m in ms)
        if n_bad:
            print(f"  DİQQƏT: {pid} sessiya {s} — {n_bad} cümlədə WPM {WPM_RANGE} aralığından kənardır, ortaya daxil edilmir")
        tg, er, it = intrusions(d)
        intr_rows.append({"iştirakçı": pid, "sessiya": s, "düzülüş": d["layout"], "hədəf (yerini dəyişən hərf)": tg,
                          "hədəfdə səhv": er, "müdaxilə": it, "müdaxilə / 1000 hədəf": round(1000 * it / tg, 3) if tg else np.nan,
                          "müdaxilə / səhv": round(it / er, 4) if er else np.nan})
        med = {c: np.median([i for b, i in pairs if cls(b) == c] or [np.nan]) for c in CLASSES}
        cnt = {c: sum(cls(b) == c for b, _ in pairs) for c in CLASSES}
        ps_rows[(pid, s)] = {"iştirakçı": pid, "sessiya": s, "düzülüş": d["layout"],
                             "WPM": np.mean(wpms) if wpms else np.nan,
                             "TER": np.mean([m["ter"] for m in ms]), "UER": np.mean([m["uer"] for m in ms]),
                             "uyğunsuzluq %": 100 * rate,
                             **{f"IKI median {c}": med[c] for c in CLASSES},
                             **{f"bigram sayı {c}": cnt[c] for c in CLASSES}}
    for pid, s, rate in excluded:
        print(f"  XARİC: {pid} sessiya {s} — düzülüş uyğunsuzluğu {100 * rate:.1f}%")

    pids = sorted({p for p, _ in ps_rows})
    print("\nWPM (iştirakçı × sessiya):")
    for p in pids:
        print(f"  {p}: " + "  ".join(f"S{s} {ps_rows[(p, s)]['WPM']:.1f}" for s in range(7) if (p, s) in ps_rows))

    def logratio(p, s, c, ref):
        r = ps_rows.get((p, s))
        return np.log(r[f"IKI median {c}"] / r[f"IKI median {ref}"]) if r else np.nan

    hyp = []
    both = [p for p in pids if (p, 0) in ps_rows and (p, POST) in ps_rows]
    variants = [("A", "H1 (əsas)", "<0", None, False), ("B", "H1b (əsas)", ">0", None, False),
                ("A", "H1 həssaslıq: baza blokunun 2-ci hissəsi xaric", "<0", {"blok2"}, False),
                ("A", "H1 həssaslıq: yalnız test cümlələri", "<0", {"məşq", "blok1", "blok2"}, False),
                ("A", "H1 həssaslıq: kovariatlar (əl alternasiyası; yerini dəyişən hərf sayı × sessiya)", "<0", set(), True)]
    h1_decision = None
    for c, name, expect, drop, cov in variants:
        tok = [t for t in lmm_tok if t[0] in both and t[2] in (c, "M") and not (drop and t[5] in drop)]
        if len(both) < 3:
            break
        f = lmm.fit([t[4] for t in tok], [t[0] for t in tok], [t[1] for t in tok],
                    [0.5 if t[2] == c else -0.5 for t in tok], [t[3] for t in tok], starts=2,
                    covars=np.column_stack([[t[6] for t in tok], [t[7] * t[3] for t in tok]]) if cov else None)
        b, se = f["beta"][3], f["se"][3]
        tq = stats.t.ppf(0.975, len(both) - 1)      # Wald statistikası t(n − 1) ilə (H0-da kalibrlənib; power_sim.h1_models)
        pt = float(2 * stats.t.sf(abs(f["z"][3]), len(both) - 1))
        seq = {}
        if drop is None and POST != 5:               # pilot: yalnız təsviri
            seq = {"mərhələ": f"pilot (S0 → S{POST})", "qərar": "yoxdur (pilot təsviridir)"}
        elif drop is None:                           # əsas testlər: ardıcıl sərhəd və (H1 üçün) üç ssenari
            pb = seq_p_bound(args.stage, len(both))
            if c == "A":
                q = classify(b, se, pt, len(both), pb)
                h1_decision = q
                if args.stage == "aralıq" and q != "dəstəklənir":
                    q = f"davam et (yekun analiz, n = {SEQ_N[1]})"
            elif h1_decision != "dəstəklənir":     # gatekeeping: H1 → H1b (ailə üzrə α = 0,05)
                q = "təsdiqedici test aparılmır (H1 dəstəklənmədi; nəticə yalnız təsviridir)"
            else:
                q = "dəstəklənir" if pt < pb and b > 0 else "dəstəklənmir"
            seq = {"mərhələ": args.stage, "p həddi (O'Brien–Fleming)": round(pb, 5),
                   "90% CI aşağı": round(float(b - stats.t.ppf(0.95, len(both) - 1) * se), 5), "qərar": q}
        hyp.append({"test": f"{name}: qarışıq model, sinif × sessiya ({c} − M, S{POST} − S0)", "n": len(both), **seq,
                    "orta": round(float(b), 5), "CI 2.5%": round(float(b - tq * se), 5), "CI 97.5%": round(float(b + tq * se), 5),
                    "t (sd = n − 1)": round(float(f["z"][3]), 3), "p (iki tərəfli)": round(float(2 * stats.t.sf(abs(f["z"][3]), len(both) - 1)), 5), "gözlənilən istiqamət": expect,
                    "istiqamət uyğundur": bool((b < 0) if expect == "<0" else (b > 0)),
                    "qeyd": f"token {len(tok)} (məşq {sum(t[5] == 'məşq' for t in tok)}, blok {sum(t[5].startswith('blok') for t in tok)}), "
                            f"bigram {len({t[1] for t in tok})}, "
                            f"REML yığıldı: {f['ok']}; " + ", ".join(f"{c} SD {v:.3f}" for c, v in zip(lmm.COMPONENTS, f["sd"]))
                            + f", qalıq SD {f['sigma']:.3f}"})
    for c, name, expect in (("A", "H1", "<0"), ("B", "H1b", ">0")):
        for ref, tag in (("M", ""), ("S", " [əlavə, tanışsızlıqla qarışıq]")):
            d = [logratio(p, POST, c, ref) - logratio(p, 0, c, ref) for p in both]
            hyp.append(ttest_summary(f"{name}m: Δlog(IKI_{c}/IKI_{ref}), S{POST} − S0{tag}",
                                     [x for x in d if np.isfinite(x)], expect))
    # Yorğunluq yoxlaması (sessiya 0): A/M nisbəti baza blokunun 2-ci hissəsində 1-ciyə (və blok testə) nisbətən dəyişirmi?
    # Eyni qarışıq model (sessiya əvəzinə hissə); bigramın təsadüfi effekti hissələrin fərqli tərkibini udur.
    for x, y in (("blok2", "blok1"), ("blok", "test")):
        sel = [t for t in lmm_tok if t[0] in both and t[3] < 0 and t[2] in ("A", "M") and (t[5] == y or t[5].startswith(x))]
        if len(both) < 3 or not sel or len({t[5] == y for t in sel}) < 2:
            continue
        f = lmm.fit([t[4] for t in sel], [t[0] for t in sel], [t[1] for t in sel],
                    [0.5 if t[2] == "A" else -0.5 for t in sel], [-0.5 if t[5] == y else 0.5 for t in sel], starts=2)
        b, se = f["beta"][3], f["se"][3]
        tq = stats.t.ppf(0.975, len(both) - 1)      # Wald statistikası t(n − 1) ilə (H0-da kalibrlənib; power_sim.h1_models)
        hyp.append({"test": f"Yorğunluq (S0, qarışıq model): sinif × hissə ({x} − {y})", "n": len(both),
                    "orta": round(float(b), 5), "CI 2.5%": round(float(b - tq * se), 5), "CI 97.5%": round(float(b + tq * se), 5),
                    "t (sd = n − 1)": round(float(f["z"][3]), 3), "p (iki tərəfli)": round(float(2 * stats.t.sf(abs(f["z"][3]), len(both) - 1)), 5),
                    "qeyd": "yoxlama; əsas test dəyişmir, həssaslıq analizi 2-ci hissəsiz verilir"})
    slopes_w, slopes_t = [], []
    for p in pids:
        ss = [s for s in range(1, 6) if (p, s) in ps_rows]
        if len(ss) >= 3:
            slopes_w.append(np.polyfit(ss, [ps_rows[(p, s)]["WPM"] for s in ss], 1)[0])
            slopes_t.append(np.polyfit(ss, [ps_rows[(p, s)]["TER"] for s in ss], 1)[0])
    hyp.append(ttest_summary("H2: WPM meyli (S1–S5, söz/dəq/sessiya)", slopes_w, ">0"))
    hyp.append(ttest_summary("H2: TER meyli (S1–S5)", slopes_t, "<0"))
    d63 = [ps_rows[(p, 6)]["WPM"] - ps_rows[(p, 0)]["WPM"] for p in pids if (p, 0) in ps_rows and (p, 6) in ps_rows]
    h3 = {k: v for k, v in ttest_summary("H3: WPM S6 − S0 (interferensiya, kəşfiyyat)", d63, None).items()
          if k not in ("t", "p (iki tərəfli)")}     # ön qeydiyyat: hipotez testi yoxdur, yalnız fərq və 95% CI
    h3["qeyd"] = "istiqamətli proqnoz və ekvivalentlik sərhədi yoxdur; fərq və 95% CI verilir (ön qeydiyyat)"
    hyp.append(h3)

    # İşeri–Ekşioğlu xərcləri ilə korrelyasiya (sessiya POST, QÜERTY+6)
    lay = LAYOUTS["QÜERTY+6"]
    rhos = []
    for p in pids:
        pairs = iki_by.get((p, POST), [])
        g = defaultdict(list)
        for b, i in pairs:
            g[b].append(i)
        xs, ys = [], []
        for b, v in g.items():
            if len(v) >= 3 and all(ch in lay for ch in b):
                xs.append(T6[KEYNUM[lay[b[0]]], KEYNUM[lay[b[1]]]])
                ys.append(np.median(v))
        if len(xs) >= 10:
            rhos.append(stats.spearmanr(xs, ys).statistic)
    if rhos:
        hyp.append({"test": f"Əlavə: Spearman ρ (median IKI vs Table 6), S{POST}", "n": len(rhos),
                    "orta": round(float(np.mean(rhos)), 4), "CI 2.5%": round(float(np.percentile(rhos, 2.5)), 4),
                    "CI 97.5%": round(float(np.percentile(rhos, 97.5)), 4),
                    "qeyd": "iştirakçılar üzrə ρ paylanması (CI sütunları — 2.5/97.5 faizlər)"})

    # Müdaxilə səhvləri (kəşfiyyat): sessiya 0 (QÜERTY-Az, QÜERTY+6 hələ öyrənilməyib) şans səviyyəsidir
    for s in sorted({r["sessiya"] for r in intr_rows}):
        v = [r["müdaxilə / 1000 hədəf"] for r in intr_rows if r["sessiya"] == s and np.isfinite(r["müdaxilə / 1000 hədəf"])]
        if v:
            hyp.append({"test": f"Kəşfiyyat: müdaxilə səhvləri / 1000 hədəf, S{s}", "n": len(v),
                        "orta": round(float(np.mean(v)), 3), "CI 2.5%": round(float(np.percentile(v, 2.5)), 3),
                        "CI 97.5%": round(float(np.percentile(v, 97.5)), 3),
                        "qeyd": "o biri düzülüşdəki yerin basılması; S0 şans səviyyəsidir; CI sütunları iştirakçılar üzrə 2.5/97.5 faizlər"})

    print("\nFərziyyələr:")
    for h in hyp:
        print("  " + "; ".join(f"{k} = {v}" for k, v in h.items()))

    def write(name, rows):
        if not rows:
            return
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(os.path.join(args.out, name), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
    write("trials.csv", trial_rows)
    write("participant_session.csv", list(ps_rows.values()))
    write("hypotheses.csv", hyp)
    write("intrusions.csv", intr_rows)
    write("excluded.csv", [{"iştirakçı": p, "sessiya": s, "uyğunsuzluq %": round(100 * r, 2)} for p, s, r in excluded])
    print(f"\nYazıldı: {os.path.relpath(args.out, ROOT)}/ (trials, participant_session, hypotheses, intrusions, excluded)")
    return hyp


if __name__ == "__main__":
    main()
