"""Genera el icono de la aplicación (PNG e ICO) sin dependencias del proyecto."""

from pathlib import Path
import sys

from PIL import Image, ImageDraw


AQUI = Path(__file__).resolve().parent
ESCALA = 4


def crear_icono(lado=1024):
    """Dibuja una insignia azul con cuatro barras ascendentes y la devuelve en RGBA."""
    s = lado * ESCALA
    imagen = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    mascara = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        (18 * ESCALA, 18 * ESCALA, s - 18 * ESCALA, s - 18 * ESCALA),
        radius=218 * ESCALA,
        fill=255,
    )
    degradado = Image.new("RGBA", (s, s))
    pixeles = degradado.load()
    for y in range(s):
        for x in range(s):
            t = (x + y) / (2 * (s - 1))
            pixeles[x, y] = (
                round(49 + (25 - 49) * t),
                round(112 + (68 - 112) * t),
                round(232 + (180 - 232) * t),
                255,
            )
    imagen.paste(degradado, (0, 0), mascara)
    dibujo = ImageDraw.Draw(imagen)
    # Brillo superior muy leve para dar volumen sin afectar la legibilidad.
    brillo = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(brillo).ellipse(
        (-220 * ESCALA, -520 * ESCALA, s + 220 * ESCALA, 430 * ESCALA),
        fill=(255, 255, 255, 26),
    )
    recorte_brillo = Image.composite(brillo, Image.new("RGBA", (s, s), (0, 0, 0, 0)), mascara)
    imagen = Image.alpha_composite(imagen, recorte_brillo)
    dibujo = ImageDraw.Draw(imagen)
    ancho, separacion = 112 * ESCALA, 68 * ESCALA
    inicio_x = (s - (4 * ancho + 3 * separacion)) // 2
    base_y = 800 * ESCALA
    alturas = (210, 330, 450, 570)
    for indice, alto in enumerate(alturas):
        x0 = inicio_x + indice * (ancho + separacion)
        dibujo.rounded_rectangle(
            (x0, base_y - alto * ESCALA, x0 + ancho, base_y),
            radius=56 * ESCALA,
            fill=(255, 255, 255, 255),
        )
    return imagen.resize((lado, lado), Image.Resampling.LANCZOS)


def main():
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI
    destino.mkdir(parents=True, exist_ok=True)
    grande = crear_icono(1024)
    grande.resize((512, 512), Image.Resampling.LANCZOS).save(destino / "icono.png")
    grande.resize((256, 256), Image.Resampling.LANCZOS).save(destino / "icono-256.png")
    grande.resize((64, 64), Image.Resampling.LANCZOS).save(destino / "icono-64.png")
    grande.save(
        destino / "icono.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"Icono generado en {destino}")


if __name__ == "__main__":
    main()
