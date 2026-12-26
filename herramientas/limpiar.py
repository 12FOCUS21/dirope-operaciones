"""Elimina cachés regenerables del proyecto; --web retira también el sitio construido."""

import argparse
import os
from pathlib import Path
import shutil

RAIZ = Path(__file__).resolve().parents[1]


def candidatos(raiz, *, web=False):
    """Busca solo en el código propio, sin recorrer dependencias ni materiales locales."""
    raiz = Path(raiz).resolve()
    rutas = [raiz / "__pycache__", raiz / ".ruff_cache"]
    for nombre in ("src", "pruebas", "herramientas"):
        for carpeta, directorios, _ in os.walk(raiz / nombre, followlinks=False):
            continuar = []
            for nombre_dir in directorios:
                ruta = Path(carpeta) / nombre_dir
                if ruta.is_symlink() or not ruta.resolve().is_relative_to(raiz):
                    continue
                if nombre_dir == "__pycache__":
                    rutas.append(ruta)
                else:
                    continuar.append(nombre_dir)
            directorios[:] = continuar
    if web:
        rutas.append(raiz / "build" / "web")
    return tuple(
        ruta
        for ruta in rutas
        if ruta.is_dir() and not ruta.is_symlink() and ruta.resolve().is_relative_to(raiz)
    )


def limpiar(raiz, *, web=False):
    rutas = candidatos(raiz, web=web)
    for ruta in rutas:
        shutil.rmtree(ruta)
    return rutas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web", action="store_true", help="Eliminar también build/web.")
    parser.add_argument("--ver", action="store_true", help="Mostrar las rutas sin eliminarlas.")
    opciones = parser.parse_args()
    rutas = candidatos(RAIZ, web=opciones.web) if opciones.ver else limpiar(RAIZ, web=opciones.web)
    for ruta in rutas:
        print(ruta.relative_to(RAIZ))
    print(f"{len(rutas)} carpetas {'regenerables' if opciones.ver else 'eliminadas'}.")
