"""Comparaciones y despejes sobre los modelos de productividad y capacidad."""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import ceil

from .. import nucleo as n
from ..formato import numero_formula as numero, unidad_cociente
from ..modelos import Paso, Resultado
from .campos import MODOS


def validar_modo(datos, modulo):
    modo = datos.get("modo")
    if not isinstance(modo, str) or modo not in MODOS[modulo]:
        raise ValueError("Selecciona un cálculo disponible.")
    return modo


def texto(datos, clave, etiqueta):
    valor = str(datos.get(clave, "")).strip()
    if not valor:
        raise ValueError(f"Indica {etiqueta}.")
    return valor


def diferencias(titulo, antes, despues, unidad, *, auxiliar=False):
    delta = despues - antes
    pasos = [
        Paso(
            f"Diferencia de {titulo}",
            "Resta el valor inicial al final. Conserva la unidad de la magnitud comparada.",
            "Δ = final − inicial",
            f"{numero(despues, 8)} − {numero(antes, 8)}",
            delta,
            unidad,
            auxiliar,
        )
    ]
    if antes > 0:
        pasos.append(
            Paso(
                f"Cambio de {titulo}",
                "Divide la diferencia entre el valor inicial y multiplica por 100.",
                "Δ% = (final − inicial) / inicial × 100",
                f"({numero(despues, 8)} − {numero(antes, 8)}) / {numero(antes, 8)} × 100",
                n.cambio_pct(antes, despues),
                "%",
                auxiliar,
            )
        )
    return pasos


def factor_flexible(datos):
    """Resuelve un factor según el objetivo y las unidades elegidas."""
    modo = validar_modo(datos, "un_factor")
    salida = texto(datos, "unidad_salida", "la unidad de producción")
    recurso = texto(datos, "unidad_recurso", "la unidad del recurso")
    unidad = unidad_cociente(salida, recurso)
    if modo == "Comparar conformidad":
        return comparar_conformidad(datos, salida, recurso)
    if modo in ("Producción requerida", "Recurso requerido"):
        p = n.validar_numero(
            datos.get("ritmo", ""), f"Productividad ({unidad})", modo == "Recurso requerido"
        )
        if modo == "Producción requerida":
            i = n.validar_numero(datos.get("insumo_antes", ""), "Recurso", True)
            paso = Paso(
                modo,
                "Multiplica la producción por unidad de recurso por la cantidad de recurso disponible.",
                "Q = P × I",
                f"{numero(p, 8)} × {numero(i, 8)}",
                n.finito(p * i),
                salida,
            )
        else:
            q = n.validar_numero(datos.get("antes", ""), "Producción")
            paso = Paso(
                modo,
                "Divide la producción objetivo entre lo que se produce por cada unidad de recurso.",
                "I = Q / P",
                f"{numero(q, 8)} / {numero(p, 8)}",
                n.productividad(q, p),
                recurso,
            )
        return Resultado(
            (paso,), "El resultado usa la productividad indicada.", (paso,), principal=paso
        )
    comparar = modo == "Comparar escenarios"
    pasos = []
    valores = []
    for sufijo, nombre in (
        (("antes", "Inicial"), ("despues", "Final")) if comparar else (("antes", "Único"),)
    ):
        q = n.validar_numero(datos.get(sufijo, ""), f"Producción · {nombre}")
        i = n.validar_numero(datos.get(f"insumo_{sufijo}", ""), f"Recurso · {nombre}", True)
        p = n.productividad(q, i)
        valores.append((q, i, p))
        pasos.append(
            Paso(
                f"Productividad · {nombre}",
                "Divide la producción entre el recurso usado en el mismo escenario.",
                "P = Q / I",
                f"{numero(q, 8)} / {numero(i, 8)}",
                p,
                unidad,
            )
        )
    if comparar:
        for indice, titulo, medida in (
            (2, "productividad", unidad),
            (0, "producción", salida),
            (1, "recurso", recurso),
        ):
            pasos.extend(
                diferencias(
                    titulo, valores[0][indice], valores[1][indice], medida, auxiliar=indice != 2
                )
            )
    indicadores = tuple(paso for paso in pasos if not paso.auxiliar)
    mensaje = "Productividad por unidad del recurso."
    if comparar and 0 in valores[0]:
        mensaje += " La variación porcentual de una magnitud con base cero queda indefinida."
    return Resultado(
        tuple(pasos),
        mensaje,
        indicadores,
        tuple((nombre, valor[2]) for nombre, valor in zip(("Inicial", "Final"), valores))
        if comparar
        else (),
        unidad,
        "Productividad por escenario",
        principal=indicadores[-1],
    )


