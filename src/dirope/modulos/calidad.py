"""Gestión de calidad con aritmética decimal exacta y resultados independientes de la UI."""

from fractions import Fraction
from math import erf, erfc, exp, pi, sqrt

from ..calidad_datos import (
    COLUMNAS,
    CP,
    ISHIKAWA,
    MODOS_CALIDAD,
    P,
    PARETO,
    XR,
    casos_calidad,
)
from ..formato import numero_formula
from ..modelos import Grafico, Paso, Resultado, SerieGrafico, TablaResultado
from ..nucleo import decimal_exacto, validar_numero
from .base import Modulo
from .variantes import valor_aproximado


# Constantes tabuladas para gráficos X̄–R: A₂, D₃, D₄ (no se estiman desde las medias).
FACTORES = {
    2: ("1.880", "0", "3.267"),
    3: ("1.023", "0", "2.574"),
    4: ("0.729", "0", "2.282"),
    5: ("0.577", "0", "2.114"),
    6: ("0.483", "0", "2.004"),
    7: ("0.419", "0.076", "1.924"),
    8: ("0.373", "0.136", "1.864"),
    9: ("0.337", "0.184", "1.816"),
    10: ("0.308", "0.223", "1.777"),
}


def f(valor):
    """Formatea un operando sin modificar el valor usado en las operaciones."""
    return numero_formula(valor_aproximado(valor))


def exacto(valor, nombre, *, negativo=False, positivo=False, entero=False):
    """Usa el validador común y conserva los decimales de la entrada para operar."""
    validar_numero(valor, nombre, positivo, admitir_negativo=negativo)
    numero = Fraction(decimal_exacto(valor, nombre))
    if entero and numero.denominator != 1:
        raise ValueError(f"{nombre}: escribe un número entero.")
    return numero


def errores_calidad(datos):
    """Errores por celda, con las mismas claves en escritorio y web."""
    if not isinstance(datos, dict):
        return {"modo": "Los datos del ejercicio deben ser un objeto con campos."}
    modo = datos.get("modo")
    if not isinstance(modo, str) or modo not in MODOS_CALIDAD:
        return {"modo": "Selecciona una herramienta de calidad disponible."}
    errores, valores = {}, {}
    textos = {"unidad_medida", "efecto"}
    for clave in MODOS_CALIDAD[modo]:
        valor = datos.get(clave, "")
        if clave in textos:
            if not isinstance(valor, str) or not valor.strip():
                errores[clave] = (
                    "Escribe la unidad de medida."
                    if clave == "unidad_medida"
                    else "Describe el efecto que se investiga."
                )
            continue
        if clave == "centro" and isinstance(valor, str) and not valor.strip():
            continue
        try:
            valores[clave] = exacto(
                valor,
                clave,
                negativo=clave in ("centro", "lie", "lse", "media"),
                positivo=clave in ("sigma", "subgrupo"),
                entero=clave == "subgrupo",
            )
            if clave == "subgrupo" and valores[clave] not in FACTORES:
                raise ValueError("El tamaño de subgrupo debe ser un entero entre 2 y 10.")
        except ValueError as error:
            errores[clave] = str(error)
    if "lie" in valores and "lse" in valores and valores["lie"] >= valores["lse"]:
        errores["lse"] = "El límite superior debe ser mayor que el inferior."
    filas = datos.get("insumos", [])
    minimo = 2 if modo in (XR, P) else 1
    if not isinstance(filas, list) or any(not isinstance(fila, dict) for fila in filas):
        errores["insumos"] = "La tabla debe contener filas de datos válidas."
        return errores
    if COLUMNAS[modo] and len(filas) < minimo:
        errores["insumos"] = f"Añade al menos {minimo} fila(s) completas."
    for i, fila in enumerate(filas if COLUMNAS[modo] else []):
        numeros = {}
        for clave, etiqueta, tipo, _ in COLUMNAS[modo]:
            valor = fila.get(clave, "")
            try:
                if tipo == "texto":
                    if not isinstance(valor, str) or not valor.strip():
                        raise ValueError(f"{etiqueta}: escribe un texto.")
                else:
                    numeros[clave] = exacto(
                        valor,
                        etiqueta,
                        negativo=clave == "media",
                        positivo=clave == "inspeccionados",
                        entero=modo in (PARETO, P),
                    )
            except ValueError as error:
                errores[f"insumos.{i}.{clave}"] = str(error)
        if modo == P and numeros.keys() >= {"no_conformes", "inspeccionados"}:
            if numeros["no_conformes"] > numeros["inspeccionados"]:
                errores[f"insumos.{i}.no_conformes"] = (
                    "Los no conformes no pueden superar los inspeccionados."
                )
    return errores


