"""
anexoB.py
Ej 4: verificación del Anexo B de ISO/IEC 18004 (método PGZ) con el modelo.
Ejemplo del anexo: versión 1-M, RS(26,16), 8 síndromes (p = 2), hasta 4 errores.
"""

import random

from gf import GF
from gfpoly import GFPoly
from gfmatrix import resolver
from rs import RS


def locator_annex(F: GF, S: list, nu: int):
    """
    Step (ii) nu order: para i = 0..nu-1,
        S_i*s_nu + S_(i+1)*s_(nu-1) + ... + S_(i+nu-1)*s_1 = S_(i+nu)
    Return [s_1, ..., s_nu], or None if the matrix is singular
    """
    A = [[S[i + j] for j in range(nu)] for i in range(nu)]
    b = [S[i + nu] for i in range(nu)]
    x = resolver(F, A, b)
    if x is None:
        return None
    return list(reversed(x))


def pgz_locator(F: GF, S: list, nu_max: int) -> list:
    """
    PGZ with order reduction: test nu = nu_max, nu_max-1, ..., 1
    and return the first [s_1..s_nu] with an invertible matrix ([] if none).
    """
    for nu in range(nu_max, 0, -1):
        sig = locator_annex(F, S, nu)
        if sig is not None:
            return sig 
    return []


def annex_sigma_poly(F: GF, sig: list) -> GFPoly:
    """
    sigma_A(x) = x^nu + s_1 x^(nu-1) + ... + s_nu
    """
    return GFPoly(F, [1] + sig)


def positions_annex(F: GF, sigA: GFPoly, n: int) -> list:
    """Positions j in [0, n-1] with sigma_A(alfa^j) = 0  (roots in alfa^j, NOT in alfa^-j)."""
    return [j for j in range(n) if sigA.evaluar((F.alfa(j))) == 0]


def values_annex_original(F: GF, S: list, pos: list):
    """
    Step (iii) AS STATED IN THE STANDARD:
        row m (m = 1..nu):  sum_k Y_k * alfa^(m * j_k) = S_(m-1)
    """
    nu = len(pos)
    A = [[F.alfa(m * j) for j in pos] for m in range(1, nu + 1)]
    b = S[:nu]
    return resolver(F, A, b)


def values_corrected(F: GF, S: list, pos: list):
    """
    Step (iii) CORRECTED, coherent with S_i = R(alfa^i):
        row i (i = 0..nu-1):  sum_k Y_k * alfa^(i * j_k) = S_i
    """
    nu = len(pos)
    A = [[F.alfa(i * j) for j in pos] for i in range(nu)]
    b = S[:nu]
    return resolver(F, A, b)

