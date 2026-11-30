"""lmm.fit-i statsmodels MixedLM (REML, çarpaz komponentlər vc_formula ilə, tək qrup) ilə tutuşdurur.

İşə salmaq: python -X utf8 tests/test_lmm.py   (statsmodels lazımdır)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lmm  # noqa: E402


def simulate(seed, npart=12, nitem=30, per=6):
    rng = np.random.default_rng(seed)
    sd_p = [0.20, 0.06, 0.08, 0.05]
    sd_i = [0.15, 0.07]
    up = rng.normal(0, sd_p, size=(npart, 4))
    ui = rng.normal(0, sd_i, size=(nitem, 2))
    icls = rng.choice([-0.5, 0.5], size=nitem, p=[0.7, 0.3])
    rows = []
    for pi in range(npart):
        for s in (-0.5, 0.5):
            for ii in range(nitem):
                for _ in range(rng.integers(1, per + 1)):
                    c = icls[ii]
                    mu = (5.2 + 0.1 * c + 0.05 * s - 0.08 * c * s + up[pi, 0] + up[pi, 1] * c + up[pi, 2] * s
                          + up[pi, 3] * c * s + ui[ii, 0] + ui[ii, 1] * s)
                    rows.append((pi, ii, c, s, mu + rng.normal(0, 0.3)))
    return np.array(rows)


def main():
    import pandas as pd
    import statsmodels.formula.api as smf
    worst = 0.0
    for seed in range(3):
        d = simulate(seed)
        r = lmm.fit(d[:, 4], d[:, 0], d[:, 1], d[:, 2], d[:, 3])
        df = pd.DataFrame(d, columns=["p", "i", "c", "s", "y"])
        df["g"] = 1
        vc = {"p0": "0 + C(p)", "pc": "0 + C(p):c", "ps": "0 + C(p):s", "pcs": "0 + C(p):c:s",
              "i0": "0 + C(i)", "is": "0 + C(i):s"}
        m = smf.mixedlm("y ~ c * s", df, groups="g", re_formula="0", vc_formula=vc).fit(reml=True, method=["powell", "lbfgs"], maxiter=5000)
        b_sm = m.fe_params[["Intercept", "c", "s", "c:s"]].to_numpy()
        se_sm = m.bse_fe[["Intercept", "c", "s", "c:s"]].to_numpy()
        sd_sm = np.sqrt(m.vcomp[[list(m.model.exog_vc.names).index(k) for k in ("p0", "pc", "ps", "pcs", "i0", "is")]])
        db = np.abs(r["beta"] - b_sm).max()
        dse = np.abs(r["se"] / se_sm - 1).max()
        dsd = np.abs(r["sd"] - sd_sm).max()
        dll = abs(-r["reml"] / 2 - m.llf)
        assert m.converged, seed
        # se: sərhədə yaxın (≈ 0) komponentdə REML səthi düzdür, iki optimizator 1–2% fərqli nöqtədə dayana bilər
        assert db < 1e-4 and dse < 2e-2 and dsd < 2e-3 and dll < 1e-3, (seed, db, dse, dsd, dll)
        worst = max(worst, dse)
        print(f"seed {seed}: N = {len(d)}; max|Δβ| = {db:.2e}, max|se nisbəti − 1| = {dse:.2e}, max|ΔSD| = {dsd:.2e}, |Δ logL| = {dll:.2e}; "
              f"c:s = {r['beta'][3]:.4f} (statsmodels {b_sm[3]:.4f})")
    print(f"OK: lmm.fit statsmodels ilə uyğundur (ən böyük se fərqi {worst:.1%})")


if __name__ == "__main__":
    main()
