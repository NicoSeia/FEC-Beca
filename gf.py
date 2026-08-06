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
    