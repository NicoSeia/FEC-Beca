from gf import GF
from gfmatrix import vector_matriz, matriz_matriz, peso_hamming

# ----------------------------------------------------------------------
# Datos dados por la catedra (tabla de B, identica para todos los grupos)
# ----------------------------------------------------------------------
ROWS_HEX = ["98F", "4E7", "357", "BE2", "DD1", "7CC",
            "53D", "2BE", "87B", "E74", "F1A", "EA9"]

campo = GF(1, 1)  # GF(2)


def hex_a_fila(h: str) -> list:
    """Convierte un string hex de 3 digitos a una fila de 12 bits (lista)."""
    valor = int(h, 16)
    return [(valor >> (11 - j)) & 1 for j in range(12)]


B = [hex_a_fila(h) for h in ROWS_HEX]


def construir_G_H(B: list):
    """
    Construye G = [I12 | B] y H = [B | I12].
    """
    n = len(B)
    I = [[1 if i == j else 0 for j in range(n)] for i in range(n)]

    G = [I[i] + B[i] for i in range(n)]
    H = [B[i] + I[i] for i in range(n)]
    return G, H


def transponer(M: list) -> list:
    """Transpone una matriz (lista de listas)."""
    return [list(fila) for fila in zip(*M)]


def verificar_G_HT(campo, G, H) -> bool:
    """
    Verifica que G . H^T sea la matriz nula (12x12 de ceros).
    """
    HT = transponer(H)
    producto = matriz_matriz(campo, G, HT)
    return all(ceros == 0 for fila in producto for ceros in fila)


def verificar_B_cuadrado(campo, B) -> bool:
    """
    Verifica que B^2 == I (matriz identidad 12x12).
    """
    n = len(B)
    B_cuadrado = matriz_matriz(campo, B, B)
    I = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    return B_cuadrado == I


def enumerar_codewords(campo, G) -> dict:
    """
    Genera las 4096 palabras codigo (m de 0 a 4095), calcula el peso de
    cada una, y devuelve un diccionario {peso: cantidad}.
    """
    distribucion = {}

    for m in range(4096):
        m_bits = [(m >> (11 - i)) & 1 for i in range(12)]
        v = vector_matriz(campo, m_bits, G)
        w = peso_hamming(v)
        distribucion[w] = distribucion.get(w, 0) + 1

    return distribucion


if __name__ == "__main__":
    G, H = construir_G_H(B)

    print("Verificando G.H^T = 0 ...")
    print("  Resultado:", verificar_G_HT(campo, G, H))

    print("Verificando B^2 = I ...")
    print("  Resultado:", verificar_B_cuadrado(campo, B))

    print("\nEnumerando 4096 palabras codigo (puede tardar unos segundos)...")
    dist = enumerar_codewords(campo, G)

    print("\nDistribucion de pesos obtenida:")
    for peso in sorted(dist.keys()):
        print(f"  peso {peso:2d}: {dist[peso]} palabras")

    esperado = {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
    print("\nDistribucion esperada (enunciado):")
    for peso, cant in esperado.items():
        print(f"  peso {peso:2d}: {cant} palabras")

    print("\n¿Coincide?", dist == esperado)