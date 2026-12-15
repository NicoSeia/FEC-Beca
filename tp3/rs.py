"""
rs.py
Modelo de referencia Reed-Solomon

Convenciones:
  - mensajes, palabras, r y e: listas de símbolos, mayor grado primero
  - posición i = coeficiente de x^i  (índice n-1-i en la lista)
  - síndromes: S[j] = r(alfa^(l0 + j)),  j = 0 .. 2t-1
  - sigma, Z0, Gamma, Psi: GFPoly
"""

from gf import GF
from gfpoly import GFPoly
from conv import poly_to_symbols


class RS:
    def __init__(self, field: GF, n: int, k: int, l0: int = 0):
        """
        Code RS(n, k) on 'field', with roots alfa^l0 .. alfa^(l0+n-k-1).
        """
        if not (0 < k < n):
            raise ValueError(f"require 0 < k < n (n={n}, k={k})")
        if n > field.orden_grupo:
            raise ValueError(f"n={n} > 2^m - 1 = {field.orden_grupo}")
        if (n - k) % 2 != 0:
            raise ValueError(f"n - k = {n - k} must to be even")

        self.field = field
        self.n = n
        self.k = k
        self.l0 = l0
        self.t = (n - k) // 2

        # g(x) = prod_{i=0}^{2t-1} (x + alfa^(l0+i))
        raices = [field.alfa(l0 + i) for i in range(n - k)]
        self.g = GFPoly.desde_raices(field, raices)

    # ------------------------------------------------------------------
    # Parte 1: codificación y síndromes
    # ------------------------------------------------------------------
    def encode(self, msg: list) -> list:
        """
        msg: k symbols -> word of n symbols
        c = msg + parity,  parity = (x^(n-k) * m(x)) mod g(x)
        """
        if not len(msg) == self.k:
            raise ValueError(f"len(msg) = {len(msg)} != k = {self.k}")
        m_shifted = GFPoly(self.field, msg).por_xk(self.n - self.k)
        parity = m_shifted % self.g
        return list(msg) + poly_to_symbols(parity, self.n - self.k)

    def syndromes(self, r: list) -> list:
        """
        r: n symbols -> [S_0, ..., S_(2t-1)],  S_j = r(alfa^(l0 + j))
        """
        if not len(r) == self.n:
            raise ValueError(f"len(r) = {len(r)} != n = {self.n}")
        r_poly = GFPoly(self.field, r)
        return [r_poly.evaluar(self.field.alfa(self.l0 + j)) for j in range(2 * self.t)]
    

    # Parte 2: ecuación clave
    def kes_bm(self, S: list):
        """
        Berlekamp-Massey
        S: [S_0 .. S_(2t-1)] -> (sigma, Z0), sigma(0) = 1,
        Z0 = sigma(X) * S(X) mod X^(2t)
        """
        F = self.field
        sigma = GFPoly(F, [1])
        L = 0
        B = GFPoly(F, [1, 0])   # B(X) = X

        for r in range(1, 2 * self.t + 1):
            d = S[r - 1]
            for i in range(1, L + 1):
                d = F.suma(d, F.producto(sigma.coef(i), S[r - 1 - i]))
            if d != 0:
                last_sigma = sigma
                sigma = sigma + B.escalado(d)
                if 2 * L < r:
                    B = last_sigma.escalado(F.inverso(d))
                    L = r - L
            B = B.por_xk(1)

        Z0 = (sigma * GFPoly.desde_ascendente(F, S)).mod_xk(2 * self.t)
        return sigma, Z0

    def erasure_poly(self, erasures) -> GFPoly:
        """Gamma(X) = prod (1 + alfa^p X)"""
        F = self.field
        gamma = GFPoly(F, [1])
        for p in erasures:
            gamma *= GFPoly.desde_ascendente(F, [1, F.alfa(p)])
        return gamma

    def kes_euclid(self, S: list, n_erasures: int = 0):
        """
        Euclidean over S (or over T = [Gamma*S] mod X^2t if there are erasures)
        It cuts off when degree(Z0) < t + eps/2  <=>  2*degree < 2t + eps
        It returns normalized (sigma, Z0) (sigma(0) = 1)
        """
        F = self.field
        t2 = 2 * self.t
        R_prev = GFPoly(F, [1] + [0] * t2)        # X^(2t)
        R = GFPoly.desde_ascendente(F, S)         # S(X) o T(X)
        s_prev = GFPoly(F, [0])
        s = GFPoly(F, [1])

        i = 0
        while 2 * R.grado() >= t2 + n_erasures:
            i += 1
            q, rem = R_prev.division_entera(R)
            s_new = s_prev + q * s
            R_prev, R = R, rem
            s_prev, s = s, s_new

        c = F.inverso(s.coef(0))
        return s.escalado(c), R.escalado(c)

    # Parte 3: Chien, Forney, decodificación
    def chien(self, sigma: GFPoly) -> list:
        """i positions in [0, n-1] where sigma(alfa^i) = 0"""
        F = self.field
        positions = []
        for i in range(self.n):
            if sigma.evaluar(F.alfa(-i)) == 0:
                positions.append(i)
        return positions

    def forney(self, Z0: GFPoly, psi: GFPoly, positions: list) -> list:
        """
        e_i = Z0(X^-1) / (X^(l0-1) * psi'(X^-1)),  X = alpha^i
        Returns the list of values (in the same order as positions),
        or None if any denominator is 0
        """
        F = self.field
        dpsi = psi.derivada()
        values = []
        for i in positions:
            xinv = F.alfa(-i)
            den = F.producto(F.alfa(i * (self.l0 - 1)), dpsi.evaluar(xinv))
            if den == 0:
                return None
            values.append(F.division(Z0.evaluar(xinv), den))
        return values

    def decode(self, r: list, erasures=()):
        """
        r: n symbols; erasures: deleted positions (grades).
        Return dict with msg, c, e, corrected, uncorrectable,
        S, sigma, Z0, positions.
        """
        F = self.field
        n, t2 = self.n, 2 * self.t
        r = list(r)
        eras = sorted(set(erasures))
        for p in eras:
            r[n - 1 - p] = 0

        res = {"msg": r[:self.k], "c": r, "e": [0] * n,
               "corrected": False, "uncorrectable": False,
               "S": None, "sigma": None, "Z0": None, "positions": []}

        if len(eras) > t2:
            res["uncorrectable"] = True
            return res
        S = self.syndromes(r)
        res["S"] = S
        if all(s == 0 for s in S):
            return res

        if eras:
            # With erasures: Euclidean
            Gamma = self.erasure_poly(eras)
            T = (Gamma * GFPoly.desde_ascendente(F, S)).mod_xk(t2).ascendente(t2)
            sigma, Z0 = self.kes_euclid(T, len(eras))
            psi = sigma * Gamma
        else:
            # Without erasures: Berlekamp-Massey
            sigma, Z0 = self.kes_bm(S)
            psi = sigma
        res["sigma"] = sigma
        res["Z0"] = Z0

        if 2 * sigma.grado() + len(eras) > t2:
            res["uncorrectable"] = True
            return res
        err_pos = self.chien(sigma)                  
        res["positions"] = err_pos
        if len(err_pos) != sigma.grado():
            res["uncorrectable"] = True
            return res
        if any(p in eras for p in err_pos):
            res["uncorrectable"] = True
            return res
        # error values
        all_pos = err_pos + eras
        values = self.forney(Z0, psi, all_pos)
        if values is None:
            res["uncorrectable"] = True
            return res
        # correction
        e = [0] * n
        for p, v in zip(all_pos, values):
            e[n - 1 - p] = v
        c = [r[i] ^ e[i] for i in range(n)]
        if self.syndromes(c) != [0] * t2:
            res["uncorrectable"] = True
            return res
        # Result
        res["c"] = c
        res["e"] = e
        res["msg"] = c[:self.k]
        res["corrected"] = any(e)
        return res  

    # Parte 4: riBM
    def kes_ribm(self, S: list):
        """
        riBM
        S: [S_0 .. S_(2t-1)] -> (lam, omega_h):
          lam     = beta * sigma            (t+1 coeff, dont normalize)
          omega_h = parte alta de lam*S     (t coeff)
        """
        F = self.field
        t = self.t
        lam = [1] + [0] * t          # lambda_i, i = 0..t
        b = [1] + [0] * t            # b_i,      i = 0..t
        delta = list(S)              # delta_hat_i, i = 0..2t-1
        theta = list(S)              # theta_hat_i, i = 0..2t-1
        k = 0
        gamma = 1

        for r in range(2 * t):
            d0 = delta[0]

            # Step riBM.1 (old values)
            lam_new = [F.suma(F.producto(gamma, lam[i]), F.producto(d0, b[i - 1] if i > 0 else 0)) for i in range(t + 1)]
            delta_new = [F.suma(F.producto(gamma, delta[i + 1] if i + 1 < 2*t else 0), F.producto(d0, theta[i])) for i in range(2 * t)]

            # Step riBM.2 (Also old values)
            if d0 != 0 and k >= 0:
                b = lam[:]
                theta = delta[1:] + [0]
                gamma = d0
                k = -k - 1
            else:
                b = [0] + b[:t]
                k = k + 1

            lam = lam_new
            delta = delta_new

        return GFPoly.desde_ascendente(F, lam), GFPoly.desde_ascendente(F, delta[:t])

    def forney_ribm(self, lam: GFPoly, omega_h: GFPoly, positions: list):
        """
        Forney with Omega^(h):
          e_i = X^-(l0 + 2t - 1) * omega_h(X^-1) / lam'(X^-1),   X = alfa^i
        return the list of values or None if any denominator is 0
        """
        F = self.field
        values = []
        dlam = lam.derivada()
        for i in positions:
            xinv = F.alfa(-i)
            num = F.producto(F.alfa(-i * (self.l0 + 2*self.t - 1)), omega_h.evaluar(xinv))
            den = dlam.evaluar(xinv)
            if den == 0:
                return None
            values.append(F.division(num, den))
        return values


