"""Crea un ZIP portable conservando el nombre de carpeta indicado."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile


def crear_zip(origen, destino, nombre=None):
    """Crea una entrega atómica; rechaza rutas ambiguas y destinos dentro del origen."""
    origen = Path(origen).resolve(strict=True)
    destino = Path(destino).resolve()
    nombre = origen.name if nombre is None else nombre
    if not origen.is_dir():
        raise ValueError("El origen debe ser una carpeta.")
    if not nombre or nombre in (".", "..") or any(c in nombre for c in "/\\:\0"):
        raise ValueError("El nombre de carpeta del ZIP no es válido.")
    if destino == origen or origen in destino.parents:
        raise ValueError("El ZIP debe guardarse fuera de la carpeta de origen.")
    rutas = sorted(r for r in origen.rglob("*") if r.is_file())
    if not rutas:
        raise ValueError("La carpeta portable está vacía.")
    if any(r.is_symlink() or origen not in r.resolve().parents for r in rutas):
        raise ValueError("La carpeta contiene enlaces a archivos externos.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = None
    try:
        with NamedTemporaryFile(dir=destino.parent, suffix=".zip", delete=False) as archivo:
            temporal = Path(archivo.name)
        with ZipFile(temporal, "w", compression=ZIP_DEFLATED, compresslevel=6) as zf:
            for ruta in rutas:
                arcname = f"{nombre}/{ruta.relative_to(origen).as_posix()}"
                zf.write(ruta, arcname)
        os.replace(temporal, destino)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
    return destino


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origen", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("nombre", nargs="?")
    args = parser.parse_args()
    destino = crear_zip(args.origen, args.destino, args.nombre)
    print(f"{destino} ({destino.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
