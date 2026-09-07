from gf import GF
from gfmatrix import vector_matriz, matriz_matriz, peso_hamming
from gandh import construir_G_H, transponer, B, campo


def xor_vectores(campo, a: list, b: list) -> list:
    """XOR (suma en GF(2)) elemento a elemento de dos vectores."""
    return [campo.suma(x, y) for x, y in zip(a, b)]


def vector_unidad(n: int, i: int) -> list:
    """Vector de largo n con un unico 1 en la posicion i, resto ceros."""
    u = [0] * n
    u[i] = 1
    return u


def codificar(campo, m_bits: list, G: list) -> list:
    """
    Codifica un mensaje de 12 bits.
    """
    return vector_matriz(campo, m_bits, G)


def decodificar(campo, r_bits: list, H: list):
    """
    Decodifica una palabra recibida de 24 bits siguiendo el algoritmo
    de 4 casos.

    Args:
        r_bits: palabra recibida, 24 bits.
        H: matriz de paridad (12x24), de la cual se deriva B.

    Returns:
        dict con claves:
            'mensaje': lista de 12 bits (o None si no corregible)
            'error': lista de 24 bits (patron de error) (o None)
            'sindrome': lista de 12 bits (s)
            'caso': int (1,2,3,4) o None si no corregible
            'corregido': bool
            'no_corregible': bool
    """
    n = len(H)  # 1
    B_local = [fila[:n] for fila in H]

    # Paso 1: sindrome s = r . H^T
    HT = transponer(H)
    s = vector_matriz(campo, r_bits, HT)
    e = None
    caso = None

    # Paso 2: Caso 1
    if peso_hamming(s) <= 3:
        e = [0]*12 + s
        caso = 1

    # Paso 3: Caso 2 (barrido)
    if e is None:
        for i in range(n):
            candidato = xor_vectores(campo, s, B_local[i])
            if peso_hamming(candidato) <= 2:
                e = vector_unidad(n, i) + candidato
                caso = 2
                break

    # Paso 4: Caso 3
    if e is None:
        q = vector_matriz(campo, s, B_local)
        if peso_hamming(q) <= 3:
            e = q + [0]*12
            caso = 3

        # Paso 5: Caso 4 (barrido)
        if e is None:
            for i in range(n):
                candidato = xor_vectores(campo, q, B_local[i])
                if peso_hamming(candidato) <= 2:
                    e = candidato + vector_unidad(n, i)
                    caso = 4
                    break

    if e is None:
        # Caso 5: no corregible
        return {
            'mensaje': None,
            'error': None,
            'sindrome': s,
            'caso': None,
            'corregido': False,
            'no_corregible': True,
        }

    r_corregido = xor_vectores(campo, r_bits, e)
    mensaje = r_corregido[:12]

    return {
        'mensaje': mensaje,
        'error': e,
        'sindrome': s,
        'caso': caso,
        'corregido': True,
        'no_corregible': False,
    }


if __name__ == "__main__":
    G, H = construir_G_H(B)

    # Reusar el ejemplo r1 que ya resolvimos a mano, para validar
    r1_hex = 0xA5D9A6
    r1_bits = [(r1_hex >> (23 - i)) & 1 for i in range(24)]

    resultado = decodificar(campo, r1_bits, H)
    print("r1 resultado:", resultado)
    print("Esperado: caso=2, sindrome peso 7, mensaje = primeros 12 bits de r1 corregido")

    print()

    # r2 -> se espera Caso 4
    r2_hex = 0xA5F9A4
    r2_bits = [(r2_hex >> (23 - i)) & 1 for i in range(24)]
    resultado2 = decodificar(campo, r2_bits, H)
    print("r2 resultado:", resultado2)
    print("Esperado: caso=4, sindrome peso 5, q peso 7, mensaje = 0xA5C")
 
    print()
 
    # r3 -> se espera Caso 5 (no corregible)
    r3_hex = 0xA5C9AA
    r3_bits = [(r3_hex >> (23 - i)) & 1 for i in range(24)]
    resultado3 = decodificar(campo, r3_bits, H)
    print("r3 resultado:", resultado3)
    print("Esperado: sindrome peso 4, q peso 8, no_corregible=True, mensaje=None")