"""Fija el icono de la ventana Tk en las compilaciones con PyInstaller."""

import sys
from pathlib import Path

try:
    import tkinter as tk
except Exception:  # pragma: no cover - el diagnóstico debe seguir funcionando sin Tk
    tk = None

if tk is not None:
    _ruta_icono = (
        Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "recursos" / "icono.png"
    )
    _iniciar_original = tk.Tk.__init__

    def _iniciar_con_icono(self, *args, **kwargs):
        _iniciar_original(self, *args, **kwargs)
        try:
            imagen = tk.PhotoImage(master=self, file=str(_ruta_icono))
            self.iconphoto(True, imagen)
            self._dirope_icono = imagen
        except Exception:
            pass

    tk.Tk.__init__ = _iniciar_con_icono
