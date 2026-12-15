from gf import GF

def vector_matriz(campo: GF, vec: list, M: list) -> list:
    """
    Producto vector-fila por matriz: resultado = vec * M
    """
    n_filas = len(M)
    n_columnas = len(M[0])
    resultado = [0] * n_columnas

    for j in range(n_columnas):
        acc = 0
        for i in range(n_filas):
            termino = campo.producto(vec[i], M[i][j])
            acc = campo.suma(acc, termino)
        resultado[j] = acc

    return resultado


def matriz_matriz(campo: GF, A: list, B: list) -> list:
    """
    Producto matriz-matriz: resultado = A * B

    Args:
        campo: instancia de GF sobre la que se opera.
        A: matriz (n x k).
        B: matriz (k x m).

    Returns:
        Matriz resultado (n x m).
    """
    resultado = []
    for fila in A:
        fila_resultado = vector_matriz(campo, fila, B)
        resultado.append(fila_resultado)
    return resultado


def peso_hamming(vec: list) -> int:
    """
    Peso de Hamming de un vector: cantidad de elementos no nulos.
    """
    contador = 0
    for elemento in vec:
        if elemento != 0:
            contador += 1
    return contador

def resolver(campo: GF, A: list, b: list):
    """
    Resuelve A x = b sobre GF(2^m) por Gauss-Jordan.

    Args:
        A: matriz cuadrada n x n (lista de filas).
        b: vector de n elementos.
    Returns:
        Lista x de n elementos, o None si A es singular.
    """
    n = len(A)
    # Matriz aumentada [A | b], COPIADA para no modificar las entradas
    M = [list(A[i]) + [b[i]] for i in range(n)]

    for col in range(n):
        # 1) buscar un pivote no nulo en esta columna, desde la fila 'col' hacia abajo
        piv = None
        for f in range(col, n):
            if M[f][col] != 0:
                piv = f
                break
        if piv is None:
            return None                              # columna sin pivote -> singular

        # 2) llevar la fila pivote a su lugar
        M[col], M[piv] = M[piv], M[col]

        # 3) normalizar: pivote = 1
        inv = campo.inverso(M[col][col])
        M[col] = [campo.producto(inv, x) for x in M[col]]

        # 4) anular esta columna en TODAS las demás filas (arriba y abajo)
        for f in range(n):
            if f != col and M[f][col] != 0:
                factor = M[f][col]
                M[f] = [campo.suma(x, campo.producto(factor, y))
                        for x, y in zip(M[f], M[col])]

    return [M[i][n] for i in range(n)]


if __name__ == "__main__":
    # Test rapido con un ejemplo chico (no es Golay, solo para validar
    # que las funciones andan antes de usarlas con matrices reales).
    campo = GF(1, 1)  # GF(2)

    v = [1, 0, 1]
    M = [
        [1, 1, 0],
        [0, 1, 1],
        [1, 0, 1],
    ]

    print("v =", v)
    print("M =", M)
    print("v*M = ", vector_matriz(campo, v, M))
    print("M*M = ", matriz_matriz(campo, M, M))
    print("peso(v) = ", peso_hamming(v))