def validar(datos, modo):
    if not isinstance(datos, dict):
        raise ValueError("Los datos del ejercicio deben ser un objeto con campos.")
    errores = errores_calidad(dict(datos, modo=modo))
    if errores:
        raise ValueError(next(iter(errores.values())))


def paso(titulo, formula, sustitucion, valor, unidad, explicacion, auxiliar=False):
    representado = valor_aproximado(valor)
    if unidad in ("casos", "causas", "muestras", "hipótesis") and valor == int(valor):
        representado = int(valor)
    return Paso(titulo, explicacion, formula, sustitucion, representado, unidad, auxiliar)


def pareto(datos):
    validar(datos, PARETO)
    grupos = {}
    for fila in datos["insumos"]:
        nombre = fila["nombre"].strip()
        grupos[nombre] = grupos.get(nombre, Fraction(0)) + exacto(fila["frecuencia"], "Frecuencia")
    orden = sorted(grupos.items(), key=lambda item: -item[1])
    total = sum(grupos.values())
    if not total:
        raise ValueError("La frecuencia total debe ser mayor que cero.")
    pasos = [
        paso(
            "Total de casos",
            "Total = Σ frecuencia",
            " + ".join(f(v) for _, v in orden),
            total,
            "casos",
            "Suma las frecuencias; agrupa los nombres repetidos.",
        )
    ]
    filas, acumulado, corte = [], Fraction(0), None
    for i, (nombre, frecuencia) in enumerate(orden, 1):
        acumulado += frecuencia
        porcentaje, cobertura = frecuencia / total * 100, acumulado / total * 100
        if corte is None and acumulado * 5 >= total * 4:
            corte = i
            cobertura_corte = cobertura
        pasos.append(
            paso(
                f"Participación · {nombre}",
                "% = frecuencia / Total × 100",
                f"{f(frecuencia)} / {f(total)} × 100",
                porcentaje,
                "%",
                "Divide cada frecuencia entre el total sin redondear antes de acumular.",
                True,
            )
        )
        filas.append(
            (nombre, int(frecuencia), valor_aproximado(porcentaje), valor_aproximado(cobertura))
        )
    principal = paso(
        "Causas para alcanzar el 80 %",
        "k = mínimo índice con acumulado ≥ 80 %",
        str(corte),
        corte,
        "causas",
        "Incluye la causa que alcanza o supera el umbral.",
    )
    cubierto = paso(
        "Cobertura priorizada",
        "% acumulado = Σ frecuencia priorizada / Total × 100",
        f"{f(sum(v for _, v in orden[:corte]))} / {f(total)} × 100",
        cobertura_corte,
        "%",
        "Suma las frecuencias de las causas priorizadas.",
    )
    pasos.extend((principal, cubierto))
    grafico = Grafico(
        "pareto",
        PARETO,
        tuple(r[0] for r in filas),
        (
            SerieGrafico("Frecuencia", tuple(r[1] for r in filas), "barras"),
            SerieGrafico("Acumulado (%)", tuple(r[3] for r in filas), eje="derecho"),
            SerieGrafico("Umbral 80 %", (80,) * len(filas), "limite", "derecho"),
        ),
        "Causa (orden decreciente)",
        "Frecuencia (casos)",
    )
    return Resultado(
        tuple(pasos),
        "Prioriza la investigación de: "
        + ", ".join(n for n, _ in orden[:corte])
        + ". La frecuencia no demuestra causalidad.",
        (pasos[0], principal, cubierto),
        principal=principal,
        graficos=(grafico,),
        tablas=(
            TablaResultado(
                "Frecuencias ordenadas", ("Causa", "Frecuencia", "%", "Acumulado %"), tuple(filas)
            ),
        ),
    )


