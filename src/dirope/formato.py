"""Presentación de números sin alterar la precisión del cálculo."""

import math
from decimal import Decimal

SIMBOLOS_MONEDA = frozenset(("$", "€", "£", "¥"))


def unidad_cociente(numerador, denominador):
    """Distingue el denominador completo de una unidad compuesta."""

    def termino(unidad):
        return f"({unidad})" if "/" in unidad else unidad

    return f"{termino(numerador)}/{termino(denominador)}"


def numero(valor: float, decimales: int = 3) -> str:
    """Usa punto decimal y espacio sin salto para los miles."""
    if not 0 <= decimales <= 8:
        raise ValueError("Los decimales deben estar entre 0 y 8.")
    if isinstance(valor, int) and decimales == 0:
        return f"{valor:,d}".replace(",", "\u00a0").replace("-", "−")
    if not math.isfinite(valor):
        raise ValueError("El resultado debe ser un número finito.")
    fijo = f"{valor:,.{decimales}f}"
    if valor and (abs(valor) >= 1e12 or not any(c in "123456789" for c in fijo)):
        return f"{valor:.{decimales}e}".replace("-", "−")
    if not valor:
        fijo = fijo.lstrip("-")
    return fijo.replace(",", "\u00a0").replace("-", "−")


def numero_formula(valor, decimales=8):
    """Muestra los dígitos necesarios para reconstruir el operando, sin relleno."""
    if not math.isfinite(valor):
        raise ValueError("El operando debe ser un número finito.")
    if not valor:
        return "0"
    exacto = Decimal(str(valor))  # str(float) conserva los dígitos del valor subyacente.
    if abs(valor) >= 1e12 or abs(valor) < 10**-decimales:
        mantisa, exponente = format(exacto, "e").split("e")
        if "." in mantisa:
            mantisa = mantisa.rstrip("0").rstrip(".")
        texto = f"{mantisa}e{exponente}"
    else:
        texto = format(exacto, ",f")
        if "." in texto:
            texto = texto.rstrip("0").rstrip(".")
    return texto.replace(",", "\u00a0").replace("-", "−")


def cifra_paso(paso, decimales):
    # «personas» también puede ser una unidad elegida por el usuario: no basta para redondear.
    return numero(
        paso.resultado,
        0
        if paso.unidad in ("personas", "casos", "causas", "muestras", "hipótesis")
        and isinstance(paso.resultado, int)
        else decimales,
    )


def valor_unidad(valor, unidad, decimales):
    return unir_unidad(numero(valor, decimales), unidad)


def unir_unidad(cifra, unidad):
    if unidad in SIMBOLOS_MONEDA:
        return f"{cifra[0]}{unidad}{cifra[1:]}" if cifra.startswith("−") else f"{unidad}{cifra}"
    return f"{cifra} {unidad}".rstrip()