def comparar_conformidad(datos, salida, recurso):
    pasos, valores = [], []
    # «Conforme» califica la magnitud, no cambia su unidad ni exige concordancia con un símbolo.
    unidad = unidad_cociente(salida, recurso)
    medida = datos.get("medida_calidad", "Cantidad")
    if medida not in ("%", "Cantidad"):
        raise ValueError("Selecciona Cantidad o % como medida de no conformes.")
    es_porcentaje = medida == "%"
    for clave, nombre in (("antes", "Inicial"), ("despues", "Final")):
        cantidad = n.validar_numero(datos.get(clave, ""), f"Producción · {nombre}", True)
        defecto = n.validar_numero(datos.get(f"defecto_{clave}", ""), f"No conformes · {nombre}")
        insumo = n.validar_numero(datos.get(f"insumo_{clave}", ""), f"Recurso · {nombre}", True)
        if es_porcentaje:
            conformes = n.unidades_buenas(cantidad, defecto)
            formula = "Q conforme = Q × (1 − defectos / 100)"
            sustitucion = f"{numero(cantidad, 8)} × (1 − {numero(defecto, 8)} / 100)"
            explicacion = "Convierte el porcentaje de no conformes en proporción y aplica la parte restante a la producción."
        else:
            if defecto > cantidad:
                raise ValueError(
                    f"Los no conformes superan la producción del escenario {nombre.lower()}."
                )
            conformes = cantidad - defecto
            formula = "Q conforme = Q − defectos"
            sustitucion = f"{numero(cantidad, 8)} − {numero(defecto, 8)}"
            explicacion = "Resta las unidades no conformes de la producción total del escenario."
        tasa = conformes / cantidad * 100
        productividad = n.productividad(conformes, insumo)
        pasos.extend(
            (
                Paso(
                    f"Producción conforme · {nombre}",
                    explicacion,
                    formula,
                    sustitucion,
                    conformes,
                    salida,
                ),
                Paso(
                    f"Conformidad · {nombre}",
                    "Expresa como porcentaje la parte de la producción que sí cumple.",
                    "Q conforme / Q × 100",
                    f"{numero(conformes, 8)} / {numero(cantidad, 8)} × 100",
                    tasa,
                    "%",
                ),
                Paso(
                    f"Productividad conforme · {nombre}",
                    "Usa solo la producción conforme en el numerador y todo el recurso utilizado en el denominador.",
                    "P = Q conforme / I",
                    f"{numero(conformes, 8)} / {numero(insumo, 8)}",
                    productividad,
                    unidad,
                ),
            )
        )
        valores.append((nombre, tasa, productividad))
    _, tasa_antes, p_antes = valores[0]
    _, tasa_despues, p_despues = valores[1]
    puntos = Paso(
        "Cambio de conformidad",
        "Resta dos porcentajes. Por ejemplo, pasar de 94 % a 98 % son 4 puntos porcentuales.",
        "Tasa final − tasa inicial",
        f"{numero(tasa_despues, 8)} − {numero(tasa_antes, 8)}",
        tasa_despues - tasa_antes,
        "puntos porcentuales",
    )
    pasos.append(puntos)
    pasos.extend(diferencias("productividad conforme", p_antes, p_despues, unidad))
    mensaje = "La productividad se calcula con la producción conforme."
    if p_antes == 0:
        mensaje += " Su variación porcentual queda indefinida porque la base es cero."
    return Resultado(
        tuple(pasos),
        mensaje,
        (pasos[2], pasos[5], puntos, pasos[-1]),
        tuple((nombre, p) for nombre, _, p in valores),
        unidad,
        "Productividad conforme",
        principal=pasos[-1],
    )


def fraccion_decimal(valor):
    """Representa exactamente una entrada numérica ya validada."""
    decimal = n.decimal_exacto(valor, "Dato numérico")
    return Fraction(decimal) if float(decimal) else Fraction(0)


def mostrar_exacto(fraccion):
    """Conserva todos los dígitos de una fracción con expansión decimal finita."""
    with localcontext() as contexto:
        contexto.prec = fraccion.numerator.bit_length() + fraccion.denominator.bit_length()
        valor = (Decimal(fraccion.numerator) / Decimal(fraccion.denominator)).normalize()
        return (
            format(valor, ",f" if -6 <= valor.adjusted() < 12 else "e")
            .replace(",", "\u00a0")
            .replace("-", "−")
        )