# ======================================================================
if __name__ == "__main__":
    random.seed(2026)
    F8 = GF(8, 0x1D)
    rs = RS(F8, 26, 16, l0=0)        # versión 1-M del Anexo B: (c, k) = (26, 16)
    N_SYN = 8                        # c - k - p = 26 - 16 - 2
    NU_MAX = 4                       # el Anexo B supone 4 errores
    resultados = {"ok": 0, "falla": 0}

    def check(nombre, obtenido, esperado):
        ok = obtenido == esperado
        resultados["ok" if ok else "falla"] += 1
        print(f"  [{'OK' if ok else 'FALLA'}]{' ' * (6 if ok else 3)}{nombre}")
        print(f"         obtenido: {obtenido}")
        if not ok:
            print(f"         esperado: {esperado}")

    def inyectar(c, pos, Y):
        r = list(c)
        for p, y in zip(pos, Y):
            r[rs.n - 1 - p] ^= y
        return r

    # ------------------------------------------------------------------
    print("\n=== 1) Ejemplo fijo: 4 errores en posiciones 2, 7, 15, 23 ===")
    c = rs.encode(list(range(16)))
    pos, Y = [2, 7, 15, 23], [0x11, 0x22, 0x33, 0x44]
    S = rs.syndromes(inyectar(c, pos, Y))[:N_SYN]
    sig = pgz_locator(F8, S, NU_MAX)
    pa = positions_annex(F8, annex_sigma_poly(F8, sig), rs.n)
    check("(ii) posiciones con sigma_A(alfa^j) = 0", pa, pos)
    vo = values_annex_original(F8, S, pa)
    vc = values_corrected(F8, S, pa)
    print(f"    valores verdaderos       : {[f'{y:02X}' for y in Y]}")
    print(f"    (iii) Anexo B tal cual   : {[f'{v:02X}' for v in vo]}")
    print(f"    (iii) Anexo B corregido  : {[f'{v:02X}' for v in vc]}")
    check("(iii) corregido == valores verdaderos", vc, Y)
    check("(iii) original == verdadero * alfa^(-j)  (le falta el factor X)",
          vo, [F8.producto(y, F8.alfa(-p)) for p, y in zip(pos, Y)])

    # ------------------------------------------------------------------
    print("\n=== 2) Matriz 4x4 singular con menos de 4 errores ===")
    r2 = inyectar(c, [3, 9], [0x5A, 0x5A])
    S2 = rs.syndromes(r2)[:N_SYN]
    check("orden 4 (como el Anexo B): singular -> None", locator_annex(F8, S2, 4), None)
    check("orden 3: singular -> None", locator_annex(F8, S2, 3), None)
    sig2 = locator_annex(F8, S2, 2)
    check("orden 2: tiene solución", sig2 is not None, True)
    check("posiciones con orden 2", positions_annex(F8, annex_sigma_poly(F8, sig2), rs.n), [3, 9])

    # ------------------------------------------------------------------
    print("\n=== 3) Barrido: 300 palabras con 1..4 errores ===")
    ok_pos = ok_rec = ok_cor = ok_ori = ok_for = True
    distintos = 0
    for _ in range(300):
        c = rs.encode([random.randrange(256) for _ in range(16)])
        nu = random.randint(1, 4)
        pos = sorted(random.sample(range(rs.n), nu))
        Y = [random.randint(1, 255) for _ in pos]
        S = rs.syndromes(inyectar(c, pos, Y))[:N_SYN]

        sig = pgz_locator(F8, S, NU_MAX)
        pa = positions_annex(F8, annex_sigma_poly(F8, sig), rs.n)
        ok_pos &= pa == pos

        # sigma_A(x) del Anexo es el recíproco de Lambda(X) = 1 + s1 X + ... + s_nu X^nu
        lam = GFPoly.desde_ascendente(F8, [1] + sig)
        ok_rec &= rs.chien(lam) == pos

        vo = values_annex_original(F8, S, pa)
        vc = values_corrected(F8, S, pa)
        ok_cor &= vc == Y
        ok_ori &= vo == [F8.producto(y, F8.alfa(-p)) for p, y in zip(pos, Y)]
        distintos += vo != Y

        Z0 = (lam * GFPoly.desde_ascendente(F8, S)).mod_xk(N_SYN)
        ok_for &= rs.forney(Z0, lam, pa) == vc

    check("posiciones del Anexo (raíces en alfa^j) == inyectadas", ok_pos, True)
    check("Chien sobre el recíproco (raíces en alfa^-j) == inyectadas", ok_rec, True)
    check("valores con (iii) corregido == inyectados", ok_cor, True)
    check("valores con (iii) original == inyectados * alfa^(-j)", ok_ori, True)
    check("Forney (l0 = 0) == (iii) corregido", ok_for, True)
    print(f"    (iii) original dio valores incorrectos en {distintos}/300 casos "
          f"(solo acierta si todos los errores están en la posición 0)")

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print(f"  ej4_anexoB.py: {resultados['ok']} OK   /   {resultados['falla']} FALLAS")
    print("=" * 60)