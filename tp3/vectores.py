"""
vectores.py
vectores de prueba para la Parte C (RS(44,28), l0 = 0, t = 8).
"""

import os
import random

from gf import GF
from rs import RS
from conv import symbols_to_bus, bus_to_hex_line, poly_to_symbols

F8 = GF(8, 0x1D)
rs = RS(F8, 44, 28, l0=0)
N, K, T = rs.n, rs.k, rs.t
M = F8.m

# signal -> width in bits
SIGNALS = {
    "i_msg": 224, "o_cw": 352, "e_inj": 352, "i_rx": 352, "o_syn": 128,
    "o_lambda": 72, "o_omega": 64, "sigma_bm": 72, "z0_bm": 64,
    "o_err": 352, "o_fail": 1, "o_msg": 224, "o_corrected": 1, "o_uncorrectable": 1,
}


def poly_bus(p, ncoef):
    """GFPoly -> bus with the degree-i coefficient in [8i+7:8i] (ncoef coefficients)."""
    return symbols_to_bus(poly_to_symbols(p, ncoef), M)


def syn_bus(S):
    """[S_0 .. S_15] -> bus with S_j in [8j+7:8j]."""
    return symbols_to_bus(S[::-1], M)


def make_case(kind, msg, pos, vals):
    """
    Test case: message msg, errors with values vals at positions pos.
    Returns a dict with every signal (as a bus integer) + auxiliary data.
    """
    cw = rs.encode(msg)
    e_inj = [0] * N
    for p, v in zip(pos, vals):
        e_inj[N - 1 - p] ^= v
    rx = [a ^ b for a, b in zip(cw, e_inj)]

    S = rs.syndromes(rx)
    lam, omh = rs.kes_ribm(S)          # what the hardware KES outputs
    sigma, Z0 = rs.kes_bm(S)           # reference for Ex 12

    roots = rs.chien(lam)
    fail = len(roots) != lam.grado()   # o_fail as defined in the assignment

    err = [0] * N
    if not fail:
        for p, v in zip(roots, rs.forney_ribm(lam, omh, roots)):
            err[N - 1 - p] = v
    c = [a ^ b for a, b in zip(rx, err)]

    return {
        "kind": kind, "pos": pos, "vals": vals,
        "i_msg": symbols_to_bus(msg, M),
        "o_cw": symbols_to_bus(cw, M),
        "e_inj": symbols_to_bus(e_inj, M),
        "i_rx": symbols_to_bus(rx, M),
        "o_syn": syn_bus(S),
        "o_lambda": poly_bus(lam, T + 1),
        "o_omega": poly_bus(omh, T),
        "sigma_bm": poly_bus(sigma, T + 1),
        "z0_bm": poly_bus(Z0, T),
        "o_err": 0 if fail else symbols_to_bus(err, M),
        "o_fail": int(fail),
        "o_msg": 0 if fail else symbols_to_bus(c[:K], M),
        "o_corrected": int((not fail) and any(err)),
        "o_uncorrectable": int(fail),
        "_rx_list": rx, "_err_list": err, "_lam": lam, "_sigma": sigma,
    }


def build_cases(seed=2026):
    random.seed(seed)
    rand_msg = lambda: [random.randrange(256) for _ in range(K)]

    def rand_case(kind, nu, span=range(N)):
        pos = sorted(random.sample(list(span), nu))
        return make_case(kind, rand_msg(), pos, [random.randint(1, 255) for _ in pos])

    cases = [make_case("Ex 6 vector", list(range(0x1C)), [], [])]
    cases += [rand_case("no errors", 0) for _ in range(4)]
    for nu in range(1, T + 1):
        cases += [rand_case(f"{nu} errors", nu) for _ in range(10)]
    cases.append(make_case("edges 0,15,16,43", rand_msg(), [0, 15, 16, 43], [0xFF, 0x01, 0x80, 0x5A]))
    cases.append(rand_case("8 errors in parity", 8, range(0, 16)))
    cases.append(rand_case("8 errors in data", 8, range(16, 44)))
    cases.append(make_case("burst 36..43", rand_msg(), list(range(36, 44)),
                           [random.randint(1, 255) for _ in range(8)]))
    for nu in range(T + 1, T + 5):
        cases += [rand_case(f"{nu} errors (uncorrectable)", nu) for _ in range(10)]
    return cases


