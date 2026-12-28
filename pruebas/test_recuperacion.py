"""Reinicia el bucle real de Tk con borradores, menús y un fallo inyectado."""

from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import tkinter as tk
from unittest import TestCase, skipIf
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.interfaz import ventana
from dirope.practica_inicial import casos_practica


@skipIf(os.environ.get("DIROPE_SIN_INTERFAZ") == "1", "Interfaz gráfica separada del núcleo")
class Recuperacion(TestCase):
    def test_refrescar_recrea_tk_y_conserva_datos_borradores_y_biblioteca(self):
        crear_app = ventana.Aplicacion
        aperturas = []
        errores = []
        practica = casos_practica()
        datos_guardados = []

        def comprobar(app):
            panel = app.paneles[1]
            if len(aperturas) == 1:
                app.geometry("960x600")
                app.decimales.set(3)
                app.movimiento.set(True)
                app.focus_force()
                self.assertTrue(app.abrir_practica(practica[4]))
                self.assertTrue(app.paneles[2].ver_resultado())
                datos_guardados.extend(app.historial.listar()[0])
                self.assertEqual(len(datos_guardados), 1)
                self.assertTrue(app.abrir_practica(practica[5]))
                panel.variables["horas_calidad"].set("1500")
                panel.objetivo.set("Comparar alternativas")
                panel.cambiar_modo(evento=True)
                self.assertTrue(app.abrir_practica(practica[3]))
                panel.titulo.set("Borrador aún sin resolver")
                panel.enunciado.insert("end", "\n Texto con espacios. ")
                self.assertTrue(panel.avanzar())
                panel.escenario.set("Alternativa")
                panel.organizar_tabla()
                panel.variables["produccion_final"].set("2,5")
                panel.filas[-1][1]["directo"].set("-99")
                app.update()
                app.focus_force()
                app.selector_tema.abrir()
                self.assertIsNotNone(app.grab_current())
                app.boton_refrescar.invoke()
                self.assertIsNone(app.grab_current())
            else:
                self.assertEqual(app.activo, "multifactor")
                self.assertEqual(panel.etapa, 1)
                self.assertEqual(panel.escenario.get(), "Alternativa")
                self.assertEqual(panel.titulo.get(), "Borrador aún sin resolver")
                self.assertTrue(
                    panel.enunciado.get("1.0", "end-1c").endswith(" Texto con espacios. ")
                )
                self.assertEqual(panel.variables["produccion_final"].get(), "2,5")
                self.assertEqual(panel.filas[-1][1]["directo"].get(), "-99")
                self.assertTrue(panel.borrador)
                self.assertEqual(
                    panel.borradores_modo["Valor por calidad"][2]["horas_calidad"], "1500"
                )
                self.assertEqual(app.decimales.get(), 3)
                self.assertTrue(app.movimiento.get())
                self.assertEqual(app.historial.listar()[0], datos_guardados)
                self.assertIsNone(app.grab_current())
                app.update()
                self.assertTrue(panel.entradas[0].winfo_viewable())
                self.assertTrue(
                    all(not entrada.instate(("disabled",)) for entrada in panel.entradas)
                )
                if len(aperturas) == 2:
                    # El aviso de excepción ofrece volver a cargar la sesión.
                    fallo = RuntimeError("fallo de prueba")
                    with (
                        patch.object(ventana.logging, "error"),
                        patch("tkinter.messagebox.askyesno", return_value=True) as aviso,
                    ):
                        crear_app.report_callback_exception(app, type(fallo), fallo, None)
                    self.assertIn("¿Refrescar la aplicación", aviso.call_args.args[1])
                elif len(aperturas) == 3:
                    app.focus_force()
                    app.update()
                    app.event_generate("<Control-r>")
                    self.assertIsNotNone(app.reinicio)
                else:
                    app.destroy()

        def construir(*args, **kwargs):
            try:
                app = crear_app(*args, **kwargs)
            except tk.TclError as error:
                if aperturas:
                    raise
                self.skipTest(f"Tk no disponible: {error}")
            aperturas.append(app)

            def vigilar(tipo, error, traza):
                errores.append(error.with_traceback(traza))
                app.destroy()

            app.report_callback_exception = vigilar
            app.after(100, comprobar, app)
            app.after(
                # Los runners compartidos y los nuevos diseños pueden tardar más.
                60000,
                lambda: vigilar(
                    RuntimeError, RuntimeError("se agotó el tiempo de la prueba"), None
                ),
            )
            return app

        with (
            TemporaryDirectory() as temporal,
            patch.object(ventana, "Aplicacion", side_effect=construir),
        ):
            ventana.ejecutar(temporal)
        if errores:
            raise errores[0]
        self.assertEqual(len(aperturas), 4)