def valor_aproximado(fraccion):
    try:
        resultado = float(fraccion)
    except OverflowError:
        raise ValueError(
            "Los valores son demasiado grandes para calcular. Reduce su magnitud."
        ) from None
    if fraccion and not resultado:
        raise ValueError(
            "El resultado es demasiado pequeño para representarlo sin perder su valor."
        )
    return resultado


def capacidad_flexible(datos):
    """Convierte la meta de producción en horas de trabajo y personal requerido."""
    modo = validar_modo(datos, "capacidad")
    entrada_actual = datos.get("actual", "")
    actual = (
        n.validar_numero(entrada_actual, "Producción actual")
        if modo != "Meta directa" or str(entrada_actual).strip()
        else None
    )
    p = n.validar_numero(datos.get("productividad", ""), "Productividad laboral", True)
    jornada = n.validar_numero(datos.get("horas", ""), "Horas por persona", True)
    unidad = texto(datos, "unidad_salida", "la unidad de producción")
    periodo = texto(datos, "periodo", "el período")
    medida = unidad_cociente(unidad, periodo)
    actual_exacto = fraccion_decimal(entrada_actual) if actual is not None else None
    p_exacto = fraccion_decimal(datos["productividad"])
    jornada_exacta = fraccion_decimal(datos["horas"])
    p_texto, jornada_texto = mostrar_exacto(p_exacto), mostrar_exacto(jornada_exacta)
    actual_texto = mostrar_exacto(actual_exacto) if actual_exacto is not None else None
    if modo == "Meta directa":
        meta = n.validar_numero(datos.get("meta", ""), "Meta")
        meta_exacta = fraccion_decimal(datos["meta"])
        paso_meta = Paso(
            "Meta de producción",
            "Usa la demanda indicada para ese período; no se calcula un crecimiento.",
            "Meta = demanda",
            mostrar_exacto(meta_exacta),
            meta,
            medida,
        )
    else:
        n.validar_numero(datos.get("crecimiento", ""), "Crecimiento (%)", admitir_negativo=True)
        crecimiento_exacto = fraccion_decimal(datos["crecimiento"])
        if crecimiento_exacto < -100:
            raise ValueError("El crecimiento no puede ser inferior a −100 %.")
        meta_exacta = actual_exacto * (1 + crecimiento_exacto / 100)
        meta = valor_aproximado(meta_exacta)
        paso_meta = Paso(
            "Meta de producción",
            "Convierte el cambio porcentual en un factor y aplícalo a la producción actual.",
            "Meta = Q × (1 + g / 100)",
            f"{actual_texto} × (1 + ({mostrar_exacto(crecimiento_exacto)}) / 100)",
            meta,
            medida,
        )
    h = n.horas_necesarias(meta, p)
    n.personas_necesarias(h, jornada)
    capacidad_persona = p_exacto * jornada_exacta
    necesarios = ceil(meta_exacta / capacidad_persona)
    meta_texto = mostrar_exacto(meta_exacta)
    horas = Paso(
        "Horas-persona requeridas",
        "Divide la meta entre la producción por hora-persona para obtener las horas del equipo.",
        "H = Meta / P",
        f"{meta_texto} / {p_texto}",
        h,
        "h-persona",
    )
    personal = Paso(
        "Personal necesario",
        "Se aplica el techo con los valores exactos, sin usar las horas redondeadas.",
        "N = techo(Meta / (P × jornada))",
        f"techo({meta_texto} / ({p_texto} × {jornada_texto}))",
        necesarios,
        "personas",
    )
    pasos = []
    if actual is not None:
        pasos.append(
            Paso(
                "Producción de referencia",
                "Es la producción registrada, no una estimación de la plantilla.",
                "Q = producción actual",
                actual_texto,
                actual,
                medida,
            )
        )
    pasos.extend(
        (
            paso_meta,
            Paso(
                "Productividad laboral",
                "Usa el ritmo indicado, que se supone constante durante el período.",
                "P = ritmo indicado",
                p_texto,
                p,
                unidad_cociente(unidad, "h-persona"),
            ),
            horas,
            personal,
        )
    )
    indicadores = [paso_meta, horas, personal]
    equipo = str(datos.get("plantilla", "")).strip()
    serie = ()
    if actual is not None:
        h_adicionales = valor_aproximado((meta_exacta - actual_exacto) / p_exacto)
        pasos.append(
            Paso(
                "Cambio de horas-persona",
                "Convierte la diferencia entre la meta y la producción actual en horas de trabajo.",
                "ΔH = (Meta − Q) / P",
                f"({meta_texto} − {actual_texto}) / {p_texto}",
                h_adicionales,
                "h-persona",
                auxiliar=bool(equipo),
            )
        )
    if equipo:
        plantilla = n.validar_numero(equipo, "Plantilla disponible")
        plantilla_exacta = fraccion_decimal(equipo)
        if plantilla_exacta.denominator != 1:
            raise ValueError("La plantilla disponible debe ser un número entero.")
        disponible = n.finito(plantilla * jornada * p)
        saldo = necesarios - int(plantilla_exacta)
        paso_saldo = Paso(
            "Personal adicional (+) o excedente (−)",
            "Resta la plantilla declarada del personal necesario: signo positivo indica faltantes.",
            "N necesario − N disponible",
            f"{necesarios} − {int(plantilla_exacta)}",
            saldo,
            "personas",
        )
    elif actual is not None:
        disponible = actual
        n.finito((meta - actual) / p / jornada)
        saldo = ceil((meta_exacta - actual_exacto) / capacidad_persona)
        paso_saldo = Paso(
            "Personal adicional (+) o excedente (−)",
            "Respecto de la producción actual, a ritmo constante. El techo se aplica también si el cambio es negativo.",
            "techo((Meta − Q) / (P × jornada))",
            f"techo(({meta_texto} − {actual_texto}) / ({p_texto} × {jornada_texto}))",
            saldo,
            "personas",
        )
    if equipo or actual is not None:
        base = Paso(
            "Capacidad disponible" if equipo else "Producción de referencia",
            "Multiplica las personas disponibles por su jornada individual y su productividad."
            if equipo
            else "",
            "N disponible × jornada × P" if equipo else "Q actual",
            f"{mostrar_exacto(plantilla_exacta)} × {jornada_texto} × {p_texto}"
            if equipo
            else actual_texto,
            disponible,
            medida,
        )
        if equipo:
            pasos.append(base)
        pasos.append(paso_saldo)
        indicadores.append(paso_saldo)
        serie = ((base.titulo, disponible), ("Demanda", meta))
    if modo == "Meta directa" and actual is not None and actual > 0:
        pasos.extend(diferencias("producción", actual, meta, medida, auxiliar=True))
    mensaje = "El personal necesario se redondea hacia arriba para cubrir la meta completa."
    if not equipo and actual is not None:
        mensaje += " El personal adicional se estima a partir del cambio de producción, no de una plantilla observada."
    return Resultado(
        tuple(pasos),
        mensaje,
        tuple(indicadores),
        serie,
        medida,
        "Capacidad y demanda",
        principal=paso_saldo if equipo or actual is not None else personal,
    )


