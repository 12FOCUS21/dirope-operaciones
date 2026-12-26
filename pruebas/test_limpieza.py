"""La limpieza elimina únicamente las salidas declaradas, sin borrar trabajo local."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "herramientas"))
from limpiar import candidatos, limpiar


class Limpieza(unittest.TestCase):
    def test_conserva_fuentes_materiales_dependencias_y_entregas(self):
        with TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            eliminar = ["__pycache__/a.pyc", ".ruff_cache/cache", "src/dirope/__pycache__/a.pyc"]
            conservar = [
                "src/dirope/nucleo.py",
                "pruebas/test_calculos.py",
                "local/presentacion/informe.pdf",
                "local/__pycache__/referencia.pyc",
                "web/node_modules/pyodide/pyodide.js",
                "dependencias/wheels/paquete.whl",
                "dist/DIROPE-Calc.zip",
                "build/web/index.html",
                "build/notas.txt",
            ]
            for nombre in eliminar + conservar:
                ruta = raiz / nombre
                ruta.parent.mkdir(parents=True, exist_ok=True)
                ruta.write_text("Contenido", encoding="utf-8")
            self.assertEqual(len(candidatos(raiz)), 3)
            self.assertTrue(all((raiz / n).exists() for n in eliminar))
            limpiar(raiz)
            self.assertTrue(all(not (raiz / n).exists() for n in eliminar))
            self.assertTrue(all((raiz / n).exists() for n in conservar))
            self.assertEqual(limpiar(raiz), ())
            limpiar(raiz, web=True)
            self.assertFalse((raiz / "build/web").exists())
            self.assertTrue((raiz / "build/notas.txt").exists())
