"""Çarpaz təsadüfi effektli xətti qarışıq model (REML), H1 testi üçün (beşinci rəy).

Model (token səviyyəsində, yalnız A və M sinfi bigramlar):
    log(IKI) ~ c · s   +   (1 + c + s + c:s || iştirakçı)   +   (1 + s || bigram)
    c = +½ (A) / −½ (M),  s = +½ (sessiya 5) / −½ (sessiya 0).
c:s əmsalı H1-in qarışıq model versiyasıdır: A ilə M arasındakı orta log-IKI fərqinin sessiya 0 → 5 dəyişməsi.
Bigramın təsadüfi s-meyli bigramlar arası effekt heterogenliyini modelləşdirir: nəticə konkret bigramlara yox,
bigramlar populyasiyasına ümumiləşdirilir (Judd, Westfall, Kenny 2012).

Hesablama: lme4-ün profil REML forması (Bates et al. 2015, JSS 67(1)), Λ diaqonaldır (komponentlər korrelyasiyasız,
"||"). Kiçik sıx sistem: q = 4·iştirakçı + 2·bigram. `tests/test_lmm.py` statsmodels MixedLM ilə tutuşdurur.
"""
import numpy as np
from scipy import linalg, optimize, sparse, stats

FIXED = ["kəsişmə", "sinif (A−M)", "sessiya (5−0)", "sinif × sessiya"]


def design(part, item, c, s, covars=None):
    """X (N×(4 + k)) və Z (N×q, seyrək), hər təsadüfi komponent üçün sütun blokları. covars: əlavə sabit effektlər
    (N×k; beşli rəy, 06.12.2026 — məs. əl alternasiyası); ilk 4 sütun və onların indeksləri dəyişmir."""
    part = np.asarray(part)
    item = np.asarray(item)
    c = np.asarray(c, float)
    s = np.asarray(s, float)
    N = len(c)
    X = np.column_stack([np.ones(N), c, s, c * s])
    if covars is not None:
        X = np.column_stack([X, np.asarray(covars, float).reshape(N, -1)])
    _, pi = np.unique(part, return_inverse=True)
    _, ii = np.unique(item, return_inverse=True)
    npart, nitem = pi.max() + 1, ii.max() + 1
    rows = np.arange(N)
    blocks, comp = [], []
    for j, v in enumerate([np.ones(N), c, s, c * s]):
        blocks.append(sparse.csr_matrix((v, (rows, pi)), shape=(N, npart)))
        comp += [j] * npart
    for j, v in enumerate([np.ones(N), s]):
        blocks.append(sparse.csr_matrix((v, (rows, ii)), shape=(N, nitem)))
        comp += [4 + j] * nitem
    return X, sparse.hstack(blocks).tocsc(), np.array(comp)


COMPONENTS = ["iştirakçı: kəsişmə", "iştirakçı: sinif", "iştirakçı: sessiya", "iştirakçı: sinif × sessiya",
              "bigram: kəsişmə", "bigram: sessiya"]


def fit(y, part, item, c, s, starts=2, covars=None):
    """REML (starts: neçə başlanğıc nöqtədən optimallaşdırma). Qaytarır: β, se, z, p (hər biri 4 + kovariat sayı),
    σ (qalıq), komponent SD-ləri (6), uğur bayrağı."""
    y = np.asarray(y, float)
    X, Z, comp = design(part, item, c, s, covars)
    N, p = X.shape
    ZtZ = (Z.T @ Z).toarray()
    ZtX = np.asarray(Z.T @ X)
    Zty = np.asarray(Z.T @ y).ravel()
    XtX, Xty, yty = X.T @ X, X.T @ y, float(y @ y)
    q = ZtZ.shape[0]
    eye = np.eye(q)

    def solve(theta):
        lam = theta[comp]
        A = lam[:, None] * ZtZ * lam[None, :] + eye
        L = linalg.cholesky(A, lower=True, check_finite=False)
        cu = linalg.solve_triangular(L, lam * Zty, lower=True, check_finite=False)
        RZX = linalg.solve_triangular(L, lam[:, None] * ZtX, lower=True, check_finite=False)
        M = XtX - RZX.T @ RZX
        RX = linalg.cholesky(M, lower=True, check_finite=False)
        cb = linalg.solve_triangular(RX, Xty - RZX.T @ cu, lower=True, check_finite=False)
        r2 = yty - cu @ cu - cb @ cb
        return L, RX, cb, r2, M

    def dev(theta):
        try:
            L, RX, _, r2, _ = solve(theta)
        except linalg.LinAlgError:
            # böyük θ-da M ədədi olaraq müsbət müəyyən olmaya bilər (study_design_checks, kovariatlı model);
            # əvvəllər bu halda proqram dayanırdı, uğurlu hallarda nəticə dəyişmir
            return np.inf
        if r2 <= 0:
            return np.inf
        return (2 * np.log(np.diag(L)).sum() + 2 * np.log(np.diag(RX)).sum()
                + (N - p) * (1 + np.log(2 * np.pi * r2 / (N - p))))
    best = None
    for start in (np.full(6, 0.3), np.array([1.0, 0.3, 0.3, 0.1, 0.3, 0.1]))[:starts]:
        r = optimize.minimize(dev, start, method="L-BFGS-B", bounds=[(0, None)] * 6)
        if best is None or r.fun < best.fun:
            best = r
    theta = best.x
    L, RX, cb, r2, M = solve(theta)
    beta = linalg.solve_triangular(RX.T, cb, lower=False)
    sigma2 = r2 / (N - p)
    se = np.sqrt(np.diag(sigma2 * linalg.inv(M)))
    z = beta / se
    pval = 2 * stats.norm.sf(np.abs(z))
    return {"beta": beta, "se": se, "z": z, "p": pval, "sigma": float(np.sqrt(sigma2)),
            "sd": theta * np.sqrt(sigma2), "ok": bool(best.success), "reml": float(best.fun)}