def ishikawa(datos):
    validar(datos, ISHIKAWA)
    grupos = {}
    for fila in datos["insumos"]:
        grupos.setdefault(fila["categoria"].strip(), []).append(fila["causa"].strip())
    pasos = tuple(
        paso(
            f"Hipótesis · {categoria}",
            "Hipótesis = conteo de causas registradas",
            str(len(causas)),
            len(causas),
            "hipótesis",
            "Organiza estas posibles causas y define cómo comprobarlas: " + "; ".join(causas),
        )
        for categoria, causas in grupos.items()
    )
    total = paso(
        "Hipótesis registradas",
        "Total = Σ hipótesis por categoría",
        " + ".join(str(len(c)) for c in grupos.values()),
        sum(map(len, grupos.values())),
        "hipótesis",
        "El conteo describe el diagrama; no mide la probabilidad de las causas.",
    )
    grafico = Grafico(
        "ishikawa",
        ISHIKAWA,
        grupos=tuple((k, tuple(v)) for k, v in grupos.items()),
        efecto=datos["efecto"].strip(),
    )
    tabla = TablaResultado(
        "Causas por verificar",
        ("Categoría", "Hipótesis"),
        tuple((k, causa) for k, causas in grupos.items() for causa in causas),
    )
    return Resultado(
        (*pasos, total),
        "Las causas son hipótesis. Contrástalas con evidencia antes de decidir acciones.",
        (total, *pasos),
        principal=total,
        graficos=(grafico,),
        tablas=(tabla,),
    )


def grafico_control(titulo, valores, inferiores, centrales, superiores, unidad, *, alertas=None):
    if alertas is None:
        alertas = tuple(
            i
            for i, (v, lo, hi) in enumerate(zip(valores, inferiores, superiores))
            if v < lo or v > hi
        )
    series = tuple(
        SerieGrafico(nombre, tuple(valor_aproximado(v) for v in serie), estilo)
        for nombre, serie, estilo in (
            ("Observado", valores, "linea"),
            ("LCI", inferiores, "limite"),
            ("LC", centrales, "centro"),
            ("LCS", superiores, "limite"),
        )
    )
    return Grafico(
        "control",
        titulo,
        tuple(str(i + 1) for i in range(len(valores))),
        series,
        "Muestra",
        unidad,
        alertas,
    )


