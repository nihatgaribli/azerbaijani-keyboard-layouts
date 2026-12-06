#!/usr/bin/env python3
"""analyze_study.py-nin yoxlanması süni məlumatla (tests/simulate_study.py).

1) SFB effekti var (0.35): H1 (A/M) və H1b (B/M) gözlənilən istiqamətdə və p < 0.05;
   H2 WPM meyli > 0 və p < 0.05; səhv düzülüşlü sessiya xaric edilir.
2) SFB effekti yoxdur (0): H1 və H1b p > 0.05 (A/M müqayisəsi tanışsızlıqdan təsirlənməməlidir).
   Ssenari 1-də həmçinin: gatekeeping (H1 → H1b), kovariatlı H1, müdaxilə səhvlərinin sayılması.
3) Ölçü funksiyaları: Levenshtein, WPM, səhvsiz söz IKI-ləri (əl ilə hesablanmış nümunə).
İstifadə: python tests/test_analyze_study.py
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))   # run_all.py -P ilə işlədir: simulate_study buradan import olunur
import analyze_study as A  # noqa: E402


def run(tmp, sfb, seed):
    data, out = os.path.join(tmp, f"d{sfb}"), os.path.join(tmp, f"o{sfb}")
    subprocess.run([sys.executable, "-X", "utf8", "-P", os.path.join(ROOT, "tests", "simulate_study.py"), data,
                    "--sfb", str(sfb), "--seed", str(seed), "--bad", "P99"], check=True, stdout=subprocess.DEVNULL)
    sys.argv = ["analyze_study.py", "--stage", "yekun", "--data", data, "--out", out]
    hyp = A.main()
    excl = open(os.path.join(out, "excluded.csv"), encoding="utf-8-sig").read()
    import csv
    intr = list(csv.DictReader(open(os.path.join(out, "intrusions.csv"), encoding="utf-8-sig")))
    # əsas testlər: "H1: …A/IKI_M…", "H1b: …B/IKI_M…", "H2: WPM meyli…"
    pick = {"H1": "Δlog(IKI_A/IKI_M)", "H1lmm": "H1 (əsas)", "H1blmm": "H1b (əsas)", "H1b": "Δlog(IKI_B/IKI_M)", "H2": "WPM meyli",
            "H1cov": "kovariatlar"}
    return {k: next(h for h in hyp if s in h["test"]) for k, s in pick.items()}, excl, intr


def unit_tests():
    assert A.levenshtein("salam", "slam") == 1 and A.levenshtein("ab", "ba") == 2
    tr = {"presented": "ab cd", "transcribed": "ab cd",
          "events": [[0, "a", "KeyA"], [100, "b", "KeyB"], [200, " ", "Space"], [300, "c", "KeyC"],
                     [350, "x", "KeyX"], [400, "Backspace", "Backspace"], [450, "d", "KeyD"], [600, "Enter", "Enter"]]}
    m = A.trial_measures(tr)
    # WPM: (5−1) simvol / 0.45 s × 60 / 5; TER: MSD 0, IF 1, C 5 → 1/6
    assert abs(m["wpm"] - (4 / 0.45) * 12) < 1e-9 and abs(m["ter"] - 1 / 6) < 1e-12, m
    ik = A.clean_word_ikis(tr)
    assert ik == [("ab", 100)], ik          # "cd" sözündə Backspace olub → atılır
    # Ardıcıl dizayn: Lan–DeMets O'Brien–Fleming, t = 25/40 → |z| ≈ 2,479 və 2,004 (iki tərəfli α = 0,05)
    zb, pb, spend = A.obf_bounds([25 / 40, 1.0])
    assert abs(zb[0] - 2.479) < 2e-3 and abs(zb[1] - 2.004) < 2e-3 and abs(spend[1] - 0.05) < 1e-9, (zb, spend)
    assert A.seq_p_bound("yekun", 25) == 0.05 and abs(A.seq_p_bound("yekun", 40) - pb[1]) < 1e-6
    # işə götürmə 40-dan tez bitəndə: aralıq sərhədi (2,479) saxlanılır, yekun hədd ümumi α = 0,05 verir
    from scipy.stats import multivariate_normal, norm
    for n in (30, 32, 36):
        c = norm.ppf(1 - A.seq_p_bound("yekun", n) / 2)
        r = (25 / n) ** 0.5
        mv = multivariate_normal(mean=[0, 0], cov=[[1, r], [r, 1]])
        box = mv.cdf([zb[0], c]) - mv.cdf([-zb[0], c]) - mv.cdf([zb[0], -c]) + mv.cdf([-zb[0], -c])
        assert abs((1 - box) - 0.05) < 1e-4, (n, 1 - box)
    assert A.seq_p_bound("yekun", 32) > A.seq_p_bound("yekun", 40)   # az iştirakçı → yekunda bir az yumşaq hədd
    # Üç ssenari (SESOI = −0,05; n = 40)
    assert A.classify(-0.08, 0.02, 0.001, 40, 0.045) == "dəstəklənir"
    assert A.classify(-0.03, 0.03, 0.32, 40, 0.045) == "qeyri-müəyyən"          # CI həm 0-ı, həm −0,05-i əhatə edir
    assert A.classify(0.00, 0.02, 0.99, 40, 0.045) == "maraq doğuran effekt yoxdur"   # 90% CI aşağı ≈ −0,034 > −0,05
    print("Vahid testləri: OK")


def main():
    unit_tests()
    with tempfile.TemporaryDirectory() as tmp:
        print("\n=== Ssenari 1: SFB effekti 0.35 ===")
        h, excl, intr = run(tmp, 0.35, 1)
        assert "P99" in excl, "səhv düzülüşlü sessiya xaric edilməli idi"
        # gatekeeping: H1 dəstəklənib → H1b təsdiqedici qiymətləndirilir
        assert h["H1lmm"]["qərar"] == "dəstəklənir" and h["H1blmm"]["qərar"] == "dəstəklənir", (h["H1lmm"], h["H1blmm"])
        # kovariatlı model mövcuddur və SFB effekti (alternasiya effekti yoxdur) qalır
        assert h["H1cov"]["istiqamət uyğundur"] and h["H1cov"]["p (iki tərəfli)"] < 0.05, h["H1cov"]
        # müdaxilə səhvləri: S0-da 0, S1-də simulyasiya ehtimalına yaxın (6%, səhv hərfi olan sözlər də daxil)
        from simulate_study import INTR_P, INTR_P6
        rate = {s: [float(r["müdaxilə / 1000 hədəf"]) for r in intr if r["sessiya"] == str(s)] for s in range(7)}
        m = {s: sum(v) / len(v) for s, v in rate.items()}
        print("  müdaxilə / 1000 hədəf: " + ", ".join(f"S{s} {m[s]:.1f}" for s in range(7)))
        assert m[0] == 0, m
        assert abs(m[1] - 1000 * INTR_P) < 15 and m[5] < m[1] and abs(m[6] - 1000 * INTR_P6) < 10, m
        assert h["H1"]["istiqamət uyğundur"] and h["H1"]["p (iki tərəfli)"] < 0.05, h["H1"]
        assert h["H1b"]["istiqamət uyğundur"] and h["H1b"]["p (iki tərəfli)"] < 0.05, h["H1b"]
        assert h["H1lmm"]["istiqamət uyğundur"] and h["H1lmm"]["p (iki tərəfli)"] < 0.05, h["H1lmm"]
        assert h["H1blmm"]["istiqamət uyğundur"] and h["H1blmm"]["p (iki tərəfli)"] < 0.05, h["H1blmm"]
        assert h["H2"]["istiqamət uyğundur"] and h["H2"]["p (iki tərəfli)"] < 0.05, h["H2"]
        # Sıfır ssenarisi: tək seed-də p < 0.05 təsadüfən 5% ehtimalla olur (yoxlanılıb: 20 seed-də
        # A/M 1/20, B/M 2/20). Ona görə 10 seed üzrə effektlərin ortası sıfırdan fərqlənməməlidir.
        print("\n=== Ssenari 2: SFB effekti 0 (10 seed) ===")
        import contextlib
        import io

        class Sink(io.StringIO):
            def reconfigure(self, **_):
                pass
        eff = {"H1": [], "H1lmm": [], "H1b": [], "H1blmm": []}
        for seed in range(2, 12):
            with contextlib.redirect_stdout(Sink()):
                h0, _, _ = run(os.path.join(tmp, f"n{seed}"), 0.0, seed)
            for k in eff:
                eff[k].append(h0[k]["orta"])
        for k, v in eff.items():
            m, se = sum(v) / len(v), (sum((x - sum(v) / len(v)) ** 2 for x in v) / (len(v) - 1)) ** 0.5 / len(v) ** 0.5
            print(f"  {k}: orta effekt {m:+.4f}, SE {se:.4f}")
            assert abs(m) < 3 * se + 1e-9, (k, m, se)
    print("\nBÜTÜN TESTLƏR KEÇDİ")


if __name__ == "__main__":
    main()
