"""Regresión de degradados, ajuste de indicadores y copia de informes."""

from pathlib import Path
import os
import sys
import tkinter as tk
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.interfaz import fondos
from dirope.interfaz.asistente import Panel
from dirope.interfaz.componentes import Indicadores, configurar_estilos
from dirope.interfaz.tokens import PALETAS
from dirope.modelos import Paso


class PresentacionEscritorio(unittest.TestCase):
    def test_malla_aurora_coincide_con_la_interpolacion_original(self):
        esquinas = PALETAS["Aurora"]["fondo_ambiental"]
        for xs, ys in (
            ([-1, 0, 0.25, 0.5, 1, 2], [0, 0.125, 0.5, 1]),
            ([i / 95 for i in range(96)], [j / 63 for j in range(64)]),
        ):
            esperada = b"".join(
                bytes.fromhex(fondos.color_ambiental(x, y, esquinas)[1:]) for y in ys for x in xs
            )
            self.assertEqual(fondos.malla_ambiental(xs, ys, esquinas), esperada)

    def test_copiar_conserva_el_informe_abierto_al_cambiar_de_ejercicio(self):
        panel = Mock(spec=Panel)
        panel.resultado = object()
        panel.etapa = 4
        panel.estado = Mock()
        panel.copiar = Panel.copiar.__get__(panel)
        panel.informe_completo.return_value = "Informe del primer ejercicio"
        with patch("dirope.interfaz.asistente.mostrar_informe") as visor:
            Panel.ver_informe_completo(panel)
            copiar = visor.call_args.args[3]
            panel.informe_completo.return_value = "Otro ejercicio"
            copiar()
        panel.clipboard_append.assert_called_once_with("Informe del primer ejercicio")

    @unittest.skipIf(
        os.environ.get("DIROPE_SIN_INTERFAZ") == "1", "Interfaz gráfica separada del núcleo"
    )
    def test_las_tarjetas_ajustan_el_texto_a_su_ancho_interior(self):
        try:
            raiz = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tk no disponible: {error}")
        self.addCleanup(raiz.destroy)
        raiz.nombre_tema = "Claro"
        configurar_estilos(raiz)
        indicadores = Indicadores(raiz)
        indicadores.pack(fill="x")
        paso = Paso("Productividad de la plantilla", "", "", "", 1234567.89123, "unidades/hora")
        indicadores.presentar([paso] * 3, 8)
        for ancho in (680, 1080, 460):
            raiz.geometry(f"{ancho}x600")
            raiz.update()
            for tarjeta in indicadores.tarjetas:
                for etiqueta in tarjeta.winfo_children():
                    disponible = etiqueta.winfo_width()
                    self.assertLessEqual(int(etiqueta.cget("wraplength")), disponible)
                    self.assertLessEqual(etiqueta.winfo_reqwidth(), disponible)
                    # Cambiar el ajuste de líneas no debe ensanchar la columna que lo determina.
                    anterior = etiqueta.winfo_reqwidth()
                    etiqueta.configure(wraplength=90)
                    self.assertEqual(etiqueta.winfo_reqwidth(), anterior)
                    etiqueta.configure(wraplength=disponible - 4)

    def test_no_reconfigura_el_texto_si_solo_cambia_la_altura(self):
        evento = Mock(width=180)
        evento.widget.cget.return_value = 240
        Indicadores.ajustar_texto(evento)
        ancho = evento.widget.configure.call_args.kwargs["wraplength"]
        self.assertTrue(170 <= ancho <= evento.width)
        evento.widget.cget.return_value = ancho
        Indicadores.ajustar_texto(evento)
        evento.widget.configure.assert_called_once()
