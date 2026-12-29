"""Diagnóstico de Windows sin consola: archivo de pruebas o diálogo para el usuario."""

import os
import sys

if (
    sys.platform == "win32"
    and getattr(sys, "frozen", False)
    and "--diagnostico" in sys.argv
    and (sys.stdout is None or os.environ.get("DIROPE_DIAGNOSTICO_ARCHIVO"))
):
    import atexit
    import ctypes

    _partes = []

    class _Salida:
        def write(self, texto):
            _partes.append(texto)
            return len(texto)

        def flush(self):
            pass

    sys.stdout = _Salida()

    def _mostrar_dialogo():
        texto = "".join(_partes).strip()
        if texto:
            ctypes.windll.user32.MessageBoxW(None, texto, "DIROPE Calc · Diagnóstico local", 0x40)

    def _terminar():
        # La verificación automatizada necesita terminar sin abrir un diálogo modal.
        destino = os.environ.get("DIROPE_DIAGNOSTICO_ARCHIVO")
        if destino:
            from pathlib import Path

            Path(destino).write_text("".join(_partes), encoding="utf-8")
        else:
            _mostrar_dialogo()

    atexit.register(_terminar)
