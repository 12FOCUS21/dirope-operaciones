"""Composición vectorial compartida por escritorio, HTML y PDF; no importa Tkinter."""

from dataclasses import dataclass
from html import escape
from math import ceil
from textwrap import wrap
from sys import float_info

from .formato import numero


COLORES = {
    "texto": "#14243d",
    "suave": "#d1deee",
    "primario": "#164cca",
    "acento": "#08746c",
    "error": "#b32736",
    "superficie": "#ffffff",
    "fondo_resultado": "#e0f5ec",
}


@dataclass(frozen=True)
class Trazo:
    tipo: str
    puntos: tuple
    color: str = "texto"
    texto: str = ""
    tamano: int = 14
    ancla: str = "start"
    discontinuo: bool = False


def componer_grafico(grafico, ancho=900, decimales=4):
    """Devuelve dimensiones y trazos. La escala solo afecta a la representación."""
    ancho = max(680, ancho)
    trazos = []

    def texto(x, y, valor, color="texto", ancla="start", tamano=14):
        trazos.append(Trazo("texto", (x, y), color, str(valor), tamano, ancla))

    def linea(x1, y1, x2, y2, color="suave", discontinuo=False):
        trazos.append(Trazo("linea", (x1, y1, x2, y2), color, discontinuo=discontinuo))

    texto(18, 25, grafico.titulo, tamano=18)
    if grafico.tipo == "ishikawa":
        # Hasta seis categorías por panel; cada causa reserva sus propias líneas.
        # El efecto también determina la altura para que un texto largo no se recorte.
        texto(18, 49, "Categorías de análisis · causas posibles por verificar", "acento", tamano=13)
        efecto = wrap(grafico.efecto, 20)
        alto_efecto = 54 + len(efecto) * 18
        fin_espina = ancho - 205
        y = 85
        for inicio in range(0, len(grafico.grupos), 6):
            grupos = grafico.grupos[inicio : inicio + 6]
            columnas = (fin_espina - 32) / ceil(len(grupos) / 2)
            bloques = [
                (
                    wrap(categoria, max(10, int((columnas - 25) / 8))),
                    [wrap(causa, max(10, int((columnas * 0.72 - 12) / 7))) for causa in causas],
                )
                for categoria, causas in grupos
            ]
            alturas = [
                sum(len(c) * 18 + 12 for c in causas) + len(titulo) * 19 + 55
                for titulo, causas in bloques
            ]
            superior = max(140, alto_efecto / 2 + 12, *alturas[::2])
            inferior = max(140, alto_efecto / 2 + 12, *alturas[1::2])
            eje = y + superior
            linea(24, eje, ancho - 188, eje, "primario")
            linea(ancho - 198, eje - 6, ancho - 188, eje, "primario")
            linea(ancho - 198, eje + 6, ancho - 188, eje, "primario")
            for j, (titulo, causas) in enumerate(bloques):
                x = 24 + (j // 2) * columnas
                arriba_rama = j % 2 == 0
                alto_titulo = len(titulo) * 19 + 12
                titulo_y = y if arriba_rama else eje + inferior - alto_titulo
                trazos.append(
                    Trazo(
                        "rectangulo",
                        (x, titulo_y, x + columnas - 12, titulo_y + alto_titulo),
                        "suave",
                    )
                )
                extremo_y = titulo_y + alto_titulo + 8 if arriba_rama else titulo_y - 8
                extremo_x, union_x = x + columnas * 0.78, x + columnas * 0.97
                linea(extremo_x, extremo_y, union_x, eje, "acento")
                for k, contenido in enumerate(titulo):
                    texto(x + 7, titulo_y + 20 + k * 19, contenido, "texto", tamano=14)
                cursor = extremo_y + 24 if arriba_rama else eje + 32
                for causa in causas:
                    for contenido in causa:
                        texto(x + 6, cursor, contenido, tamano=13)
                        cursor += 18
                    rama_y = cursor - 14
                    fraccion = (rama_y - extremo_y) / (eje - extremo_y)
                    rama_x = extremo_x + fraccion * (union_x - extremo_x)
                    linea(x + 6, rama_y, rama_x, rama_y, "suave")
                    cursor += 12
            efecto_y = eje - alto_efecto / 2
            trazos.append(
                Trazo(
                    "rectangulo",
                    (ancho - 180, efecto_y, ancho - 18, efecto_y + alto_efecto),
                    "suave",
                )
            )
            texto(ancho - 168, efecto_y + 22, "EFECTO", "acento", tamano=12)
            for k, contenido in enumerate(efecto):
                texto(ancho - 168, efecto_y + 46 + k * 18, contenido, tamano=13)
            y = eje + inferior + 45
        texto(18, y, "Causas posibles: verificar con evidencia del proceso.", "acento")
        return ancho, y + 25, tuple(trazos)

    izquierda, derecha, arriba, base = 105, ancho - 95, 95, 320
    valores = [v for s in grafico.series if s.eje != "derecho" for v in s.valores]
    escala = max((abs(v) for v in valores), default=1) or 1
    minimo, maximo = min(valores, default=0) / escala, max(valores, default=1) / escala
    if grafico.tipo in ("pareto", "normal"):
        minimo = 0
    margen = (maximo - minimo) * 0.12 or 0.1
    limite = float_info.max / escala
    minimo = max(-limite, minimo - (margen if grafico.tipo == "control" else 0))
    maximo = min(limite, maximo + margen)
    if min(valores, default=0) >= 0:
        minimo = max(0, minimo)
    if grafico.eje_y == "Proporción (0–1)":
        maximo = min(1 / escala, maximo)

    def coordenada_y(valor, derecho=False):
        proporcion = valor / 100 if derecho else (valor / escala - minimo) / (maximo - minimo)
        return base - proporcion * (base - arriba)

    n = len(grafico.series[0].valores)
    xs = grafico.abscisas or tuple(range(n))
    minx, maxx = min(xs), max(xs)

    def coordenada_x(valor):
        if grafico.tipo == "pareto":
            return izquierda + (valor + 0.5) * (derecha - izquierda) / n
        return (
            izquierda + (valor - minx) / (maxx - minx) * (derecha - izquierda)
            if maxx != minx
            else (izquierda + derecha) / 2
        )

    texto(izquierda, 52, grafico.eje_y, tamano=13)
    for i in range(5):
        y = base - (base - arriba) * i / 4
        valor = (minimo + (maximo - minimo) * i / 4) * escala
        linea(izquierda, y, derecha, y)
        texto(izquierda - 9, y + 5, numero(valor, min(decimales, 4)), ancla="end", tamano=12)
        if grafico.tipo == "pareto":
            texto(derecha + 12, y + 5, f"{i * 25} %", "acento", tamano=12)
    if grafico.tipo == "pareto":
        texto(derecha, 52, "% acumulado", "acento", ancla="end", tamano=13)
    if grafico.tipo == "normal":
        inferior, superior = grafico.referencias[0][1], grafico.referencias[-1][1]
        dentro = [
            (coordenada_x(x), coordenada_y(y))
            for x, y in zip(xs, grafico.series[0].valores)
            if inferior <= x <= superior
        ]
        if len(dentro) >= 2:
            poligono = (
                dentro[0][0],
                base,
                *(v for punto in dentro for v in punto),
                dentro[-1][0],
                base,
            )
            trazos.append(Trazo("poligono", poligono, "fondo_resultado"))
    # La escala izquierda de Pareto es independiente de la escala porcentual.
    for j, serie in enumerate(grafico.series):
        color = (
            "error"
            if serie.estilo == "limite"
            else "acento"
            if serie.estilo == "centro" or serie.eje == "derecho"
            else "primario"
        )
        puntos = tuple(
            c
            for x, v in zip(xs, serie.valores)
            for c in (coordenada_x(x), coordenada_y(v, serie.eje == "derecho"))
        )
        if serie.estilo == "barras":
            mitad = (derecha - izquierda) / n * 0.34
            for x, y in zip(puntos[::2], puntos[1::2]):
                trazos.append(
                    Trazo("rectangulo", (x - mitad, y, x + mitad, coordenada_y(0)), color)
                )
        else:
            trazos.append(Trazo("polilinea", puntos, color, discontinuo=serie.estilo == "limite"))
            if serie.estilo == "linea" and grafico.tipo != "normal":
                for i, (x, y) in enumerate(zip(puntos[::2], puntos[1::2])):
                    alerta = i in grafico.alertas
                    trazos.append(
                        Trazo("circulo", (x, y, 5 if alerta else 3), "error" if alerta else color)
                    )
        texto(
            izquierda + j * (derecha - izquierda) / len(grafico.series),
            77,
            ("- - " if serie.estilo == "limite" else "● ") + serie.nombre,
            color,
            tamano=12,
        )
    salto = max(1, ceil(n / (12 if grafico.tipo != "pareto" else 16)))
    for i, x in enumerate(xs):
        if i % salto and i != n - 1:
            continue
        etiqueta = (
            numero(x, 1)
            if grafico.abscisas
            else str(i + 1)
            if grafico.tipo == "pareto"
            else grafico.etiquetas[i]
        )
        texto(coordenada_x(x), base + 22, etiqueta, ancla="middle", tamano=12)
    alto = base + 48
    for contenido in wrap(grafico.eje_x, int((ancho - 40) / 7)):
        texto(18, alto, contenido, tamano=13)
        alto += 19
    if grafico.tipo == "pareto":
        for i, etiqueta in enumerate(grafico.etiquetas, 1):
            for contenido in wrap(f"{i}. {etiqueta}", int((ancho - 40) / 7)):
                texto(18, alto, contenido, tamano=13)
                alto += 18
    for nombre, valor in grafico.referencias:
        if minx <= valor <= maxx:
            x = coordenada_x(valor)
            linea(x, arriba, x, base, "acento" if nombre == "Media" else "error", True)
        texto(
            18,
            alto,
            f"{nombre}: z = {numero(valor, decimales)}"
            + (" (fuera del área mostrada)" if not minx <= valor <= maxx else ""),
            tamano=13,
        )
        alto += 19
    if grafico.tipo == "control":
        for contenido in wrap(
            "LCI: límite inferior · LC: línea central · LCS: límite superior",
            int((ancho - 40) / 7),
        ):
            texto(18, alto, contenido, tamano=13)
            alto += 19
        lista = ", ".join(str(i + 1) for i in grafico.alertas) or "ninguna"
        for contenido in wrap("● Fuera de límites: " + lista, int((ancho - 40) / 7)):
            texto(18, alto, contenido, "error" if grafico.alertas else "acento", tamano=13)
            alto += 19
    if grafico.tipo == "normal":
        for contenido in wrap(
            "El sombreado identifica la parte visible dentro de las especificaciones LIE–LSE.",
            int((ancho - 40) / 7),
        ):
            texto(18, alto, contenido, "acento", tamano=13)
            alto += 19
    return ancho, alto + 12, tuple(trazos)


def grafico_svg(grafico, decimales=4):
    """SVG autocontenido con título accesible y textos escapados."""
    ancho, alto, trazos = componer_grafico(grafico, decimales=decimales)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" role="img" '
        f'aria-label="{escape(grafico.titulo)}" style="width:100%;min-width:680px;background:white">',
        f"<title>{escape(grafico.titulo)}</title>",
    ]
    for t in trazos:
        color, p = COLORES[t.color], t.puntos
        discontinua = ' stroke-dasharray="6 4"' if t.discontinuo else ""
        if t.tipo == "texto":
            partes.append(
                f'<text x="{p[0]}" y="{p[1]}" fill="{color}" font-family="sans-serif" '
                f'font-size="{t.tamano}" text-anchor="{t.ancla}">{escape(t.texto)}</text>'
            )
        elif t.tipo == "rectangulo":
            partes.append(
                f'<rect x="{p[0]}" y="{p[1]}" width="{p[2] - p[0]}" height="{p[3] - p[1]}" fill="{color}"/>'
            )
        elif t.tipo == "circulo":
            partes.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="{p[2]}" fill="{color}"/>')
        elif t.tipo == "poligono":
            puntos = " ".join(f"{x},{y}" for x, y in zip(p[::2], p[1::2]))
            partes.append(f'<polygon points="{puntos}" fill="{color}"/>')
        else:
            puntos = " ".join(f"{x},{y}" for x, y in zip(p[::2], p[1::2]))
            partes.append(
                f'<polyline points="{puntos}" fill="none" stroke="{color}" stroke-width="2"{discontinua}/>'
            )
    return "".join(partes) + "</svg>"
