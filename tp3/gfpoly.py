from gf import GF

class GFPoly:
    """
    Representa un polinomio con coeficientes en GF(2^m):

        a_n * x^n + a_{n-1} * x^{n-1} + ... + a_1 * x + a_0

    Los coeficientes se guardan en orden decreciente de grado:
        [a_n, a_{n-1}, ..., a_1, a_0].
    """

    def __init__(self, campo: GF, coeficientes):
        """
        Args:
            campo: instancia de GF(2^m).
            coeficientes: lista o tupla [a_n, ..., a_1, a_0] en orden
                          decreciente de grado.
        """
        self.campo = campo

        for coef in coeficientes:
            campo._validar_elemento(coef)

        self.coeficientes = self._normalizar(list(coeficientes))

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------
    @staticmethod
    def _normalizar(coeficientes: list) -> list:
        """
        Recibe una lista de coeficientes en orden decreciente de grado
        y devuelve la versión normalizada: sin ceros a la izquierda,
        salvo el caso del polinomio nulo, que debe quedar como [0].
        """
        for i in range(len(coeficientes)):
            if coeficientes[i] != 0:
                return coeficientes[i:]
        return [0]

    def _grado(self) -> int:
        """
        Devuelve el grado de este polinomio.
        """
        if (len(self.coeficientes) == 1 and self.coeficientes[0] == 0):
            return -1
        return len(self.coeficientes) - 1


    def _mismo_campo(self, other: "GFPoly") -> None:
        """
        Verifica que 'other' sea un GFPoly definido sobre el mismo
        campo que self. Levanta una excepción si no lo es.
        """
        if self.campo != other.campo:
            raise ValueError("Los polinomios no están definidos sobre el mismo campo")

    # ------------------------------------------------------------------
    # Operaciones principales
    # ------------------------------------------------------------------
    def suma(self, other: "GFPoly") -> "GFPoly":
        """Suma de dos polinomios (coeficiente a coeficiente, sobre GF)."""
        self._mismo_campo(other)

        self_coef = self.coeficientes
        other_coef = other.coeficientes

        if self._grado() > other._grado():
            diff = self._grado() - other._grado()
            other_coef = [0] * diff + other_coef
        elif other._grado() > self._grado():
            diff = other._grado() - self._grado()
            self_coef = [0] * diff + self_coef

        coeficientes = [self.campo.suma(a, b) for a, b in zip(self_coef, other_coef)]
        coeficientes = self._normalizar(coeficientes)
        return GFPoly(self.campo, coeficientes)

    def producto(self, other: "GFPoly") -> "GFPoly":
        """Producto de dos polinomios (convolución de coeficientes sobre GF)."""
        self._mismo_campo(other)

        # Verificamos si es polinomio nulo
        if (self._grado() == -1 or other._grado() == -1):
            return GFPoly(self.campo, [0])

        resultado = [0] * (self._grado() + other._grado() + 1)
        for i, a in enumerate(self.coeficientes):
            for j, b in enumerate(other.coeficientes):
                resultado[i + j] = self.campo.suma(resultado[i + j], self.campo.producto(a, b))

        return GFPoly(self.campo, resultado)

    def division_entera(self, other: "GFPoly"):
        """
        División entera self / other.

        Returns:
            (cociente, resto), ambos GFPoly.
        """
        self._mismo_campo(other)

        if other._grado() == -1:
            raise ValueError("División por el polinomio nulo no está definida.")

        grado_cociente = self._grado() - other._grado()
        cociente = [0] * max(grado_cociente + 1, 0)
        resto = GFPoly(self.campo, self.coeficientes)

        while resto._grado() >= other._grado():
            grado_diff = resto._grado() - other._grado()
            coef_div = self.campo.division(resto.coeficientes[0], other.coeficientes[0])
            cociente[grado_cociente - grado_diff] = coef_div

            polinomio_a_restar = GFPoly(self.campo, [coef_div] + [0] * grado_diff) * other
            resto = resto.suma(polinomio_a_restar)

        return GFPoly(self.campo, cociente), resto

    def escalado(self, escalar: int) -> "GFPoly":
        """Multiplica todos los coeficientes por un escalar del campo."""
        self.campo._validar_elemento(escalar)

        if escalar == 0:
            return GFPoly(self.campo, [0])

        coeficientes = [self.campo.producto(escalar, a) for a in self.coeficientes]
        return GFPoly(self.campo, coeficientes)

    def evaluar(self, punto: int) -> int:
        """
        Evalúa el polinomio en 'punto' usando el método de Horner.
        """
        self.campo._validar_elemento(punto)

        resultado = 0
        for coef in self.coeficientes:
            resultado = self.campo.suma(self.campo.producto(resultado, punto), coef)

        return resultado

    def grado(self) -> int:
        """Grado del polinomio (-1 para el polinomio nulo)."""
        return self._grado()

    def coef(self, i: int) -> int:
        """
        Coeficiente de x^i. Devuelve 0 si i > grado o i < 0
        """
        g = self._grado()
        if i < 0 or i > g:
            return 0
        return self.coeficientes[g - i]

    @classmethod
    def desde_raices(cls, campo: GF, raices: list) -> "GFPoly":
        """
        Construye el polinomio producto_i (x - r_i) a partir de un
        conjunto de raíces.
        """
        if (raices == []):
            return GFPoly(campo, [1])

        polinomio = GFPoly(campo, [1])
        for r in raices:
            campo._validar_elemento(r)
            polinomio = polinomio.producto(GFPoly(campo, [1, r]))

        return polinomio
    
    @classmethod
    def desde_ascendente(cls, campo: GF, coefs_asc) -> "GFPoly":
        """
        Construye el polinomio a partir de [a_0, a_1, ..., a_n] (grado creciente).
        """
        return cls(campo, list(coefs_asc)[::-1])

    def ascendente(self, longitud: int = None) -> list:
        """
        Devuelve [a_0, a_1, ..., a_n]. Si se pasa 'longitud', completa con
        ceros los grados altos hasta ese largo (útil para buses de ancho fijo).
        """
        asc = self.coeficientes[::-1]
        if longitud is not None:
            if len(asc) > longitud and self._grado() >= longitud:
                raise ValueError(f"Grado {self._grado()} no entra en {longitud} coeficientes")
            asc = (asc + [0] * longitud)[:longitud]
        return asc
    
    def derivada(self) -> "GFPoly":
        """
        Derivada formal en característica 2: solo sobreviven los términos de
        grado impar.  Coeficiente de x^(i-1) en f' = f_i si i es impar, 0 si es par.
        """
        g = self._grado()
        if g <= 0:                       # constante o nulo -> derivada nula
            return GFPoly(self.campo, [0])
        asc = [0] * g                    # f' tiene a lo sumo grado g-1 -> g coeficientes
        for i in range(1, g + 1):
            if i % 2 == 1:
                asc[i - 1] = self.coef(i)
        return GFPoly.desde_ascendente(self.campo, asc)

    def mod_xk(self, k: int) -> "GFPoly":
        """
        self mod x^k: conserva solo los términos de grado < k.
        """
        if k <= 0:
            return GFPoly(self.campo, [0])
        return GFPoly.desde_ascendente(self.campo, self.ascendente()[:k])

    def por_xk(self, k: int) -> "GFPoly":
        """
        self * x^k: desplaza todos los coeficientes k grados hacia arriba.
        """
        if k < 0:
            raise ValueError("k debe ser >= 0")
        if self._grado() == -1:
            return GFPoly(self.campo, [0])
        return GFPoly(self.campo, self.coeficientes + [0] * k)

    # ------------------------------------------------------------------
    # Sobrecarga de operadores
    # ------------------------------------------------------------------
    def __add__(self, other: "GFPoly") -> "GFPoly":
        return self.suma(other)

    def __mul__(self, other: "GFPoly") -> "GFPoly":
        return self.producto(other)

    def __floordiv__(self, other: "GFPoly") -> "GFPoly":
        cociente, _ = self.division_entera(other)
        return cociente

    def __mod__(self, other: "GFPoly") -> "GFPoly":
        _, resto = self.division_entera(other)
        return resto

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GFPoly):
            return NotImplemented
        if self.campo is not other.campo:
            return False
        return self.coeficientes == other.coeficientes

    def __repr__(self) -> str:
        return f"GFPoly({self.coeficientes})"
    