def medias_rangos(datos):
    validar(datos, XR)
    medias = [exacto(r["media"], "Media", negativo=True) for r in datos["insumos"]]
    rangos = [exacto(r["rango"], "Rango") for r in datos["insumos"]]
    cantidad = len(medias)
    media, rango = sum(medias) / cantidad, sum(rangos) / cantidad
    if not rango:
        raise ValueError("El rango promedio debe ser mayor que cero para estimar los límites X̄–R.")
    centro = (
        exacto(datos["centro"], "Centro", negativo=True)
        if str(datos.get("centro", "")).strip()
        else media
    )
    a, d3, d4 = map(Fraction, FACTORES[int(exacto(datos["subgrupo"], "Subgrupo"))])
    unidad = datos["unidad_medida"].strip()
    pasos = [
        paso(
            "Media observada",
            "X̿ = Σ X̄ᵢ / m",
            f"({' + '.join(f(v) for v in medias)}) / {cantidad}",
            media,
            unidad,
            "Promedia las medias de subgrupos del mismo tamaño.",
        ),
        paso(
            "Rango promedio",
            "R̄ = Σ Rᵢ / m",
            f"({' + '.join(f(v) for v in rangos)}) / {cantidad}",
            rango,
            unidad,
            "Promedia los rangos sin redondearlos.",
        ),
        paso(
            "Centro de X̄",
            "LC = centro",
            f(centro),
            centro,
            unidad,
            "Se usa el centro nominal indicado."
            if str(datos.get("centro", "")).strip()
            else "Se usa la media observada.",
        ),
    ]
    for nombre, valor in (("A₂", a), ("D₃", d3), ("D₄", d4)):
        pasos.append(
            paso(
                nombre,
                f"{nombre} = constante tabulada",
                f(valor),
                valor,
                "adimensional",
                f"Constante para subgrupos de {datos['subgrupo']} piezas.",
                True,
            )
        )
    limites = (centro - a * rango, centro + a * rango, d3 * rango, d4 * rango)
    for titulo, formula, sustitucion, valor in (
        ("LCI de X̄", "LCI = centro − A₂ × R̄", f"{f(centro)} − {f(a)} × {f(rango)}", limites[0]),
        ("LCS de X̄", "LCS = centro + A₂ × R̄", f"{f(centro)} + {f(a)} × {f(rango)}", limites[1]),
        ("LCI de R", "LCI = D₃ × R̄", f"{f(d3)} × {f(rango)}", limites[2]),
        ("LCS de R", "LCS = D₄ × R̄", f"{f(d4)} × {f(rango)}", limites[3]),
    ):
        pasos.append(
            paso(
                titulo,
                formula,
                sustitucion,
                valor,
                unidad,
                "Usa la constante correspondiente al tamaño del subgrupo.",
            )
        )
    gx = grafico_control(
        "Medias X̄",
        medias,
        [limites[0]] * cantidad,
        [centro] * cantidad,
        [limites[1]] * cantidad,
        unidad,
    )
    gr = grafico_control(
        "Rangos R",
        rangos,
        [limites[2]] * cantidad,
        [rango] * cantidad,
        [limites[3]] * cantidad,
        unidad,
    )
    senales = sorted(set(gx.alertas) | set(gr.alertas))
    principal = paso(
        "Muestras fuera de límites",
        "Señales = conteo de muestras fuera de límites",
        str(len(senales)),
        len(senales),
        "muestras",
        "Cuenta cada muestra una sola vez, aunque ambas cartas la señalen.",
    )
    pasos.append(principal)
    lista = lambda indices: ", ".join(str(i + 1) for i in indices) or "ninguna"
    tabla = TablaResultado(
        "Control por muestra",
        ("Muestra", f"Media ({unidad})", f"Rango ({unidad})", "Señal X̄", "Señal R"),
        tuple(
            (
                i + 1,
                valor_aproximado(m),
                valor_aproximado(r),
                "Fuera" if i in gx.alertas else "Dentro",
                "Fuera" if i in gr.alertas else "Dentro",
            )
            for i, (m, r) in enumerate(zip(medias, rangos))
        ),
    )
    tabla_limites = TablaResultado(
        "Límites de control",
        ("Carta", "LCI", "LC", "LCS", "Unidad"),
        (
            (
                "X̄",
                valor_aproximado(limites[0]),
                valor_aproximado(centro),
                valor_aproximado(limites[1]),
                unidad,
            ),
            (
                "R",
                valor_aproximado(limites[2]),
                valor_aproximado(rango),
                valor_aproximado(limites[3]),
                unidad,
            ),
        ),
    )
    return Resultado(
        tuple(pasos),
        f"Fuera de límites: medias: {lista(gx.alertas)}; rangos: {lista(gr.alertas)}. "
        "Se revisan puntos fuera de límites, no corridas. Estar dentro no demuestra estabilidad.",
        (pasos[0], pasos[1], principal),
        principal=principal,
        graficos=(gx, gr),
        tablas=(tabla, tabla_limites),
    )


