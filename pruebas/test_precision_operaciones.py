"""Regresiones de comparación de costos y magnitudes muy pequeñas."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.modulos.variantes import capacidad_flexible, costo_fila, multifactor_flexible
from dirope.nucleo import productividad


class PrecisionOperaciones(unittest.TestCase):
    def comparar(self, partidas, alternativo="0.3"):
        return multifactor_flexible(
            dict(
                modo="Comparar alternativas",
                unidad_salida="cajas",
                moneda="$",
                produccion="30",
                produccion_final="30",
                insumos=[
                    *(dict(nombre="Material", escenario="Inicial", **p) for p in partidas),
                    dict(nombre="Equipo", escenario="Alternativa", directo=alternativo),
                ],
            )
        )

    def test_costos_equivalentes_comparten_el_primer_lugar(self):
        for partidas in (
            [dict(directo="0.1"), dict(directo="0.2")],
            [dict(cantidad="3", precio="0.1")],
            [dict(cantidad="0.75", precio="0.2"), dict(directo="0.15")],
        ):
            with self.subTest(partidas=partidas):
                resultado = self.comparar(partidas)
                self.assertIn("Inicial, Alternativa", resultado.interpretacion)
                self.assertEqual(resultado.principal.resultado, 0)
                self.assertEqual(resultado.serie, (("Inicial", 100), ("Alternativa", 100)))

    def test_diferencia_real_pequena_no_se_descarta(self):
        resultado = self.comparar([dict(directo="0.3")], "0.30000000000001")
        self.assertTrue(resultado.interpretacion.endswith("Inicial."))
        self.assertLess(resultado.principal.resultado, 0)

    def test_costo_previo_coincide_con_el_detalle(self):
        valor, sustitucion = costo_fila(dict(cantidad="3", precio="0.1"))
        self.assertEqual(valor, 0.3)
        self.assertEqual(sustitucion, "3 × 0.1")
        with self.assertRaises(ValueError):
            costo_fila(dict(cantidad="1e-250", precio="1e-150"))

    def test_cociente_no_nulo_no_se_convierte_en_cero(self):
        self.assertEqual(productividad(0, "1e150"), 0)
        self.assertEqual(productividad("5e-324", 1), 5e-324)
        with self.assertRaisesRegex(ValueError, "pequeño"):
            productividad("1e-250", "1e150")

    def test_capacidad_no_muestra_cero_horas_para_una_meta_positiva(self):
        with self.assertRaisesRegex(ValueError, "pequeño"):
            capacidad_flexible(
                dict(
                    modo="Meta directa",
                    meta="1e-250",
                    productividad="1e150",
                    horas="8",
                    unidad_salida="cajas",
                    periodo="mes",
                )
            )
