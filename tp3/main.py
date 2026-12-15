"""
main_pruebas.py
Pruebas de gf.py, gfpoly.py y gfmatrix.py con los valores del TP3.
Fundación Fulgor - Curso de FEC 2026

Correr:  python main_pruebas.py
"""

import random

from gf import GF
from gfpoly import GFPoly
from gfmatrix import vector_matriz, resolver

# Poné True cuando ya hayas hecho el Ej 2 a mano y quieras ver la palabra
MOSTRAR_RESULTADOS_EJ2 = False

random.seed(2026)

# ----------------------------------------------------------------------
# Campos del TP3
# ----------------------------------------------------------------------
F8 = GF(8, 0x1D)   # GF(2^8), p(x) = x^8 + x^4 + x^3 + x^2 + 1   (norma QR)
F4 = GF(4, 0x3)    # GF(2^4), p(x) = x^4 + x + 1                 (código reducido)
F2 = GF(1, 0x1)    # GF(2), para las matrices binarias

# ----------------------------------------------------------------------
# Contador de pruebas
# ----------------------------------------------------------------------
resultados = {"ok": 0, "falla": 0}


def chequear(nombre: str, condicion: bool, detalle: str = "") -> None:
    if condicion:
        resultados["ok"] += 1
        print(f"  [OK]    {nombre}")
    else:
        resultados["falla"] += 1
        print(f"  [FALLA] {nombre}  {detalle}")


def hex_simbolos(F: GF, texto: str) -> list:
    """'0x52D0...' o 'E8 9B ...' -> lista de símbolos (primer símbolo = mayor grado)."""
    t = texto.replace("0x", "").replace(" ", "")
    ancho = F.m // 4                       # dígitos hex por símbolo
    return [int(t[i:i + ancho], 16) for i in range(0, len(t), ancho)]


def generador(F: GF, n_raices: int, l0: int = 0) -> GFPoly:
    """g(x) = prod_{i=0}^{n_raices-1} (x + alfa^(l0+i))."""
    return GFPoly.desde_raices(F, [F.alfa(l0 + i) for i in range(n_raices)])


# ======================================================================
print("\n=== 1. gf.py: cuerpos del TP (Ej 5) ===")
# ======================================================================
for F, nombre, N in [(F8, "GF(2^8) 0x1D", 255), (F4, "GF(2^4) 0x3", 15)]:
    chequear(f"{nombre}: ord(alfa) = {N}", F.orden(F.alfa(1)) == N,
             f"dio {F.orden(F.alfa(1))}")
    chequear(f"{nombre}: log(alfa(i)) == i para todo i",
             all(F.log(F.alfa(i)) == i for i in range(N)))
    chequear(f"{nombre}: tablas == producto original",
             all(F.alfa(i + 1) == F.producto(F.alfa(i), F.alfa(1)) for i in range(N)))
    chequear(f"{nombre}: alfa(-i) * alfa(i) == 1",
             all(F.producto(F.alfa(-i), F.alfa(i)) == 1 for i in range(N)))
    chequear(f"{nombre}: inverso == alfa(-log)",
             all(F.inverso(a) == F.alfa(-F.log(a)) for a in range(1, N + 1)))

# Orden por fuerza bruta (independiente de log/gcd)
a, k = F8.alfa(1), 1
while a != 1:
    a, k = F8.producto(a, F8.alfa(1)), k + 1
chequear("GF(2^8): ord(alfa) por fuerza bruta = 255", k == 255, f"dio {k}")

# Divisores maximales de 255 = 3*5*17
chequear("GF(2^8): alfa^85, alfa^51, alfa^15 != 1",
         all(F8.alfa(e) != 1 for e in (85, 51, 15)))

try:
    GF(8, 0x1B)
    chequear("0x1B (AES) rechazado por no primitivo", False, "no lanzó error")
except ValueError:
    chequear("0x1B (AES) rechazado por no primitivo", True)

