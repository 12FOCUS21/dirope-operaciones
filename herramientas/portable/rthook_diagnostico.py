"""Muestra el diagnóstico en un cuadro de diálogo cuando no hay consola en Windows."""

import sys

if (
    sys.platform == "win32"
    and getattr(sys, "frozen", False)
    and "--diagnostico" in sys.argv
    and sys.stdout is None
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
            ctypes.windll.user32.MessageBoxW(
                None, texto, "DIROPE Calc · Diagnóstico local", 0x40
            )

    atexit.register(_mostrar_dialogo)
