"""
binary_matrix.py
matriz binaria del codificador paralelo (parte de paridad).
"""

import json
import random

from gf import GF
from rs import RS
from conv import bus_to_symbols, symbols_to_bus, bus_to_bits, bits_to_bus
from gfmatrix import vector_matriz


def build_parity_matrix(rs: RS) -> list:
    """
    Row b = parity bits of the message with only bit b set
    returns a list of lists of bits representanting the matrix P
    """
    m = rs.field.m
    k, n = rs.k, rs.n
    P = []
    for b in range(k * m):
        msg = bus_to_symbols(1 << b, k, m)  
        parity = rs.encode(msg)[k:]    
        row = bus_to_bits(symbols_to_bus(parity, m), (n - k) * m) 
        P.append(row)
    return P


def parity_from_matrix(P: list, msg_bus: int) -> int:
    """
    Parity = XOR between the rows whose bits are set in msg_bus.
    """
    acc = 0
    for b, row in enumerate(P):
        if msg_bus & (1 << b):
            acc ^= bits_to_bus(row)
    return acc


def matrix_stats(P: list) -> dict:
    """
    Stats of the binary matrix P: number of ones, number of XOR2, fan-in max and min.
    """
    n_rows = len(P)
    n_cols = len(P[0])

    cols = [sum(row[j] for row in P) for j in range(n_cols)]

    ones = sum(cols)
    xor2 = sum(max(w - 1, 0) for w in cols)
    fanin_max = max(cols)
    fanin_min = min(cols)
    depth = (fanin_max - 1).bit_length()

    return {"filas": n_rows, "columnas": n_cols, "unos": ones, "xor2": xor2,
            "fanin_max": fanin_max, "fanin_min": fanin_min, "profundidad": depth}


def save_columns(P: list, path: str, nombre: str) -> None:
    """
    Saves, for each column j, the list of rows b with P[b][j] = 1
    """
    n_rows = len(P)
    n_cols = len(P[0])
    cols = {j: [b for b in range(n_rows) if P[b][j]] for j in range(n_cols)}

    data = {
        "codigo": nombre,
        "filas": n_rows,
        "columnas": n_cols,
        "entradas_por_salida": cols
    }

    with open(path, "w") as f:
        json.dump(data, f, indent=4)


# ======================================================================
if __name__ == "__main__":
    random.seed(2026)
    F4 = GF(4, 0x3)
    F8 = GF(8, 0x1D)
    F2 = GF(1, 0x1)
    resultados = {"ok": 0, "falla": 0}

    def check(nombre, obtenido, esperado):
        ok = obtenido == esperado
        resultados["ok" if ok else "falla"] += 1
        print(f"  [{'OK' if ok else 'FALLA'}]{' ' * (6 if ok else 3)}{nombre}")
        print(f"         obtenido: {obtenido}")
        if not ok:
            print(f"         esperado: {esperado}")

    for F, n, k, archivo in [(F4, 15, 9, "matriz_P_15_9.json"),
                             (F8, 44, 28, "matriz_P_44_28.json")]:
        m = F.m
        rs = RS(F, n, k)
        print(f"\n=== RS({n},{k}) sobre GF(2^{m}) ===")
        P = build_parity_matrix(rs)
        check("dimensiones (k*m) x ((n-k)*m)", (len(P), len(P[0])), (k * m, (n - k) * m))

        # Fila 0: mensaje 0...01 -> paridad = x^(n-k) mod g = g(x) sin su coef. principal
        esperado_f0 = bus_to_bits(symbols_to_bus(rs.g.coeficientes[1:], m), (n - k) * m)
        check("fila 0 == coeficientes de g(x) sin el principal", P[0] == esperado_f0, True)

        ok = True
        for _ in range(1000):
            msg = [random.randrange(1 << m) for _ in range(k)]
            par = symbols_to_bus(rs.encode(msg)[k:], m)
            ok &= parity_from_matrix(P, symbols_to_bus(msg, m)) == par
        check("1000 mensajes: paridad por matriz == encode", ok, True)

        ok = True
        for _ in range(5):
            msg = [random.randrange(1 << m) for _ in range(k)]
            bits = bus_to_bits(symbols_to_bus(msg, m), k * m)
            par = bus_to_bits(symbols_to_bus(rs.encode(msg)[k:], m), (n - k) * m)
            ok &= vector_matriz(F2, bits, P) == par
        check("5 mensajes: bits(msg) * P sobre GF(2) (vector_matriz) == encode", ok, True)

        st = matrix_stats(P)
        for clave, valor in st.items():
            print(f"    {clave:>12}: {valor:.4f}" if isinstance(valor, float)
                  else f"    {clave:>12}: {valor}")
        save_columns(P, archivo, f"RS({n},{k})")
        print(f"    matriz guardada en {archivo}")

        if n == 44:
            par00 = parity_from_matrix(P, symbols_to_bus(list(range(0x1C)), 8))
            check("paridad de 00..1B por matriz (vector de la consigna)",
                  f"{par00:032X}", "E89BBB6A6F003E3EC97BC71E8E756538")
            check("unos / XOR de 2 entradas / fan-in max / fan-in min",
                  (st["unos"], st["xor2"], st["fanin_max"], st["fanin_min"]),
                  (14330, 14202, 133, 95))
        else:
            check("unos / XOR de 2 entradas / fan-in max / fan-in min",
                  (st["unos"], st["xor2"], st["fanin_max"], st["fanin_min"]),
                  (448, 424, 22, 16))

    print("\n" + "=" * 60)
    print(f"  binary_matrix.py: {resultados['ok']} OK   /   {resultados['falla']} FALLAS")
    print("=" * 60)