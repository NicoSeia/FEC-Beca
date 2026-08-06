"""
main.py
Punto de entrada para probar las clases del TP1 de FEC.
Fundación Fulgor - Curso de FEC 2026
"""

from gf import GF
from gfpoly import GFPoly


def poly_str(p: "GFPoly") -> str:
    """
    Devuelve una representación legible del polinomio, tipo:
        3x^2 + x + 1
    en vez de la lista cruda de coeficientes.
    """
    coeficientes = p.coeficientes
    grado_max = len(coeficientes) - 1

    if coeficientes == [0]:
        return "0"

    terminos = []
    for i, c in enumerate(coeficientes):
        if c == 0:
            continue
        grado = grado_max - i
        if grado == 0:
            terminos.append(f"{c}")
        elif grado == 1:
            terminos.append(f"{c}x" if c != 1 else "x")
        else:
            terminos.append(f"{c}x^{grado}" if c != 1 else f"x^{grado}")

    return " + ".join(terminos) if terminos else "0"


def mostrar(titulo: str, resultado: "GFPoly") -> None:
    """Imprime una línea de resultado con formato legible + lista cruda."""
    print(f"  {titulo} = {poly_str(resultado)}   {resultado.coeficientes}")


def main():
    # GF(2^4) con P(x) = x^4 + x + 1
    # Sin el término x^4 -> queda x + 1 -> (0,0,1,1)_2 = 3
    m = 4
    p_x = 0b0011  # 3
    campo = GF(m, p_x)

    print(f"Trabajando en GF(2^{m}) con P(x) = x^{m} + x + 1\n")

    # ------------------------------------------------------------
    print("=== SUMA ===")
    p1 = GFPoly(campo, [3, 1])   # 3x + 1
    q1 = GFPoly(campo, [2])      # 2
    print(f"  p1 = {poly_str(p1)}   {p1.coeficientes}")
    print(f"  q1 = {poly_str(q1)}   {q1.coeficientes}")
    mostrar("p1 + q1", p1 + q1)
    print()

    print("=== SUMA (con cancelación del término líder) ===")
    p2 = GFPoly(campo, [3, 1])
    q2 = GFPoly(campo, [3, 2])
    print(f"  p2 = {poly_str(p2)}   {p2.coeficientes}")
    print(f"  q2 = {poly_str(q2)}   {q2.coeficientes}")
    mostrar("p2 + q2", p2 + q2)
    print()

    # ------------------------------------------------------------
    print("=== PRODUCTO ===")
    p3 = GFPoly(campo, [1, 1])   # x + 1
    q3 = GFPoly(campo, [1, 1])   # x + 1
    print(f"  p3 = {poly_str(p3)}   {p3.coeficientes}")
    print(f"  q3 = {poly_str(q3)}   {q3.coeficientes}")
    mostrar("p3 * q3", p3 * q3)
    print()

    print("=== PRODUCTO (constantes) ===")
    p4 = GFPoly(campo, [3])
    q4 = GFPoly(campo, [2])
    print(f"  p4 = {poly_str(p4)}   {p4.coeficientes}")
    print(f"  q4 = {poly_str(q4)}   {q4.coeficientes}")
    mostrar("p4 * q4", p4 * q4)
    print()

    # ------------------------------------------------------------
    print("=== ESCALADO ===")
    p5 = GFPoly(campo, [1, 0, 1])  # x^2 + 1
    escalar = 3
    print(f"  p5 = {poly_str(p5)}   {p5.coeficientes}")
    mostrar(f"p5 escalado por {escalar}", p5.escalado(escalar))
    print()

    # ------------------------------------------------------------
    print("=== EVALUACIÓN (Horner) ===")
    punto = 2
    valor = p5.evaluar(punto)
    print(f"  p5 = {poly_str(p5)}   {p5.coeficientes}")
    print(f"  p5({punto}) = {valor}")
    print()

    # ------------------------------------------------------------
    print("=== CONSTRUCCIÓN DESDE RAÍCES ===")
    raices = [1, 2]
    poly_raices = GFPoly.desde_raices(campo, raices)
    print(f"  raíces = {raices}")
    mostrar("polinomio", poly_raices)
    print()

    # ------------------------------------------------------------
    print("=== DIVISIÓN ENTERA ===")
    dividendo = GFPoly(campo, [1, 0, 1, 1])  # x^3 + x + 1
    divisor = GFPoly(campo, [1, 1])          # x + 1
    print(f"  dividendo = {poly_str(dividendo)}   {dividendo.coeficientes}")
    print(f"  divisor   = {poly_str(divisor)}   {divisor.coeficientes}")
    cociente, resto = dividendo.division_entera(divisor)
    mostrar("cociente", cociente)
    mostrar("resto", resto)
    print()

    print("=== VERIFICACIÓN: dividendo == cociente*divisor + resto ===")
    reconstruido = cociente * divisor + resto
    mostrar("reconstruido", reconstruido)
    print(f"  ¿Coincide con el dividendo original? {reconstruido == dividendo}")

    # ==============================================================
    # EJEMPLO EXTENDIDO 1: polinomios más largos, mismo campo GF(2^4)
    # ==============================================================
    print("\n" + "=" * 60)
    print("EJEMPLO EXTENDIDO 1 — polinomios de mayor grado en GF(2^4)")
    print("=" * 60)

    p6 = GFPoly(campo, [1, 1, 0, 1, 1])  # x^4 + x^3 + x + 1
    q6 = GFPoly(campo, [1, 0, 1])        # x^2 + 1
    print(f"  p6 = {poly_str(p6)}   {p6.coeficientes}")
    print(f"  q6 = {poly_str(q6)}   {q6.coeficientes}")
    print()

    mostrar("p6 + q6", p6 + q6)
    mostrar("p6 * q6", p6 * q6)
    print()

    print("  Verificación: dividir (p6*q6) por q6 debería devolver p6 con resto 0")
    prod6 = p6 * q6
    cociente6, resto6 = prod6.division_entera(q6)
    mostrar("cociente", cociente6)
    mostrar("resto", resto6)
    print(f"  ¿cociente == p6? {cociente6 == p6}")

    # ==============================================================
    # EJEMPLO EXTENDIDO 2: campo más grande, GF(2^8) (campo de bytes,
    # el mismo tipo de campo que se usa en Reed-Solomon / AES)
    # ==============================================================
    print("\n" + "=" * 60)
    print("EJEMPLO EXTENDIDO 2 — GF(2^8), polinomios de grado 5 y 3")
    print("=" * 60)

    m8 = 8
    p_x8 = 0x1B  # P(x) = x^8 + x^4 + x^3 + x + 1 (primitivo estándar)
    campo8 = GF(m8, p_x8)
    print(f"  Trabajando en GF(2^{m8}) con P(x) = x^8 + x^4 + x^3 + x + 1")
    print()

    p7 = GFPoly(campo8, [1, 45, 0, 216, 3, 1])  # grado 5
    q7 = GFPoly(campo8, [1, 0, 1, 1])           # grado 3, x^3+x+1
    print(f"  p7 = {poly_str(p7)}   {p7.coeficientes}")
    print(f"  q7 = {poly_str(q7)}   {q7.coeficientes}")
    print()

    mostrar("p7 * q7", p7 * q7)
    print()

    print("  Verificación: dividir (p7*q7) por q7 debería devolver p7 con resto 0")
    prod7 = p7 * q7
    cociente7, resto7 = prod7.division_entera(q7)
    mostrar("cociente", cociente7)
    mostrar("resto", resto7)
    print(f"  ¿cociente == p7? {cociente7 == p7}")
    print()

    raices8 = [1, 2, 3]
    poly_raices8 = GFPoly.desde_raices(campo8, raices8)
    print(f"  raíces = {raices8}")
    mostrar("polinomio desde raíces", poly_raices8)
    for r in raices8:
        print(f"  evaluación en raíz {r}: valor = {poly_raices8.evaluar(r)}  (debería ser 0)")


if __name__ == "__main__":
    main()