def write_vectors(cases, folder="vectores"):
    """
    One <signal>.hex file per signal, one line per case (bus_to_hex_line with its width),
    plus cases.txt with a readable description of each case.
    """
    os.makedirs(folder, exist_ok=True)
    for signal, width in SIGNALS.items():
        with open(os.path.join(folder, f"{signal}.hex"), "w") as f:
            for c in cases:
                f.write(bus_to_hex_line(c[signal], width) + "\n")
    with open(os.path.join(folder, "cases.txt"), "w") as f:
        f.write(f"# {len(cases)} cases. Line i of every .hex file = case i.\n")
        f.write("# case | kind | injected positions | values | fail | corrected\n")
        for i, c in enumerate(cases):
            vals = " ".join(f"{v:02X}" for v in c["vals"])
            f.write(f"{i:4d} | {c['kind']:<26} | {c['pos']} | {vals} | {c['o_fail']} | {c['o_corrected']}\n")


def read_hex(path):
    with open(path) as f:
        return [int(line, 16) for line in f if line.strip()]


# ======================================================================
if __name__ == "__main__":
    results = {"ok": 0, "fail": 0}

    def check(name, got, expected):
        ok = got == expected
        results["ok" if ok else "fail"] += 1
        print(f"  [{'OK' if ok else 'FALLA'}]{' ' * (6 if ok else 3)}{name}")
        print(f"         obtenido: {got}")
        if not ok:
            print(f"         esperado: {expected}")

    cases = build_cases()
    correctable = [c for c in cases if len(c["pos"]) <= T]
    uncorrectable = [c for c in cases if len(c["pos"]) > T]

    print(f"\n=== 1) Casos generados: {len(cases)} ===")
    check("vector Ej 6: paridad = E8 9B ... 38",
          f"{cases[0]['o_cw'] & ((1 << 128) - 1):032X}", "E89BBB6A6F003E3EC97BC71E8E756538")
    check("sin errores: síndromes nulos", all(c["o_syn"] == 0 for c in cases[:5]), True)
    check("<= 8 errores: nunca falla y o_err == patrón inyectado",
          all(not c["o_fail"] and c["o_err"] == c["e_inj"] for c in correctable), True)
    check("<= 8 errores: o_msg == i_msg", all(c["o_msg"] == c["i_msg"] for c in correctable), True)
    check("o_corrected = 1 solo si hubo errores",
          all(c["o_corrected"] == int(len(c["pos"]) > 0) for c in correctable), True)
    detected = sum(c["o_fail"] for c in uncorrectable)
    print(f"    > 8 errores: {detected}/{len(uncorrectable)} detectados como no corregibles")
    check("> 8 errores: si no falla, la salida es palabra de código",
          all(c["o_fail"] or not any(rs.syndromes([a ^ b for a, b in zip(c["_rx_list"], c["_err_list"])]))
              for c in uncorrectable), True)
    check("o_fail coincide con rs.decode()['uncorrectable']",
          all(rs.decode(c["_rx_list"])["uncorrectable"] == bool(c["o_fail"]) for c in cases), True)
    check("lambda riBM / lambda_0 == sigma de BM (casos corregibles)",
          all(c["_lam"].escalado(F8.inverso(c["_lam"].coef(0))) == c["_sigma"] for c in correctable), True)

    print("\n=== 2) Archivos ===")
    write_vectors(cases)
    ok = True
    for signal, width in SIGNALS.items():
        values = read_hex(os.path.join("vectores", f"{signal}.hex"))
        ok &= values == [c[signal] for c in cases]
        with open(os.path.join("vectores", f"{signal}.hex")) as f:
            ok &= all(len(line.strip()) == (width + 3) // 4 for line in f)
    check(f"{len(SIGNALS)} archivos .hex: releídos == valores y ancho fijo", ok, True)

    print("\n" + "=" * 60)
    print(f"  vectores.py: {results['ok']} OK   /   {results['fail']} FALLAS")
    print("=" * 60)
