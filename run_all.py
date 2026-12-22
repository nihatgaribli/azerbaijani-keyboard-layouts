#!/usr/bin/env python3
"""Bütün analizi ardıcıl işə salır; hər skriptin çıxışı results/<ad>_log.txt-yə yazılır.

İstifadə: python run_all.py            (data_prep daxil deyil; korpuslar data/-da olmalıdır)
          python run_all.py --prep     (əvvəlcə data_prep.py)
          python run_all.py --from X   (X addımından davam et, məs. power_sim)
Təxmini müddət: ~5 saat (16 nüvədə, 06.12.2026-da ölçülüb; power_sim ~2 saat 43 dəq, study_design_checks ~1 saat 56 dəq, kswap_optimal ~11, sa_model ~4,5, sa_measured ~3,4, pareto ~3,2 dəq).
Son addım tests/check_paper_numbers.py məqalədəki rəqəmləri yeni nəticələrlə tutuşdurur.
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = ["analysis", "kcurve", "sensitivity", "bootstrap", "measured_cost",
         "sa_measured", "sa_model", "kswap_optimal", "robustness", "pusud_original", "learning_burden", "pareto", "trigram_metrics", "dhakal_cost", "reviewer_checks", "revision_checks", "plots", "make_stimuli", "make_baseline_block", "stimuli_attribution", "make_keyboards",
         "make_typing_test", "power_analysis", "power_sim", "study_design_checks", "tests/test_lmm", "tests/test_analyze_study", "paper/ijie/build_ijie",
         "tests/check_paper_numbers"]
# İşeri & Ekşioğlu (2015) cədvəllərini (data/iseri2015_*.txt; repoda paylanmır, README) tələb edən addımlar.
# Fayllar yoxdursa ötürülür və repodakı hazır nəticələri qalır.
NEEDS_ISERI = {"measured_cost", "sa_measured", "kswap_optimal", "robustness", "pusud_original", "learning_burden", "pareto",
               "dhakal_cost", "reviewer_checks", "revision_checks", "power_sim", "study_design_checks",
               "tests/test_analyze_study"}
ISERI_FILES = ["iseri2015_table6_lower.txt", "iseri2015_table3.txt"]


def software_versions():
    """Məqalədəki proqram versiyaları (PLOS ONE statistik hesabat tələbi) → results/software_versions.csv."""
    import csv
    import importlib.metadata as md
    import platform
    rows = [("Python", platform.python_version())]
    for pkg in ("numpy", "scipy", "matplotlib", "openpyxl", "pyarrow", "statsmodels"):
        try:
            rows.append((pkg, md.version(pkg)))
        except md.PackageNotFoundError:
            rows.append((pkg, "yoxdur"))
    with open(os.path.join(ROOT, "results", "software_versions.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paket", "versiya"])
        w.writerows(rows)


def main():
    software_versions()
    steps = (["data_prep"] if "--prep" in sys.argv else []) + STEPS
    if "--from" in sys.argv:   # yarımçıq qalmış işləməni davam etdirmək üçün: python run_all.py --from power_sim
        start = sys.argv[sys.argv.index("--from") + 1]
        steps = steps[steps.index(start):]
    missing = [f for f in ISERI_FILES if not os.path.exists(os.path.join(ROOT, "data", f))]
    if missing:
        print(f"data/ qovluğunda yoxdur: {', '.join(missing)}. Cost B tələb edən addımlar ötürülür "
              "(README, \"İşeri–Ekşioğlu files\").", flush=True)
    for name in steps:
        if missing and name in NEEDS_ISERI:
            print(f"{os.path.basename(name):18} ÖTÜRÜLDÜ", flush=True)
            continue
        t = time.time()
        log = os.path.join(ROOT, "results", f"{os.path.basename(name)}_log.txt")
        with open(log, "w", encoding="utf-8") as f:
            r = subprocess.run([sys.executable, "-X", "utf8", "-P", os.path.join(ROOT, f"{name}.py")],
                               cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        print(f"{os.path.basename(name):18} {'OK' if r.returncode == 0 else 'XƏTA'}  {time.time() - t:6.1f} s", flush=True)
        if r.returncode != 0:
            sys.exit(f"{name}.py uğursuz oldu, bax: {log}")


if __name__ == "__main__":
    main()