# ======================================================================
print("\n=== 2. gf.py: matriz de multiplicación por constante (Ej 5) ===")
# ======================================================================
chequear("a_bits / desde_bits ida y vuelta (GF(2^8))",
         all(F8.desde_bits(F8.a_bits(a)) == a for a in range(256)))
chequear("M_1 = identidad",
         F8.matriz_mult_const(1) == [[1 if i == j else 0 for j in range(8)] for i in range(8)])
chequear("M_0 = nula", F8.matriz_mult_const(0) == [[0] * 8 for _ in range(8)])

# Exhaustivo: para todo c y todo a, bits(a) * M_c == bits(c*a)
ok_exh = True
for c in range(256):
    M = F8.matriz_mult_const(c)
    for a in range(256):
        if vector_matriz(F2, F8.a_bits(a), M) != F8.a_bits(F8.producto(c, a)):
            ok_exh = False
            break
    if not ok_exh:
        print(f"    primer fallo: c = {c:02X}, a = {a:02X}")
        break
chequear("bits(a) * M_c == bits(c*a)  (256 x 256 casos)", ok_exh)

M2 = F8.matriz_mult_const(0x02)
xor_alfa = sum(max(sum(col) - 1, 0) for col in zip(*M2))
print(f"    info: multiplicar por alfa (0x02) cuesta {xor_alfa} XOR de 2 entradas")

# ======================================================================
print("\n=== 3. gfpoly.py: helpers nuevos ===")
# ======================================================================
p = GFPoly(F8, [0x12, 0x00, 0x34, 0x56])          # 12x^3 + 34x + 56
chequear("coef(i) por grado",
         [p.coef(i) for i in range(-1, 6)] == [0, 0x56, 0x34, 0x00, 0x12, 0, 0])
chequear("ascendente() / desde_ascendente() ida y vuelta",
         GFPoly.desde_ascendente(F8, p.ascendente()) == p)
chequear("ascendente(9) completa con ceros",
         p.ascendente(9) == [0x56, 0x34, 0x00, 0x12, 0, 0, 0, 0, 0])
chequear("ascendente(n) del polinomio nulo",
         GFPoly(F8, [0]).ascendente(4) == [0, 0, 0, 0])
try:
    p.ascendente(3)
    chequear("ascendente(3) de grado 3 lanza error", False)
except ValueError:
    chequear("ascendente(3) de grado 3 lanza error", True)


def poly_aleatorio(F: GF, grado: int) -> GFPoly:
    return GFPoly(F, [random.randint(1, F.orden_grupo)] +
                  [random.randint(0, F.orden_grupo) for _ in range(grado)])


ok_mod, ok_por, ok_der = True, True, True
for _ in range(200):
    f = poly_aleatorio(F8, random.randint(0, 30))
    g = poly_aleatorio(F8, random.randint(0, 10))
    k = random.randint(0, 20)
    xk = GFPoly(F8, [1] + [0] * k)
    ok_mod &= f.mod_xk(k) == f % xk if k > 0 else f.mod_xk(0) == GFPoly(F8, [0])
    ok_por &= f.por_xk(k) == f * xk
    # Regla del producto: (f*g)' = f'g + fg'
    ok_der &= (f * g).derivada() == f.derivada() * g + f * g.derivada()
chequear("mod_xk(k) == f % x^k  (200 casos)", ok_mod)
chequear("por_xk(k) == f * x^k  (200 casos)", ok_por)
chequear("derivada cumple (fg)' = f'g + fg'  (200 casos)", ok_der)

q = GFPoly.desde_ascendente(F8, [1, 2, 3, 4, 5, 6])      # 1 + 2x + 3x^2 + ... + 6x^5
chequear("derivada: solo términos impares bajan un grado",
         q.derivada().ascendente() == [2, 0, 4, 0, 6])