def grafica_p(datos):
    validar(datos, P)
    defectos = [exacto(r["no_conformes"], "No conformes") for r in datos["insumos"]]
    tamanos = [
        exacto(r["inspeccionados"], "Inspeccionados", positivo=True) for r in datos["insumos"]
    ]
    centro = sum(defectos) / sum(tamanos)
    pasos = [
        paso(
            "Proporción central",
            "p̄ = Σ dᵢ / Σ nᵢ",
            f"{f(sum(defectos))} / {f(sum(tamanos))}",
            centro,
            "proporción",
            "Pondera por tamaño: no promedia los porcentajes de las muestras.",
        )
    ]
    filas, proporciones, inferiores, superiores, alertas = [], [], [], [], []
    for i, (d, n) in enumerate(zip(defectos, tamanos), 1):
        proporcion = valor_aproximado(d / n)
        varianza = centro * (1 - centro) / n
        desviacion = sqrt(valor_aproximado(varianza))
        # Compara exactamente con tres sigmas sin que la raíz en coma flotante
        # convierta un punto situado en el límite en una falsa señal.
        fuera = (d / n - centro) ** 2 > 9 * varianza
        if fuera:
            alertas.append(i - 1)
        central = valor_aproximado(centro)
        lo, hi = max(0, central - 3 * desviacion), min(1, central + 3 * desviacion)
        proporciones.append(proporcion)
        inferiores.append(lo)
        superiores.append(hi)
        pasos.extend(
            (
                paso(
                    f"Proporción · muestra {i}",
                    "pᵢ = dᵢ / nᵢ",
                    f"{f(d)} / {f(n)}",
                    d / n,
                    "proporción",
                    "Cuenta artículos no conformes, no defectos múltiples.",
                    True,
                ),
                paso(
                    f"Desviación · muestra {i}",
                    "σp = √(p̄ × (1 − p̄) / nᵢ)",
                    f"√({f(centro)} × (1 − {f(centro)}) / {f(n)})",
                    desviacion,
                    "proporción",
                    "La dispersión cambia si cambia el tamaño inspeccionado.",
                    True,
                ),
                paso(
                    f"LCI · muestra {i}",
                    "LCI = máximo(0, p̄ − 3 × σp)",
                    f"máximo(0, {f(centro)} − 3 × {f(desviacion)})",
                    lo,
                    "proporción",
                    "Acota el límite inferior a cero.",
                    True,
                ),
                paso(
                    f"LCS · muestra {i}",
                    "LCS = mínimo(1, p̄ + 3 × σp)",
                    f"mínimo(1, {f(centro)} + 3 × {f(desviacion)})",
                    hi,
                    "proporción",
                    "Acota el límite superior a uno.",
                    True,
                ),
            )
        )
        filas.append(
            (i, int(d), int(n), proporcion, lo, central, hi, "Fuera" if fuera else "Dentro")
        )
    grafico = grafico_control(
        "Proporción no conforme",
        proporciones,
        inferiores,
        [valor_aproximado(centro)] * len(filas),
        superiores,
        "Proporción (0–1)",
        alertas=tuple(alertas),
    )
    principal = paso(
        "Muestras fuera de límites",
        "Señales = conteo de muestras fuera de límites",
        str(len(grafico.alertas)),
        len(grafico.alertas),
        "muestras",
        "Un punto sobre el límite no se cuenta como exterior.",
    )
    pasos.append(principal)
    lista = ", ".join(str(i + 1) for i in grafico.alertas) or "ninguna"
    tabla = TablaResultado(
        "Control de no conformes",
        ("Muestra", "No conformes", "Inspeccionados", "p", "LCI", "LC", "LCS", "Señal"),
        tuple(filas),
    )
    return Resultado(
        tuple(pasos),
        f"Muestras fuera de límites: {lista}. Los límites dependen del tamaño de cada muestra. "
        "Se evalúan puntos, no corridas ni tendencias.",
        (pasos[0], principal),
        principal=principal,
        graficos=(grafico,),
        tablas=(tabla,),
    )


