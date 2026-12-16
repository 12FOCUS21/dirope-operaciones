"""Entrada local. No necesita instalar el paquete ni descargar bibliotecas."""

import argparse
import logging
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))


def main():
    """Selecciona el diagnóstico, la prueba de interfaz o la sesión normal."""
    parser = argparse.ArgumentParser(description="DIROPE Calc: aplicación local de productividad")
    parser.add_argument(
        "--comprobar-interfaz",
        action="store_true",
        help="Carga y calcula todos los ejemplos y cierra la ventana",
    )
    parser.add_argument(
        "--diagnostico",
        action="store_true",
        help="Muestra versiones y rutas para soporte, sin abrir ventanas ni modificar datos",
    )
    opciones = parser.parse_args()

    # El diagnóstico también debe funcionar si el equipo no tiene Tk instalado.
    if opciones.diagnostico:
        from dirope.diagnostico import informacion_entorno

        print(informacion_entorno())
        return

    from dirope.historial import carpeta_local

    carpeta = carpeta_local()
    carpeta.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=carpeta / "registro.log",
        encoding="utf-8",
        level=logging.ERROR,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    if opciones.comprobar_interfaz:
        from dirope.interfaz.comprobacion import comprobar_interfaz

        comprobar_interfaz()
    else:
        from dirope.interfaz.ventana import ejecutar

        ejecutar(carpeta)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.exception("No se pudo iniciar o verificar la aplicación")
        print(
            "No se pudo iniciar DIROPE Calc. Revisa Python/Tkinter y el archivo registro.log.",
            file=sys.stderr,
        )
        raise
