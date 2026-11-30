#!/usr/bin/env python3
"""Bütün analizi ardıcıl işə salır; hər skriptin çıxışı results/<ad>_log.txt-yə yazılır.

İstifadə: python run_all.py            (data_prep daxil deyil; korpuslar data/-da olmalıdır)
          python run_all.py --prep     (əvvəlcə data_prep.py)
Təxmini müddət: ~2 saat 36 dəq (16 nüvədə, 24.11.2026-da ölçülüb; power_sim ~2 saat, kswap_optimal ~16, sa_model ~5, pareto ~4, sa_measured ~4 dəq).
Son addım tests/check_paper_numbers.py məqalədəki rəqəmləri yeni nəticələrlə tutuşdurur.
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = ["analysis", "kcurve", "sensitivity", "bootstrap", "measured_cost",
         "sa_measured", "sa_model", "kswap_optimal", "robustness", "pusud_original", "learning_burden", "pareto", "trigram_metrics", "dhakal_cost", "plots", "make_stimuli", "make_baseline_block", "make_keyboards",
         "make_typing_test", "power_analysis", "power_sim", "tests/test_lmm", "tests/check_paper_numbers"]


def main():
    steps = (["data_prep"] if "--prep" in sys.argv else []) + STEPS
    for name in steps:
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