def capacidad_proceso(datos):
    validar(datos, CP)
    li, ls, media, sigma = (
        exacto(datos[k], k, negativo=k != "sigma", positivo=k == "sigma")
        for k in ("lie", "lse", "media", "sigma")
    )
    cp, cpu, cpl = (ls - li) / (6 * sigma), (ls - media) / (3 * sigma), (media - li) / (3 * sigma)
    cpk = min(cpu, cpl)
    zl, zu = valor_aproximado((li - media) / sigma), valor_aproximado((ls - media) / sigma)
    # erf conserva intervalos pequeños alrededor de la media; erfc conserva
    # las colas que se perderían al restar dos CDF cercanas a uno.
    if -1 < zl < zu < 1 or zl < 0 < zu:
        conformidad = (erf(zu / sqrt(2)) - erf(zl / sqrt(2))) / 2
    elif zl >= 0:
        conformidad = (erfc(zl / sqrt(2)) - erfc(zu / sqrt(2))) / 2
    else:
        conformidad = (erfc(-zu / sqrt(2)) - erfc(-zl / sqrt(2))) / 2
    if conformidad <= 0:
        raise ValueError(
            "La conformidad es demasiado pequeña o los límites demasiado próximos para representarla. Revisa la escala."
        )
    pasos = (
        paso(
            "Cp",
            "Cp = (LSE − LIE) / (6 × σ)",
            f"({f(ls)} − {f(li)}) / (6 × {f(sigma)})",
            cp,
            "adimensional",
            "Compara el ancho de especificación con seis desviaciones estándar.",
        ),
        paso(
            "Cpu",
            "Cpu = (LSE − μ) / (3 × σ)",
            f"({f(ls)} − {f(media)}) / (3 × {f(sigma)})",
            cpu,
            "adimensional",
            "Distancia de la media al límite superior en tres desviaciones.",
        ),
        paso(
            "Cpl",
            "Cpl = (μ − LIE) / (3 × σ)",
            f"({f(media)} − {f(li)}) / (3 × {f(sigma)})",
            cpl,
            "adimensional",
            "Distancia de la media al límite inferior en tres desviaciones.",
        ),
        paso(
            "Cpk",
            "Cpk = mínimo(Cpu, Cpl)",
            f"mínimo({f(cpu)}, {f(cpl)})",
            cpk,
            "adimensional",
            "El menor índice lateral refleja el descentrado; puede ser negativo.",
        ),
        paso(
            "Conformidad normal estimada",
            "% conforme = (Φ(z superior) − Φ(z inferior)) × 100",
            f"(Φ({f(zu)}) − Φ({f(zl)})) × 100",
            conformidad * 100,
            "%",
            "z = (límite − media) / σ. Φ es la CDF normal estándar; estimación bajo normalidad y estabilidad.",
        ),
    )
    # El dibujo usa z para evitar pérdidas de escala; las marcas explicitan el valor físico.
    izquierda, derecha = min(-4, max(-8, zl)), max(4, min(8, zu))
    xs = tuple(izquierda + (derecha - izquierda) * i / 160 for i in range(161))
    densidad = tuple(exp(-z * z / 2) / sqrt(2 * pi) for z in xs)
    referencias = (("LIE", zl), ("Media", 0), ("LSE", zu))
    grafico = Grafico(
        "normal",
        "Modelo normal y especificaciones",
        series=(SerieGrafico("Densidad normal", densidad),),
        eje_x=f"z = (medida − μ) / σ · μ = {f(media)} {datos['unidad_medida']} · σ = {f(sigma)} {datos['unidad_medida']}",
        eje_y="Densidad normal estándar",
        abscisas=xs,
        referencias=referencias,
    )
    tabla = TablaResultado(
        "Capacidad estimada", tuple(p.titulo for p in pasos), (tuple(p.resultado for p in pasos),)
    )
    return Resultado(
        pasos,
        "Cpk refleja el lado más próximo a la especificación. "
        "Interpreta estos índices solo si el proceso es estable; la conformidad supone normalidad. "
        "La curva se muestra hasta ±8 σ; los límites exteriores se indican en su leyenda.",
        (pasos[0], pasos[3], pasos[4]),
        principal=pasos[3],
        graficos=(grafico,),
        tablas=(tabla,),
    )


def calcular(datos):
    if not isinstance(datos, dict):
        raise ValueError("Los datos del ejercicio deben ser un objeto con campos.")
    funciones = {
        PARETO: pareto,
        ISHIKAWA: ishikawa,
        XR: medias_rangos,
        P: grafica_p,
        CP: capacidad_proceso,
    }
    modo = datos.get("modo")
    if not isinstance(modo, str) or modo not in funciones:
        raise ValueError("Selecciona una herramienta de calidad disponible.")
    try:
        return funciones[modo](datos)
    except (OverflowError, ZeroDivisionError):
        raise ValueError(
            "Las magnitudes no permiten representar el cálculo. Revisa su escala."
        ) from None


CALIDAD = Modulo(
    "calidad",
    "Gestión de calidad",
    (),
    calcular,
    {c["etiqueta"]: dict(c["datos"], enunciado=c["enunciado"]) for c in casos_calidad()},
)