def multifactor_flexible(datos):
    """Compara costos por escenario o calcula el valor producido por calidad."""
    modo = validar_modo(datos, "multifactor")
    salida = texto(datos, "unidad_salida", "la unidad de producción")
    moneda = texto(datos, "moneda", "la moneda común")
    unidad_multifactor = unidad_cociente(salida, moneda)
    filas = datos.get("insumos", ())
    if modo == "Valor por calidad":
        horas = n.validar_numero(datos.get("horas_calidad", ""), "Horas-persona", True)
        if not filas:
            raise ValueError("Añade al menos una categoría.")
        pasos = []
        for fila in filas:
            nombre = texto(fila, "nombre", "el nombre de la categoría")
            q = n.validar_numero(fila.get("cantidad", ""), f"Cantidad de {nombre}")
            precio = n.validar_numero(fila.get("precio", ""), f"Valor unitario de {nombre}")
            pasos.append(
                Paso(
                    f"Valor · {nombre}",
                    "Multiplica la cantidad de esta categoría por el valor de una unidad.",
                    "V = cantidad × valor unitario",
                    f"{numero(q, 8)} × {numero(precio, 8)}",
                    n.finito(q * precio),
                    moneda,
                )
            )
        total = n.finito(sum(paso.resultado for paso in pasos))
        valor = Paso(
            "Valor total",
            "Suma los valores de todas las categorías en la misma moneda.",
            "V = Σ Vᵢ",
            " + ".join(numero(p.resultado, 8) for p in pasos),
            total,
            moneda,
        )
        productividad = Paso(
            "Productividad económica",
            "Divide el valor total entre la suma de las horas trabajadas por el equipo.",
            "P = V / horas-persona",
            f"{numero(total, 8)} / {numero(horas, 8)}",
            n.productividad(total, horas),
            unidad_cociente(moneda, "h-persona"),
        )
        return Resultado(
            tuple([*pasos, valor, productividad]),
            "Este indicador mide valor por hora-persona, no unidades físicas ni utilidad.",
            (valor, productividad),
            serie=tuple((p.titulo.removeprefix("Valor · "), p.resultado) for p in pasos),
            unidad_grafico=moneda,
            titulo_grafico="Valor producido por categoría",
            principal=productividad,
        )
    comparar = modo == "Comparar alternativas"
    escenarios = (
        [("Inicial", "produccion"), ("Alternativa", "produccion_final")]
        if comparar
        else [("Base", "produccion")]
    )
    if comparar and (
        str(datos.get("produccion_otra", "")).strip()
        or any(fila.get("escenario") == "Alternativa 2" for fila in filas)
    ):
        escenarios.append(("Alternativa 2", "produccion_otra"))
    pasos, indicadores, productividades, costos, composicion = [], [], [], [], []
    for escenario, campo in escenarios:
        q = n.validar_numero(datos.get(campo, ""), f"Producción · {escenario}")
        recursos = [
            fila for fila in filas if not comparar or fila.get("escenario", "Inicial") == escenario
        ]
        if not recursos:
            raise ValueError(f"Añade insumos al escenario {escenario}.")
        partidas, horas, costo_laboral = [], [], []
        total_exacto = Fraction(0)
        for fila in recursos:
            nombre = texto(fila, "nombre", "el nombre del recurso")
            moneda_fila = str(fila.get("moneda", "")).strip()
            if moneda_fila and moneda_fila.casefold() != moneda.casefold():
                raise ValueError(f"{nombre}: usa la moneda común {moneda}.")
            costo_exacto, sustitucion = _costo_fila_exacto(fila)
            total_exacto += costo_exacto
            costo = valor_aproximado(costo_exacto)
            partidas.append((nombre, costo))
            directo = bool(str(fila.get("directo", "")).strip())
            formula = "Cᵢ = directo" if directo else "Cᵢ = cantidad × precio unitario"
            explicacion = (
                "Usa el costo total registrado para este insumo."
                if directo
                else "Multiplica la cantidad del insumo por el costo de una unidad."
            )
            pasos.append(
                Paso(
                    f"Costo · {escenario} · {nombre}",
                    explicacion,
                    formula,
                    sustitucion,
                    costo,
                    moneda,
                    auxiliar=True,
                )
            )
            if fila.get("es_laboral"):
                unidad_laboral = str(fila.get("unidad", "")).strip().casefold()
                if unidad_laboral and unidad_laboral not in (
                    "h",
                    "hora",
                    "horas",
                    "h-persona",
                    "horas-persona",
                ):
                    raise ValueError(f"{nombre}: las filas laborales deben usar horas-persona.")
                horas.append(
                    n.validar_numero(fila.get("cantidad", ""), f"Horas-persona de {nombre}")
                )
                costo_laboral.append(costo_exacto)
        total = valor_aproximado(total_exacto)
        if total <= 0:
            raise ValueError(
                f"{escenario}: el costo total es 0. Revisa que al menos un insumo tenga un costo mayor que 0."
            )
        # Mantén los importes decimales exactos hasta obtener el indicador de cada opción.
        productividad = valor_aproximado(fraccion_decimal(datos[campo]) / total_exacto)
        costos.append(total)
        productividades.append(productividad)
        pasos.append(
            Paso(
                f"Costo total · {escenario}",
                "Suma los costos de este escenario. El detalle muestra cómo se obtuvo cada partida.",
                "C = Σ Cᵢ",
                " + ".join(numero(c, 8) for _, c in partidas),
                total,
                moneda,
            )
        )
        indicadores.append(pasos[-1])
        pasos.append(
            Paso(
                f"Productividad · {escenario}",
                "Divide la producción entre el costo conjunto de todos los insumos del escenario.",
                "PM = Q / C",
                f"{numero(q, 8)} / {numero(total, 8)}",
                productividad,
                unidad_multifactor,
            )
        )
        indicadores.append(pasos[-1])
        for nombre, costo in partidas:
            pasos.append(
                Paso(
                    f"Participación · {escenario} · {nombre}",
                    "Expresa el costo de este insumo como porcentaje del costo total.",
                    "Participación = Cᵢ / C × 100",
                    f"{numero(costo, 8)} / {numero(total, 8)} × 100",
                    costo / total * 100,
                    "%",
                    auxiliar=True,
                )
            )
        composicion = partidas
        if horas:
            horas_totales = n.finito(sum(horas))
            if horas_totales <= 0:
                raise ValueError(
                    f"{escenario}: las horas de trabajo suman 0. Escribe horas mayores que 0 o desmarca las filas que no son trabajo."
                )
            for etiqueta, formula, denominador, unidad, por_hora in (
                (
                    "Productividad laboral por hora",
                    "PL = Q / horas-persona",
                    horas_totales,
                    unidad_cociente(salida, "h-persona"),
                    True,
                ),
                (
                    "Productividad por costo laboral",
                    "PL por costo = Q / costo laboral",
                    valor_aproximado(sum(costo_laboral)),
                    unidad_cociente(salida, moneda),
                    False,
                ),
            ):
                if denominador > 0:
                    explicacion = (
                        "Divide la producción entre las horas-persona de trabajo, sin incluir otros insumos."
                        if por_hora
                        else "Divide la producción entre el costo de la mano de obra, no entre las horas ni el costo total."
                    )
                    pasos.append(
                        Paso(
                            f"{etiqueta} · {escenario}",
                            explicacion,
                            formula,
                            f"{numero(q, 8)} / {numero(denominador, 8)}",
                            n.productividad(q, denominador),
                            unidad,
                            auxiliar=comparar and not por_hora,
                        )
                    )
                    if not comparar or (por_hora and escenario == "Inicial"):
                        indicadores.append(pasos[-1])
    if comparar:
        for indice, (nombre, _) in enumerate(escenarios[1:], 1):
            pasos.extend(
                diferencias(f"costo · {nombre}", costos[0], costos[indice], moneda, auxiliar=True)
            )
            cambios = diferencias(
                f"productividad · {nombre}",
                productividades[0],
                productividades[indice],
                unidad_multifactor,
            )
            pasos.extend(cambios)
            indicadores.append(cambios[-1])
        mayor = max(productividades)
        mejores = [nombre for (nombre, _), p in zip(escenarios, productividades) if p == mayor]
        mensaje = "Mayor productividad con los costos incluidos: " + ", ".join(mejores) + "."
        if productividades[0] == 0:
            mensaje += (
                " La variación porcentual de productividad queda indefinida porque la base es cero."
            )
        return Resultado(
            tuple(pasos),
            mensaje,
            tuple(indicadores),
            tuple((e[0], p) for e, p in zip(escenarios, productividades)),
            unidad_multifactor,
            "Productividad por escenario",
            principal=indicadores[-1] if len(escenarios) == 2 else None,
        )
    composicion.sort(key=lambda partida: partida[1], reverse=True)
    if len(composicion) > 5:
        composicion = [*composicion[:4], ("Otros insumos", sum(c for _, c in composicion[4:]))]
    return Resultado(
        tuple(pasos),
        "La composición muestra cuánto representa cada recurso en el costo total.",
        tuple(indicadores),
        tuple(composicion),
        moneda,
        "Composición de insumos",
        "composicion",
        principal=indicadores[1],
    )


def costo_fila(fila):
    """Entrega a la vista previa el mismo costo utilizado en el detalle."""
    costo, sustitucion = _costo_fila_exacto(fila)
    return valor_aproximado(costo), sustitucion


def _costo_fila_exacto(fila):
    directo = str(fila.get("directo", "")).strip()
    if directo:
        if str(fila.get("precio", "")).strip():
            raise ValueError("Indica costo directo o precio unitario en cada fila.")
        if str(fila.get("cantidad", "")).strip():
            n.validar_numero(fila["cantidad"], "Cantidad")
        costo = n.validar_numero(directo, "Costo directo")
        return fraccion_decimal(directo), numero(costo, 8)
    cantidad = n.validar_numero(fila.get("cantidad", ""), "Cantidad")
    precio = n.validar_numero(fila.get("precio", ""), "Costo unitario")
    costo = fraccion_decimal(fila["cantidad"]) * fraccion_decimal(fila["precio"])
    return costo, f"{numero(cantidad, 8)} × {numero(precio, 8)}"