# ======================================================================
# Tests
# ======================================================================
if __name__ == "__main__":
    import random
    from conv import hex_to_symbols, symbols_to_hex

    random.seed(2026)
    F4 = GF(4, 0x3)
    F8 = GF(8, 0x1D)

    resultados = {"ok": 0, "falla": 0}

    def check(nombre, obtenido, esperado):
        ok = obtenido == esperado
        resultados["ok" if ok else "falla"] += 1
        print(f"  [{'OK' if ok else 'FALLA'}]{' ' * (6 if ok else 3)}{nombre}")
        print(f"         obtenido: {obtenido}")
        if not ok:
            print(f"         esperado: {esperado}")

    # ------------------------------------------------------------------
    print("\n=== 1) Código reducido (15,9) sobre GF(2^4), l0 = 0 ===")
    rs15 = RS(F4, 15, 9, l0=0)
    check("t", rs15.t, 3)
    check("g(x) (control de la consigna)", symbols_to_hex(rs15.g.coeficientes, 4), "1AF2431")

    cw15 = rs15.encode(hex_to_symbols("0x52D09F17C", 4))
    check("encode(52D09F17C)  (Ej 2)", symbols_to_hex(cw15, 4), "52D09F17CB1E064")
    check("síndromes de la palabra = 0", rs15.syndromes(cw15), [0] * 6)

    for nombre, r, esp in [("r1", "0x52D0AF17CB1EE64", "D 4 B 7 A 6"),
                           ("r2", "0x56D09F171B1E06F", "2 9 1 7 A D"),
                           ("r3", "0x52009F97C01E0C4", "4 1 2 8 6 D")]:
        S = rs15.syndromes(hex_to_symbols(r, 4))
        check(f"síndromes {nombre} (Parte A)", symbols_to_hex(S, 4, " "), esp)

    # ------------------------------------------------------------------
    print("\n=== 2) Código de la norma (44,28) sobre GF(2^8), l0 = 0 ===")
    rs44 = RS(F8, 44, 28, l0=0)
    check("t", rs44.t, 8)
    anexo_A = [0, 120, 104, 107, 109, 102, 161, 76, 3, 91, 191, 147, 169, 182, 194, 225, 120]
    check("g(x) == Anexo A (exponentes)", [F8.log(c) for c in rs44.g.coeficientes], anexo_A)

    cw44 = rs44.encode(list(range(0x1C)))
    check("largo de la palabra", len(cw44), 44)
    check("datos intactos (sistemático)", symbols_to_hex(cw44[:28], 8), symbols_to_hex(list(range(0x1C)), 8))
    check("paridad de 00..1B  (vector de la consigna)", symbols_to_hex(cw44[28:], 8, " "),
          "E8 9B BB 6A 6F 00 3E 3E C9 7B C7 1E 8E 75 65 38")
    check("síndromes de la palabra = 0", rs44.syndromes(cw44), [0] * 16)

    ok = True
    for _ in range(200):
        msg = [random.randint(0, 255) for _ in range(28)]
        ok &= rs44.syndromes(rs44.encode(msg)) == [0] * 16
    check("200 mensajes aleatorios: síndromes = 0", ok, True)

    # Un error en posición p con valor v  ->  S_j = v * alfa^(p*(l0+j))
    ok = True
    for _ in range(200):
        msg = [random.randint(0, 255) for _ in range(28)]
        r = rs44.encode(msg)
        p, v = random.randrange(44), random.randint(1, 255)
        r[44 - 1 - p] ^= v                        # posición p = índice n-1-p
        esperado = [F8.producto(v, F8.alfa(p * j)) for j in range(16)]
        ok &= rs44.syndromes(r) == esperado
    check("200 errores simples: S_j = v * alfa^(p*j)", ok, True)

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print(f"  rs.py (parte 1): {resultados['ok']} OK   /   {resultados['falla']} FALLAS")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Partes 2 y 3: datos de la Parte A
    r1 = hex_to_symbols("0x52D0AF17CB1EE64", 4)
    r2 = hex_to_symbols("0x56D09F171B1E06F", 4)
    r3 = hex_to_symbols("0x52009F97C01E0C4", 4)
    c_ok = "52D09F17CB1E064"

    # ------------------------------------------------------------------
    print("\n=== 3) Parte 2: ecuación clave ===")
    s1, z1 = rs15.kes_bm(rs15.syndromes(r1))
    check("r1: sigma  (1 + a^4X + a^12X^2)", symbols_to_hex(s1.ascendente(), 4, " "), "1 3 F")
    check("r1: Z0     (a^13)", symbols_to_hex(z1.ascendente(), 4, " "), "D")

    s2, z2 = rs15.kes_bm(rs15.syndromes(r2))
    check("r2: sigma  (1 + aX^2 + a^4X^3)", symbols_to_hex(s2.ascendente(), 4, " "), "1 0 2 3")
    check("r2: Z0     (a + a^14X + a^8X^2)", symbols_to_hex(z2.ascendente(), 4, " "), "2 9 5")

    G3 = rs15.erasure_poly([5, 12])
    check("r3: Gamma  (1 + a^14X + a^2X^2)", symbols_to_hex(G3.ascendente(), 4, " "), "1 9 4")
    S3 = rs15.syndromes(r3)
    T3 = (G3 * GFPoly.desde_ascendente(F4, S3)).mod_xk(6).ascendente(6)
    check("r3: T (síndrome modificado)", symbols_to_hex(T3, 4, " "), "4 3 8 D A 8")
    s3, z3 = rs15.kes_euclid(T3, n_erasures=2)
    check("r3: sigma  (1 + a^10X + a^9X^2)", symbols_to_hex(s3.ascendente(), 4, " "), "1 7 A")
    check("r3: Z0     (a^2 + a^6X + a^12X^2 + a^13X^3)", symbols_to_hex(z3.ascendente(), 4, " "), "4 C F D")

    # ------------------------------------------------------------------
    print("\n=== 4) Parte 3: Chien, Forney, decode ===")
    check("r1: Chien", rs15.chien(s1), [2, 10])
    check("r2: Chien", rs15.chien(s2), [0, 6, 13])
    check("r3: Chien (errores)", rs15.chien(s3), [1, 8])
    check("r1: Forney", symbols_to_hex(rs15.forney(z1, s1, [2, 10]), 4, " "), "E 3")
    check("r2: Forney", symbols_to_hex(rs15.forney(z2, s2, [0, 6, 13]), 4, " "), "B D 4")
    check("r3: Forney (errores y borrados)",
          symbols_to_hex(rs15.forney(z3, s3 * G3, [1, 5, 8, 12]), 4, " "), "A B 8 D")

    for nombre, r, eras in [("r1", r1, ()), ("r2", r2, ()), ("r3", r3, (5, 12))]:
        d = rs15.decode(r, erasures=eras)
        check(f"decode {nombre}: palabra", symbols_to_hex(d["c"], 4), c_ok)
        check(f"decode {nombre}: mensaje / corregido / no_corregible",
              (symbols_to_hex(d["msg"], 4), d["corrected"], d["uncorrectable"]),
              ("52D09F17C", True, False))

    d = rs15.decode(hex_to_symbols(c_ok, 4))
    check("decode de una palabra sin errores", (d["corrected"], d["uncorrectable"]), (False, False))

    # ------------------------------------------------------------------
    print("\n=== 5) Barridos de decodificación en el (44,28) ===")

    def palabra_aleatoria():
        return rs44.encode([random.randint(0, 255) for _ in range(28)])

    def con_errores(c, posiciones):
        r = list(c)
        for p in posiciones:
            r[44 - 1 - p] ^= random.randint(1, 255)
        return r

    ok = True
    for _ in range(300):
        c = palabra_aleatoria()
        nu = random.randint(1, 8)
        d = rs44.decode(con_errores(c, random.sample(range(44), nu)))
        ok &= d["c"] == c and d["corrected"] and not d["uncorrectable"]
    check("300 palabras con 1..8 errores: todas corregidas", ok, True)

    ok = True
    for _ in range(300):
        c = palabra_aleatoria()
        eps = random.randint(1, 16)
        nu = random.randint(0, (16 - eps) // 2)
        pos = random.sample(range(44), nu + eps)
        eras, errs = pos[:eps], pos[eps:]
        r = con_errores(c, errs)
        for p in eras:
            r[44 - 1 - p] = 0                         # borrado: símbolo en 0
        d = rs44.decode(r, erasures=eras)
        ok &= d["c"] == c and not d["uncorrectable"]
    check("300 palabras con borrados + errores (2v + e <= 16): todas corregidas", ok, True)

    detectados = mal_decodificados = 0
    ok = True
    for _ in range(300):
        c = palabra_aleatoria()
        d = rs44.decode(con_errores(c, random.sample(range(44), random.randint(9, 12))))
        if d["uncorrectable"]:
            detectados += 1
        else:
            mal_decodificados += 1
            ok &= rs44.syndromes(d["c"]) == [0] * 16   # al menos es una palabra válida
    print(f"    9..12 errores: {detectados} detectados como no corregibles, "
          f"{mal_decodificados} decodificados a otra palabra")
    check("si no marca fallo, la salida es una palabra de código", ok, True)

    # ------------------------------------------------------------------
    print("\n=== 6) Parte 4: riBM ===")
    S1 = rs15.syndromes(r1)
    lam1, omh1 = rs15.kes_ribm(S1)
    check("r1: lambda riBM (t+1 coef.)", symbols_to_hex(lam1.ascendente(4), 4, " "), "6 A 4 0")
    check("r1: omega_h riBM (t coef.)", symbols_to_hex(omh1.ascendente(3), 4, " "), "7 B 0")
    check("r1: lambda / lambda_0 == sigma de BM",
          symbols_to_hex(lam1.escalado(F4.inverso(lam1.coef(0))).ascendente(), 4, " "), "1 3 F")
    check("r1: Chien sobre lambda riBM", rs15.chien(lam1), [2, 10])
    check("r1: Forney riBM", symbols_to_hex(rs15.forney_ribm(lam1, omh1, [2, 10]), 4, " "), "E 3")

    S2 = rs15.syndromes(r2)
    lam2, omh2 = rs15.kes_ribm(S2)
    check("r2: lambda riBM (t+1 coef.)", symbols_to_hex(lam2.ascendente(4), 4, " "), "D 0 9 4")
    check("r2: omega_h riBM (t coef.)", symbols_to_hex(omh2.ascendente(3), 4, " "), "A 1 1")
    check("r2: lambda / lambda_0 == sigma de BM",
          symbols_to_hex(lam2.escalado(F4.inverso(lam2.coef(0))).ascendente(), 4, " "), "1 0 2 3")
    check("r2: Forney riBM", symbols_to_hex(rs15.forney_ribm(lam2, omh2, [0, 6, 13]), 4, " "), "B D 4")

    ok_lam = ok_pos = ok_val = ok_grado = True
    for _ in range(300):
        c = palabra_aleatoria()
        P_err = random.sample(range(44), random.randint(1, 8))
        S = rs44.syndromes(con_errores(c, P_err))
        lam, omh = rs44.kes_ribm(S)
        sigma, Z0 = rs44.kes_bm(S)
        ok_grado &= lam.grado() <= 8 and omh.grado() < 8
        ok_lam &= lam.escalado(F8.inverso(lam.coef(0))) == sigma
        pos = rs44.chien(lam)
        ok_pos &= sorted(pos) == sorted(P_err)
        ok_val &= rs44.forney_ribm(lam, omh, pos) == rs44.forney(Z0, sigma, pos)
    check("(44,28) 300 casos: grado(lambda) <= t y grado(omega_h) < t", ok_grado, True)
    check("(44,28) 300 casos: lambda riBM normalizado == sigma de BM", ok_lam, True)
    check("(44,28) 300 casos: Chien(lambda) == posiciones inyectadas", ok_pos, True)
    check("(44,28) 300 casos: Forney riBM == Forney BM", ok_val, True)