from math import gcd

class GF:
    def __init__(self, m: int, p_x: int):
        """
        Args:
            m: orden del campo (se construye GF(2^m)).
            p_x: polinomio primitivo P(x), representado como entero de
                 m bits.
        """
        self.m = m

        if m <= 0:
            raise ValueError("m debe ser un entero positivo")
        
        self.tamano_campo = 2 ** m          

        if not (0 <= p_x < self.tamano_campo):
            raise ValueError(f"p_x debe estar en el rango [0, {self.tamano_campo - 1}]")

        self.p_x = p_x
        self.p_x_completo = (1 << self.m) | self.p_x

        self.orden_grupo = self.tamano_campo - 1   # 2^m - 1, cantidad de elementos no nulos
        self._construir_tablas()

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------
    def _grado(self, a: int) -> int:
        """
        Devuelve el grado del polinomio representado por el entero 'a'.
        """
        if a == 0:
            return -1
        grado = -1
        while a > 0:
            grado += 1
            a >>= 1
        return grado

    def _validar_elemento(self, a: int) -> None:
        """
        Verifica que 'a' sea un elemento válido del campo, es decir que
        esté en [0, 2^m - 1].
        """
        if not (0 <= a < self.tamano_campo):
            raise ValueError(f"Elemento {a} fuera del rango válido [0, {self.tamano_campo - 1}]")

    def _construir_tablas(self) -> None:
        """
        Construye las tablas exp/log recorriendo las potencias de alfa.

        _exp[i] = alfa^i          para i = 0 .. 2^m - 2
        _log[a] = i  (alfa^i = a)  para a = 1 .. 2^m - 1   (_log[0] = None)
        """
        self._exp = [0] * self.orden_grupo
        self._log = [None] * self.tamano_campo

        a = 1                                   # alfa^0
        for i in range(self.orden_grupo):
            if i > 0 and a == 1:
                raise ValueError(
                    f"p(x) = {bin(self.p_x_completo)} no es primitivo: "
                    f"alfa tiene orden {i}, no {self.orden_grupo}"
                )
            self._exp[i] = a
            self._log[a] = i

            a <<= 1                             # multiplicar por x
            if a & self.tamano_campo:           # se encendió el bit m -> reducir
                a ^= self.p_x_completo

        if a != 1:                              # tras 2^m - 1 pasos debe volver a 1
            raise ValueError("Error construyendo tablas: alfa^(2^m-1) != 1")

    # ------------------------------------------------------------------
    # Operaciones del campo
    # ------------------------------------------------------------------
    def suma(self, a: int, b: int) -> int:
        """Suma de dos elementos del campo."""
        self._validar_elemento(a)
        self._validar_elemento(b)

        return a ^ b

    def producto(self, a: int, b: int) -> int:
        """Producto de dos elementos del campo, reducido módulo P(x)."""
        self._validar_elemento(a)
        self._validar_elemento(b)

        producto = 0
        grado_a = self._grado(a)

        for i in range(grado_a + 1):
            if (a >> i) & 1:
                producto ^= (b << i)

        while self._grado(producto) >= self.m:
            producto ^= (self.p_x_completo << (self._grado(producto) - self.m))

        return producto

    def inverso(self, a: int) -> int:
        """
        Inverso multiplicativo de 'a'.
        """
        self._validar_elemento(a)

        if a == 0:
            raise ValueError("El inverso multiplicativo no está definido para 0.")

        return self.potencia(a, self.tamano_campo - 2)

    def division(self, a: int, b: int) -> int:
        """
        División a / b sobre el campo.
        """
        self._validar_elemento(a)
        self._validar_elemento(b)

        if b == 0:
            raise ValueError("División por cero no está definida en el campo.")

        return self.producto(a, self.inverso(b))

    def potencia(self, a: int, n: int) -> int:
        """
        Calcula a^n para n >= 0.
        """
        self._validar_elemento(a)

        if n < 0:
            raise ValueError("El exponente n debe ser un entero no negativo.")

        if n == 0:
            return 1

        resultado = 1
        base = a
        exponente = n
        while exponente > 0:
            if exponente & 1:
                resultado = self.producto(resultado, base)
            base = self.producto(base, base)
            exponente >>= 1

        return resultado

    def alfa(self, i: int) -> int:
        """
        Devuelve alfa^i para cualquier entero i (negativo incluido).
        El exponente se reduce módulo 2^m - 1.
        """
        return self._exp[i % self.orden_grupo]

    def log(self, a: int) -> int:
        """
        Logaritmo discreto en base alfa: devuelve i en [0, 2^m - 2]
        tal que alfa^i = a. No está definido para a = 0.
        """
        self._validar_elemento(a)
        if a == 0:
            raise ValueError("log(0) no está definido (0 no es potencia de alfa).")
        return self._log[a]

    def orden(self, a: int) -> int:
        """
        Orden multiplicativo de a: menor n > 0 con a^n = 1.
        Si a = alfa^k, orden = (2^m - 1) / mcd(k, 2^m - 1).
        """
        k = self.log(a)            # valida a y rechaza el 0
        return self.orden_grupo // gcd(k, self.orden_grupo)

    def a_bits(self, a: int) -> list:
        """
        Elemento -> lista de m bits, LSB primero: bits[k] = coeficiente de alfa^k.
        """
        self._validar_elemento(a)
        return [(a >> k) & 1 for k in range(self.m)]

    def desde_bits(self, bits: list) -> int:
        """
        Lista de m bits (LSB primero) -> elemento del campo.
        """
        if len(bits) != self.m:
            raise ValueError(f"Se esperaban {self.m} bits, llegaron {len(bits)}")
        a = 0
        for k, b in enumerate(bits):
            a |= (b & 1) << k
        return a

    def matriz_mult_const(self, c: int) -> list:
        """
        Matriz binaria m x m de la multiplicación por la constante c.

        Convención vector-fila: bits(c*a) = bits(a) * M  (sobre GF(2)).
        Fila k = bits(c * alfa^k).
        """
        self._validar_elemento(c)
        return [self.a_bits(self.producto(c, self.alfa(k))) for k in range(self.m)]