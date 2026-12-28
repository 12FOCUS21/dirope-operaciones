"""Crea un ZIP portable conservando el nombre de carpeta indicado."""

from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    origen = Path(sys.argv[1]).resolve()
    destino = Path(sys.argv[2]).resolve()
    nombre = sys.argv[3] if len(sys.argv) > 3 else origen.name
    destino.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destino, "w", compression=ZIP_DEFLATED, compresslevel=6) as zf:
        for ruta in sorted(origen.rglob("*")):
            if ruta.is_file():
                arcname = f"{nombre}/{ruta.relative_to(origen).as_posix()}"
                zf.write(ruta, arcname)
    print(f"{destino} ({destino.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
