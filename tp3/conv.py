"""
conv.py

Conversiones entre las tres repesentaciones de una palabra de RS:
    - string hex
    - lista símbolos
    - entero de bus
"""

from gfpoly import GFPoly

# hex <-> symbols
def hex_to_symbols(text: str, m: int) -> list:

    t = text.strip().lower().replace("0x", "").replace(" ", "").replace("_", "")
    width = m // 4
    if len(t) % width != 0:
        raise ValueError(f"'{text}': length {len(t)} is not a multiple of {width} (m={m})")
    return [int(t[i:i + width], 16) for i in range(0, len(t), width)]

def symbols_to_hex(symbols: list, m: int, sep:str = "") -> str:
    width = m // 4
    return sep.join(f"{s:0{width}X}" for s in symbols)

# symbols <-> bus
def symbols_to_bus(symbols: list, m: int) -> int:
    bus = 0
    for s in symbols:
        if s >= (1 << m):
            raise ValueError(f"symbol {s} is too long for m={m}")
        bus = (bus << m) | s
    return bus

def bus_to_symbols(value: int, n: int, m: int) -> list:
    if value < 0 or value >> (n * m) != 0:
        raise ValueError(f"value {value} does not fit in {n} symbols of {m} bits")
    mask = (1 << m) - 1
    symbols = []
    for _ in range(n):
        symbols.append(value & mask)
        value >>= m
    return list(reversed(symbols))

# GFPoly -> symbols
def poly_to_symbols(p: GFPoly, n: int) -> list:
    if p._grado() >= n:
        raise ValueError(f"polynomial degree {p._grado()} is too high for n={n}")
    return p.ascendente(n)[::-1]

# bus <-> bits
def bus_to_bits(value: int, width: int) -> list:
    bits = []
    for _ in range(width):
        bits.append(value & 1)
        value >>= 1
    return bits


def bits_to_bus(bits: list) -> int:
    value = 0
    for b in reversed(bits):
        value = (value << 1) | (b & 1)
    return value

# Files $readmemh
def bus_to_hex_line(value: int, width: int) -> str:
    if value < 0 or value >> width != 0:
        raise ValueError(f"value {value} does not fit in {width} bits")
    nibbles = (width + 3) // 4
    return f"{value:0{nibbles}X}"

# Tests
if __name__ == "__main__":
    from gf import GF

    F4 = GF(4, 0x3)
    F8 = GF(8, 0x1D)

    r1 = "0x52D0AF17CB1EE64"
    r3 = "0x52009F97C01E0C4"
    msg6 = " ".join(f"{b:02X}" for b in range(0x1C))      # 00 01 ... 1B

    # 1) idas y vueltas
    s = hex_to_symbols(r1, 4)
    assert symbols_to_hex(s, 4) == "52D0AF17CB1EE64"
    assert bus_to_symbols(symbols_to_bus(s, 4), 15, 4) == s
    s8 = hex_to_symbols(msg6, 8)
    assert symbols_to_hex(s8, 8, " ") == msg6
    assert bits_to_bus(bus_to_bits(symbols_to_bus(s8, 8), 224)) == symbols_to_bus(s8, 8)

    # 2) bus en hex == palabra en hex
    assert f"{symbols_to_bus(s, 4):015X}" == "52D0AF17CB1EE64"

    # 3) posiciones de borrado de r3 (grado 5 y 12) valen 0
    s3 = hex_to_symbols(r3, 4)
    assert s3[15 - 1 - 5] == 0 and s3[15 - 1 - 12] == 0
    N3 = symbols_to_bus(s3, 4)
    assert (N3 >> 4 * 5) & 0xF == 0 and (N3 >> 4 * 12) & 0xF == 0

    # 4) i_msg[223:216] = primer byte, i_msg[7:0] = último
    N6 = symbols_to_bus(s8, 8)
    assert (N6 >> 216) & 0xFF == 0x00 and N6 & 0xFF == 0x1B

    # 5) relleno de ceros
    assert poly_to_symbols(GFPoly(F8, [0, 1, 2]), 5) == [0, 0, 0, 1, 2]
    assert len(poly_to_symbols(GFPoly(F8, s8), 28)) == 28    # no pierde el 00

    # 6) línea $readmemh de ancho fijo
    assert bus_to_hex_line(N6, 224) == "000102030405060708090A0B0C0D0E0F101112131415161718191A1B"
    assert len(bus_to_hex_line(0, 352)) == 88

    print("conv.py: todas las pruebas OK")