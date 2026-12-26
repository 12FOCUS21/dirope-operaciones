"""Definiciones compartidas de las herramientas de gestión de calidad."""

import json
from importlib.resources import files


PARETO = "Diagrama de Pareto"
ISHIKAWA = "Diagrama de Ishikawa"
XR = "Medias y rangos"
P = "Gráfica p"
CP = "Capacidad del proceso · Cp y Cpk"

MODOS_CALIDAD = {
    PARETO: (),
    ISHIKAWA: ("efecto",),
    XR: ("unidad_medida", "subgrupo", "centro"),
    P: (),
    CP: ("unidad_medida", "lie", "lse", "media", "sigma"),
}

# Clave, etiqueta, tipo y ayuda. Las filas mantienen el contrato JSON de la biblioteca.
COLUMNAS = {
    PARETO: (
        ("nombre", "Causa", "texto", "Nombre de la causa. Las causas repetidas se suman."),
        ("frecuencia", "Frecuencia", "numero", "Número entero de casos, desde 0."),
    ),
    ISHIKAWA: (
        ("categoria", "Categoría", "texto", "Ejemplo: Métodos, Materiales o Mano de obra."),
        (
            "causa",
            "Causa posible",
            "texto",
            "Hipótesis que después se debe contrastar con evidencia.",
        ),
    ),
    XR: (
        ("media", "Media de la muestra", "numero", "Media de un subgrupo; admite negativos."),
        ("rango", "Rango de la muestra", "numero", "Máximo menos mínimo del subgrupo; desde 0."),
    ),
    P: (
        ("no_conformes", "No conformes", "numero", "Artículos que no cumplen; entero desde 0."),
        (
            "inspeccionados",
            "Inspeccionados",
            "numero",
            "Total de artículos revisados; entero mayor que 0.",
        ),
    ),
    CP: (),
}

AYUDAS = {
    PARETO: "Ordena las causas por frecuencia y encuentra el grupo que reúne al menos el 80 % de los casos.",
    ISHIKAWA: "Organiza hipótesis por categoría alrededor de un efecto. El diagrama no demuestra causalidad.",
    XR: "Calcula límites X̄–R a partir de medias y rangos de subgrupos del mismo tamaño (2 a 10).",
    P: "Compara la proporción no conforme de cada muestra con sus límites de control; admite tamaños distintos.",
    CP: "Compara la variación y el centrado del proceso con sus límites de especificación.",
}

ORIENTACION = {
    PARETO: (
        "Una fila por causa, con su frecuencia entera. Usa el mismo período; las causas con el mismo nombre se suman.",
        "Causas ordenadas, participación y porcentaje acumulado. El grupo prioritario incluye la causa que alcanza el 80 %.",
    ),
    ISHIKAWA: (
        "Describe el efecto y registra una causa posible por fila. Repite la categoría para agrupar causas; puedes usar las 6 M o categorías propias.",
        "Espina de pescado por categorías y tabla completa de hipótesis. El diagrama organiza la investigación; no demuestra causalidad.",
    ),
    XR: (
        "Indica el tamaño común de subgrupo (2–10), su media y su rango. Conserva el orden de las muestras. El centro nominal es opcional.",
        "Dos cartas: medias X̄ y rangos R, con LCI, centro y LCS. Se identifican muestras fuera de límites, sin evaluar corridas.",
    ),
    P: (
        "Una fila por muestra, en orden temporal: artículos no conformes y total inspeccionado. Ambos son enteros; los tamaños pueden variar.",
        "Proporción central ponderada, límites por muestra y señales. Cuenta artículos no conformes, no varios defectos en el mismo artículo.",
    ),
    CP: (
        "Usa límites inferior y superior, media y desviación estándar positiva en la misma unidad. Los índices requieren un proceso estable.",
        "Cp, Cpu, Cpl y Cpk; curva y conformidad estimada bajo normalidad. Los límites de especificación son distintos de los de control.",
    ),
}

GUIAS_CALIDAD = {
    "unidad_medida": "Texto obligatorio. Unidad común de las medidas, por ejemplo mm o g.",
    "efecto": "Texto obligatorio. Problema que se quiere investigar, por ejemplo entregas tardías.",
    "subgrupo": "Obligatorio. Número entero de piezas de cada subgrupo, entre 2 y 10.",
    "centro": "Opcional. Centro nominal de X̄; vacío usa la media observada. Admite negativos.",
    "lie": "Obligatorio. Límite inferior de especificación; admite negativos.",
    "lse": "Obligatorio. Límite superior, mayor que el inferior; admite negativos.",
    "media": "Obligatorio. Media del proceso en la misma unidad que los límites; admite negativos.",
    "sigma": "Obligatorio. Desviación estándar del proceso, estrictamente mayor que 0.",
}

SUPUESTOS = {
    PARETO: (
        "Se cuentan casos de un mismo período. El 80 % es un criterio de priorización, no una ley causal.",
    ),
    ISHIKAWA: (
        "Las causas registradas son hipótesis: deben verificarse con evidencia del proceso.",
    ),
    XR: (
        "Subgrupos racionales, independientes y de igual tamaño; constantes A₂, D₃ y D₄ tabuladas para 2–10 piezas.",
        "Se señalan puntos estrictamente fuera de los límites. No se evalúan reglas de corridas o tendencias.",
        "Los límites son estimados; estar dentro de ellos no demuestra estabilidad. No son especificaciones.",
    ),
    P: (
        "Se cuentan artículos no conformes, no múltiples defectos de un artículo; supuesto binomial e independencia.",
        "La proporción central es ponderada: suma de no conformes dividida entre suma de inspeccionados.",
        "Límites aproximados a tres sigmas, acotados a [0, 1]. No se evalúan corridas; los conteos pequeños requieren cautela.",
    ),
    CP: (
        "Se introduce una desviación estándar positiva del proceso; no se estima a partir de datos crudos.",
        "Cp y Cpk requieren un proceso estable. La conformidad estimada presupone además un modelo normal.",
        "La conformidad calculada es una estimación del modelo, no un conteo observado ni una garantía.",
    ),
}


def casos_calidad():
    """Ejemplos aportados por el compañero; no renumeran la práctica oficial."""
    ejemplos = json.loads(
        files("dirope").joinpath("ejemplos_calidad.json").read_text(encoding="utf-8")
    )
    return [
        dict(
            modulo="calidad",
            codigo=f"C{i}",
            etiqueta=caso["nombre"],
            nombre=f"Calidad · {caso['nombre']}",
            enunciado=caso["enunciado"],
            datos=caso["datos"],
        )
        for i, caso in enumerate(ejemplos, 1)
    ]