# ======================================================================
print("\n=== 4. Código reducido (15,9) sobre GF(2^4), l0 = 0 (Ej 2) ===")
# ======================================================================
g4 = generador(F4, 6)
chequear("g(x) = 1 A F 2 4 3 1  (control de la consigna)",
         g4.coeficientes == [0x1, 0xA, 0xF, 0x2, 0x4, 0x3, 0x1],
         f"dio {' '.join(f'{c:X}' for c in g4.coeficientes)}")
chequear("g(alfa^i) = 0 para i = 0..5",
         all(g4.evaluar(F4.alfa(i)) == 0 for i in range(6)))

m4 = GFPoly(F4, hex_simbolos(F4, "0x52D09F17C"))
c4 = m4.por_xk(6) + (m4.por_xk(6) % g4)
chequear("palabra del Ej 2 se anula en alfa^0 .. alfa^5",
         all(c4.evaluar(F4.alfa(i)) == 0 for i in range(6)))
chequear("palabra sistemática: 9 símbolos altos = mensaje",
         c4.ascendente(15)[6:][::-1] == hex_simbolos(F4, "0x52D09F17C"))
if MOSTRAR_RESULTADOS_EJ2:
    print("    palabra Ej 2 = 0x" + "".join(f"{s:X}" for s in c4.ascendente(15)[::-1]))

# ======================================================================
print("\n=== 5. Código de la norma (44,28) sobre GF(2^8), l0 = 0 (Ej 6) ===")
# ======================================================================
g8 = generador(F8, 16)
anexo_A = [0, 120, 104, 107, 109, 102, 161, 76, 3, 91, 191, 147, 169, 182, 194, 225, 120]
chequear("g(x) == Anexo A (exponentes de alfa)",
         [F8.log(c) for c in g8.coeficientes] == anexo_A,
         f"dio {[F8.log(c) for c in g8.coeficientes]}")

msg = GFPoly(F8, list(range(0x1C)))                          # bytes 00, 01, ..., 1B
paridad = (msg.por_xk(16) % g8).ascendente(16)[::-1]         # mayor grado primero
esperado = hex_simbolos(F8, "E8 9B BB 6A 6F 00 3E 3E C9 7B C7 1E 8E 75 65 38")
chequear("paridad de 00..1B == E8 9B ... 38  (vector de la consigna)",
         paridad == esperado, f"dio {' '.join(f'{s:02X}' for s in paridad)}")

cw = msg.por_xk(16) + GFPoly(F8, paridad)
chequear("palabra de 44 se anula en alfa^0 .. alfa^15",
         all(cw.evaluar(F8.alfa(j)) == 0 for j in range(16)))

# ======================================================================
print("\n=== 6. gfmatrix.resolver sobre el (44,28) (base del Ej 4) ===")
# ======================================================================
# Sistema de valores: S_j = sum_l Y_l * X_l^j, j = 0..v-1, con X_l = alfa^pos
ok_vand = True
for _ in range(100):
    v = random.randint(1, 8)
    pos = random.sample(range(44), v)
    Y = [random.randint(1, 255) for _ in range(v)]
    S = [0] * v
    for j in range(v):
        for p_, y in zip(pos, Y):
            S[j] = F8.suma(S[j], F8.producto(y, F8.alfa(p_ * j)))
    A = [[F8.alfa(p_ * j) for p_ in pos] for j in range(v)]
    ok_vand &= resolver(F8, A, S) == Y
chequear("Vandermonde con 1..8 errores: recupera los valores  (100 casos)", ok_vand)

A0 = [[1, 2], [3, 4]]
b0 = [5, 6]
resolver(F8, A0, b0)
chequear("resolver no modifica A ni b", A0 == [[1, 2], [3, 4]] and b0 == [5, 6])

A_sing = [[2, 4], [F8.producto(2, 7), F8.producto(4, 7)]]   # fila 2 = 7 * fila 1
chequear("matriz singular -> None", resolver(F8, A_sing, [1, 2]) is None)

# ======================================================================
print("\n" + "=" * 60)
print(f"  {resultados['ok']} OK   /   {resultados['falla']} FALLAS")
print("=" * 60)