from itertools import combinations

from gandh import construir_G_H, B, campo
from coderdecoder import decodificar

N = 24
MENSAJE_CERO = [0] * 12  # mensaje original, correspondiente a v=0


def generar_patron_error(posiciones: tuple, n: int = N) -> list:
    """Construye un vector de n bits con 1s en las posiciones dadas."""
    e = [0] * n
    for pos in posiciones:
        e[pos] = 1
    return e


def caracterizar_peso(campo, H, w: int) -> dict:
    """
    Recorre todos los patrones de error de peso w, decodifica cada uno
    (con v=0 como referencia, entonces r=e), y clasifica el resultado.

    Returns:
        dict con conteos: {'total':..., 'corregidos':..., 'detectados':...,
                            'otra_palabra':...}
    """
    total = 0
    corregidos = 0
    detectados = 0
    otra_palabra = 0

    for posiciones in combinations(range(N), w):
        e = generar_patron_error(posiciones)
        r = e
        resultado = decodificar(campo, r, H)
        if resultado['no_corregible']:
            detectados += 1
        elif resultado['mensaje'] == MENSAJE_CERO:
            corregidos += 1
        else:
            otra_palabra += 1

        total += 1

    return {
        'total': total,
        'corregidos': corregidos,
        'detectados': detectados,
        'otra_palabra': otra_palabra,
    }


if __name__ == "__main__":
    _, H = construir_G_H(B)

    esperado = {
        0: {'total': 1,     'corregidos': 1,     'detectados': 0,     'otra_palabra': 0},
        1: {'total': 24,    'corregidos': 24,    'detectados': 0,     'otra_palabra': 0},
        2: {'total': 276,   'corregidos': 276,   'detectados': 0,     'otra_palabra': 0},
        3: {'total': 2024,  'corregidos': 2024,  'detectados': 0,     'otra_palabra': 0},
        4: {'total': 10626, 'corregidos': 0,     'detectados': 10626, 'otra_palabra': 0},
    }

    for w in range(5):
        print(f"Peso {w}...")
        resultado = caracterizar_peso(campo, H, w)
        print("  obtenido:", resultado)
        print("  esperado:", esperado[w])
        print("  ¿coincide?", resultado == esperado[w])
        print()