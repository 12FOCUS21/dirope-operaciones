"""Contratos de empaquetado, diagnóstico sin consola y ejecución aislada."""

import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "herramientas" / "portable"))
from crear_zip import crear_zip
from verificar import verificar


class EmpaquetadoPortable(unittest.TestCase):
    def test_zip_con_raiz_y_contenido_comprobable(self):
        with TemporaryDirectory() as temporal:
            raiz = Path(temporal)
            origen = raiz / "app"
            (origen / "_internal").mkdir(parents=True)
            (origen / "DIROPE Calc.exe").write_bytes(b"prueba")
            (origen / "_internal" / "datos.json").write_text("[]", encoding="utf-8")
            destino = crear_zip(origen, raiz / "entrega.zip", "DIROPE Calc")
            with ZipFile(destino) as paquete:
                self.assertIsNone(paquete.testzip())
                self.assertEqual(
                    set(paquete.namelist()),
                    {"DIROPE Calc/DIROPE Calc.exe", "DIROPE Calc/_internal/datos.json"},
                )

    def test_rechaza_destino_interno_nombre_inseguro_y_carpeta_vacia(self):
        with TemporaryDirectory() as temporal:
            raiz = Path(temporal)
            origen = raiz / "app"
            origen.mkdir()
            with self.assertRaises(ValueError):
                crear_zip(origen, raiz / "entrega.zip")
            (origen / "dato").write_text("dato", encoding="utf-8")
            for nombre in ("", "..", "../app", "/app", "a\\b", "C:app"):
                with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                    crear_zip(origen, raiz / "entrega.zip", nombre)
            with self.assertRaises(ValueError):
                crear_zip(origen, origen / "entrega.zip")

    def test_fallo_no_destruye_zip_anterior_y_limpia_temporal(self):
        with TemporaryDirectory() as temporal:
            raiz = Path(temporal)
            origen = raiz / "app"
            origen.mkdir()
            (origen / "dato").write_text("dato", encoding="utf-8")
            destino = raiz / "entrega.zip"
            destino.write_bytes(b"anterior")
            with patch("crear_zip.os.replace", side_effect=OSError("Disco lleno")):
                with self.assertRaises(OSError):
                    crear_zip(origen, destino)
            self.assertEqual(destino.read_bytes(), b"anterior")
            self.assertEqual(list(raiz.glob("*.zip")), [destino])

    def test_hook_sin_consola_exporta_diagnostico_sin_dialogo(self):
        with TemporaryDirectory() as temporal:
            destino = Path(temporal) / "diagnostico.txt"
            funciones = []
            with (
                patch.object(sys, "platform", "win32"),
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "argv", ["app.exe", "--diagnostico"]),
                patch.object(sys, "stdout", None),
                patch.dict(os.environ, DIROPE_DIAGNOSTICO_ARCHIVO=str(destino)),
                patch("atexit.register", side_effect=funciones.append),
            ):
                contexto = runpy.run_path(str(RAIZ / "herramientas/portable/rthook_diagnostico.py"))
                sys.stdout.write("DIROPE Calc\nPython: 3.12\n")
                contexto["_mostrar_dialogo"] = Mock(side_effect=AssertionError("Diálogo"))
                funciones[0]()
            self.assertIn("Python: 3.12", destino.read_text(encoding="utf-8"))

    def test_verificador_requiere_ejecucion_y_registro_limpio(self):
        with TemporaryDirectory() as temporal:
            programa = Path(temporal) / "app.py"
            programa.write_text(
                "import os, sys\nfrom pathlib import Path\n"
                "if '--diagnostico' in sys.argv:\n"
                "    print('DIROPE Calc\\nPython: 3.12')\n"
                "else:\n"
                "    carpeta = Path(os.environ['LOCALAPPDATA']) / 'DIROPE Calc'\n"
                "    carpeta.mkdir(parents=True)\n"
                "    (carpeta / 'registro.log').write_text('', encoding='utf-8')\n",
                encoding="utf-8",
            )
            texto, _ = verificar(programa, prefijo=(sys.executable,), timeout=10)
            self.assertIn("Python: 3.12", texto)
            programa.write_text("raise SystemExit(3)", encoding="utf-8")
            with self.assertRaises(subprocess.CalledProcessError):
                verificar(programa, prefijo=(sys.executable,), timeout=10)

    def test_verificador_conserva_unicode_independiente_de_la_terminal(self):
        with TemporaryDirectory() as temporal:
            programa = Path(temporal) / "unicode.py"
            programa.write_text(
                "import os,sys\nfrom pathlib import Path\n"
                "if '--diagnostico' in sys.argv:\n"
                "    print('DIROPE Calc · X̄\\nPython: 3.12')\n"
                "else:\n"
                "    p=Path(os.environ['LOCALAPPDATA'])/'registro.log'\n"
                "    p.parent.mkdir(parents=True)\n"
                "    p.write_text('',encoding='utf-8')\n",
                encoding="utf-8",
            )
            # verificar() permite un prefijo para los ejecutables de prueba.
            texto, _ = verificar(programa, prefijo=(sys.executable,))
            self.assertIn("X̄", texto)
