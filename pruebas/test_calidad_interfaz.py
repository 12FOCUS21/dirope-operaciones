"""Integración de edición, gráficos y persistencia de calidad en el asistente común."""

from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import tkinter as tk
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.calidad_datos import CP, ISHIKAWA, P, PARETO, casos_calidad
from dirope.interfaz.graficos import LienzoGrafico
from dirope.graficos import componer_grafico
from dirope.interfaz.ventana import Aplicacion
from dirope.interfaz.temas import paleta


@unittest.skipIf(
    os.environ.get("DIROPE_SIN_INTERFAZ") == "1", "Interfaz gráfica separada del núcleo"
)
class CalidadInterfaz(unittest.TestCase):
    def setUp(self):
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        try:
            self.app = Aplicacion(Path(self.temporal.name))
        except tk.TclError as error:
            self.skipTest(f"Tk no disponible: {error}")
        self.addCleanup(self.app.destroy)
        self.errores = []
        self.app.report_callback_exception = lambda tipo, error, traza: self.errores.append(error)
        self.app.withdraw()
        self.app.update_idletasks()
        self.panel = self.app.panel("calidad")

    def cargar(self, caso):
        self.panel.cargar_datos(caso["nombre"], caso["enunciado"], caso["datos"])
        self.app.mostrar("calidad")

    def test_trece_casos_guiados_guardado_y_graficos(self):
        panel = self.panel
        for caso in casos_calidad():
            with self.subTest(caso=caso["nombre"]):
                self.cargar(caso)
                self.assertTrue(panel.avanzar())
                self.assertTrue(panel.avanzar(), panel.estado.get())
                self.assertTrue(panel.avanzar(), panel.estado.get())
                for _ in panel.pasos_principales():
                    self.assertTrue(panel.avanzar(), panel.estado.get())
                self.app.update()
                self.assertEqual(panel.etapa, 4)
                self.assertEqual(panel.recoger_datos(), caso["datos"])
                guardado = panel.identificador
                self.assertTrue(self.app.guardar_calculo(panel))
                self.assertEqual(panel.identificador, guardado)
                self.assertTrue(self.app.abrir_guardado(guardado))
                self.assertEqual(panel.recoger_datos(), caso["datos"])
                figuras = [
                    c
                    for bloque in panel.graficos_resultado.winfo_children()
                    for c in bloque.winfo_children()
                    if isinstance(c, LienzoGrafico)
                ]
                self.assertEqual(len(figuras), len(panel.resultado.graficos))
                self.assertTrue(all(c.find_all() for c in figuras))
        self.assertEqual(len(self.app.historial.listar()[0]), 13)
        self.assertEqual(self.errores, [])

    def test_edicion_invalidacion_copia_y_borradores(self):
        caso = next(c for c in casos_calidad() if c["datos"]["modo"] == PARETO)
        self.cargar(caso)
        panel = self.panel
        self.assertTrue(panel.ver_resultado())
        anterior = panel.identificador
        frecuencia = panel.editor_calidad.filas[0][0]["frecuencia"]
        frecuencia.set("2,5")
        self.assertIsNone(panel.resultado)
        self.assertFalse(panel.ver_resultado())
        self.assertIn("invalid", panel.editor_calidad.filas[0][1]["frecuencia"].state())
        with patch("dirope.interfaz.asistente.messagebox.askyesno", return_value=False):
            self.assertFalse(self.app.abrir_guardado(anterior))
        self.assertEqual(frecuencia.get(), "2,5")
        panel.objetivo.set(ISHIKAWA)
        panel.cambiar_modo(object())
        panel.variables["efecto"].set("Pendiente de completar")
        panel.objetivo.set(PARETO)
        panel.cambiar_modo(object())
        self.assertEqual(panel.editor_calidad.filas[0][0]["frecuencia"].get(), "2,5")
        panel.editor_calidad.filas[0][0]["frecuencia"].set("26")
        self.assertTrue(panel.ver_resultado())
        self.assertEqual(panel.identificador, anterior)
        self.assertEqual(len(self.app.historial.listar()[0]), 1)
        self.assertTrue(self.app.guardar_calculo(panel, copia=True))
        self.assertNotEqual(panel.identificador, anterior)
        self.assertEqual(len(self.app.historial.listar()[0]), 2)
        estado = panel.estado_sesion()
        panel.limpiar(confirmar=False)
        panel.restaurar_sesion(estado)
        self.assertEqual(panel.editor_calidad.filas[0][0]["frecuencia"].get(), "26")
        panel.objetivo.set(ISHIKAWA)
        panel.cambiar_modo(object())
        self.assertEqual(panel.variables["efecto"].get(), "Pendiente de completar")
        self.assertEqual(self.errores, [])

    def test_filas_temas_tamanos_y_exportacion(self):
        caso = next(c for c in casos_calidad() if c["datos"]["modo"] == P)
        self.cargar(caso)
        editor = self.panel.editor_calidad
        editor.agregar(dict(no_conformes="101", inspeccionados="100"))
        self.assertFalse(self.panel.ver_resultado())
        editor.filas[-1][0]["no_conformes"].set("1")
        self.assertTrue(self.panel.ver_resultado())
        editor.quitar(editor.filas[-1])
        self.assertIsNone(self.panel.resultado)
        self.assertEqual(editor.recoger(), caso["datos"]["insumos"])
        self.app.deiconify()
        for modo in (P, CP, ISHIKAWA):
            self.cargar(next(c for c in casos_calidad() if c["datos"]["modo"] == modo))
            self.assertTrue(self.panel.ver_resultado())
            for tema, geometria in (
                ("Claro", "960x600"),
                ("Oscuro", "1280x760"),
                ("Aurora", "960x600"),
            ):
                self.app.tema.set(tema)
                self.app.cambiar_tema()
                self.app.geometry(geometria)
                self.app.decimales.set(3)
                self.app.actualizar_formato()
                self.app.update()
                self.assertTrue(self.panel.siguiente.winfo_viewable())
        lienzo = self.panel.lienzos[4]
        lienzo.yview_moveto(0)
        figura = self.panel.graficos_resultado.winfo_children()[0].winfo_children()[0]
        figura.event_generate("<MouseWheel>", delta=-120)
        self.app.update()
        self.assertGreater(lienzo.yview()[0], 0)
        for extension, exportar in (
            (".html", self.panel.exportar),
            (".csv", self.panel.exportar_csv),
        ):
            ruta = Path(self.temporal.name) / ("calidad" + extension)
            with patch(
                "dirope.interfaz.asistente.filedialog.asksaveasfilename", return_value=str(ruta)
            ):
                exportar()
            contenido = ruta.read_text(encoding="utf-8-sig")
            self.assertIn(
                "<svg" if extension == ".html" else "Sección,Fila,Dato,Valor,Unidad", contenido
            )
        self.assertEqual(self.errores, [])

    def test_tabla_conserva_controles_y_avisos_de_vacios(self):
        self.cargar(next(c for c in casos_calidad() if c["datos"]["modo"] == PARETO))
        editor = self.panel.editor_calidad
        primera, segunda = editor.filas[:2]
        primera[0]["frecuencia"].set("")
        self.assertFalse(self.panel.ver_resultado())
        self.panel.previsualizar()
        self.assertIn("invalid", primera[1]["frecuencia"].state())
        self.assertIn("vacío", primera[1]["aviso"].cget("text"))
        editor.quitar(primera)
        self.assertIs(editor.filas[0], segunda)
        self.assertEqual(segunda[1]["numero"].cget("text"), "1")
        segunda[0]["frecuencia"].set("20")
        self.assertTrue(self.panel.ver_resultado())
        for registro in list(editor.filas):
            editor.quitar(registro)
        self.assertFalse(self.panel.ver_resultado())
        self.panel.previsualizar()
        self.assertIn("Añade", editor.aviso.cget("text"))
        self.assertIs(editor.primera_entrada(), editor.boton_agregar)
        self.assertEqual(self.errores, [])

    def test_resultado_directo_construye_identificacion_solo_al_visitarla(self):
        self.cargar(next(c for c in casos_calidad() if c["datos"]["modo"] == PARETO))
        self.assertTrue(self.panel.ver_resultado())
        self.assertEqual(self.panel.revision.winfo_children(), [])
        self.panel.mostrar_etapa(2)
        controles = self.panel.revision.winfo_children()
        self.assertTrue(controles)
        self.panel.mostrar_etapa(4)
        self.panel.mostrar_etapa(2)
        self.assertEqual(self.panel.revision.winfo_children(), controles)
        self.assertEqual(self.errores, [])

    def test_grafico_reutiliza_trazos_y_cancela_redibujado_al_destruir(self):
        self.cargar(next(c for c in casos_calidad() if c["datos"]["modo"] == ISHIKAWA))
        self.assertTrue(self.panel.ver_resultado())
        figura = self.panel.graficos_resultado.winfo_children()[0].winfo_children()[0]
        self.app.update()
        trazos = figura.find_all()
        with patch("dirope.interfaz.graficos.componer_grafico", wraps=componer_grafico) as componer:
            for _ in range(20):
                figura.programar()
            self.app.update_idletasks()
            componer.assert_not_called()
            self.assertEqual(figura.find_all(), trazos)
            self.app.nombre_tema = "Oscuro"
            figura.dibujar()
            componer.assert_called_once()
            self.assertIn(
                paleta(figura)["graficos"][0],
                [figura.itemcget(i, "fill") for i in figura.find_all()],
            )
        figura.programar()
        tarea = figura.tarea
        figura.destroy()
        self.assertNotIn(tarea, self.app.tk.call("after", "info"))
        self.app.update()
        self.assertEqual(self.errores, [])
