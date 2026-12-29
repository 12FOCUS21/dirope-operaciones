"""Acceso a métodos y filtrado de la biblioteca sin tocar los datos personales."""

from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from dirope.interfaz.ventana import Aplicacion


def descendientes(widget):
    for hijo in widget.winfo_children():
        yield hijo
        yield from descendientes(hijo)


@unittest.skipIf(
    os.environ.get("DIROPE_SIN_INTERFAZ") == "1", "Interfaz gráfica separada del núcleo"
)
class Accesos(unittest.TestCase):
    def test_saltos_web_sin_recargar(self):
        html = (RAIZ / "web/index.html").read_text(encoding="utf-8")
        for destino in ("titulo", "h-metodo", "h-datos", "practica"):
            self.assertIn(f'href="#{destino}"', html, destino)

    def test_inicio_prioriza_metodos_y_biblioteca_sin_duplicar_accesos(self):
        with TemporaryDirectory() as carpeta:
            try:
                app = Aplicacion(Path(carpeta))
            except tk.TclError as error:
                if "init.tcl" in str(error) or "display" in str(error):
                    self.skipTest(str(error))
                raise
            try:
                app.geometry("960x600")
                app.update()
                botones = [w for w in descendientes(app.inicio) if isinstance(w, ttk.Button)]
                for nombre in ("Un factor", "Multifactor", "Capacidad y personal", "Mi biblioteca"):
                    elegidos = [b for b in botones if b.cget("text") == nombre]
                    self.assertEqual(len(elegidos), 1, nombre)
                    boton = elegidos[0]
                    self.assertLess(boton.winfo_rooty(), app.botones_practica[0].winfo_rooty())
                    self.assertGreaterEqual(boton.winfo_width(), boton.winfo_reqwidth())
                self.assertFalse(any(b.cget("text") == "Abrir →" for b in botones))
                for ancho in (960, 1280):
                    app.geometry(f"{ancho}x600")
                    app.update()
                    for control in descendientes(app.inicio):
                        if isinstance(control, ttk.Label) and str(control.cget("width")) == "1":
                            self.assertLessEqual(
                                int(control.cget("wraplength")),
                                control.winfo_width(),
                                control.cget("text"),
                            )
            finally:
                app.destroy()

    def test_buscar_sin_releer_y_actualizar(self):
        with TemporaryDirectory() as carpeta:
            try:
                app = Aplicacion(Path(carpeta))
            except tk.TclError as error:
                if "init.tcl" in str(error) or "display" in str(error):
                    self.skipTest(str(error))
                raise
            try:
                app.update_idletasks()
                app.historial.guardar("un_factor", "Medición", "Cajas", {})
                app.historial.guardar("capacidad", "Turnos", "", {})
                with patch.object(app, "listar_calculos", wraps=app.listar_calculos) as leer:
                    ventana = app.administrar()
                    widgets = list(descendientes(ventana))
                    campo = next(w for w in widgets if isinstance(w, ttk.Entry))
                    lista = next(w for w in widgets if isinstance(w, ttk.Treeview))
                    for letra in "CAJAS":
                        campo.insert("end", letra)
                    self.assertEqual(len(lista.get_children()), 1)
                    self.assertEqual(leer.call_count, 1)
                    with patch.object(app, "abrir_guardado", return_value=False) as abrir:
                        ventana.update()
                        campo.focus_force()
                        campo.event_generate("<Return>")
                        abrir.assert_called_once_with(lista.get_children()[0], ventana)
                    app.historial.guardar("capacidad", "Cajas nuevas", "", {})
                    next(
                        w
                        for w in widgets
                        if isinstance(w, ttk.Button) and w.cget("text") == "Actualizar"
                    ).invoke()
                    self.assertEqual(len(lista.get_children()), 2)
                    self.assertEqual(leer.call_count, 2)
            finally:
                app.update_idletasks()
                app.destroy()
