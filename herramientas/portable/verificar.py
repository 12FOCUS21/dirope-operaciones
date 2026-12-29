"""Comprueba los ejecutables sin tocar la biblioteca personal ni abrir diálogos."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def verificar(ejecutable, *, prefijo=(), timeout=240):
    """Exige diagnóstico y recorrido real; captura el resultado con límite de tiempo."""
    ejecutable = Path(ejecutable).resolve(strict=True)
    with TemporaryDirectory(prefix="dirope-prueba-") as temporal:
        raiz = Path(temporal)
        archivo = raiz / "diagnostico.txt"
        entorno = os.environ.copy()
        entorno.update(
            XDG_DATA_HOME=str(raiz / "datos"),
            LOCALAPPDATA=str(raiz / "datos"),
            DIROPE_DIAGNOSTICO_ARCHIVO=str(archivo),
            PYTHONUTF8="1",
            PYTHONIOENCODING="utf-8",
        )
        comando = [*prefijo, str(ejecutable)]
        diagnostico = subprocess.run(
            [*comando, "--diagnostico"],
            env=entorno,
            cwd=raiz,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=True,
        )
        texto = archivo.read_text(encoding="utf-8") if archivo.exists() else diagnostico.stdout
        if "Python: " not in texto or "DIROPE Calc" not in texto:
            raise ValueError("El ejecutable no entregó el diagnóstico esperado.")
        recorrido = subprocess.run(
            [*comando, "--comprobar-interfaz"],
            env=entorno,
            cwd=raiz,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=True,
        )
        # Los EXE de Windows sin consola no tienen stdout, pero deben terminar con código 0.
        errores = list((raiz / "datos").rglob("registro.log"))
        if not errores:
            raise ValueError("El recorrido no creó su registro de verificación aislado.")
        if any(r.stat().st_size for r in errores):
            raise ValueError("El recorrido dejó errores en registro.log.")
        return texto, recorrido.stdout


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ejecutable", type=Path)
    args = parser.parse_args()
    diagnostico, recorrido = verificar(args.ejecutable)
    print(diagnostico)
    print(recorrido or "Recorrido gráfico completado; registro de errores vacío.")
