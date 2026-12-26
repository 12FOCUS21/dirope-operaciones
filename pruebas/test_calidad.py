"""Referencias independientes, dominios y exportaciones de las cinco herramientas de calidad."""

from copy import deepcopy
import csv
from dataclasses import asdict
from fractions import Fraction
from io import StringIO
import json
import math
from pathlib import Path
from statistics import NormalDist
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.analisis import analizar_datos
from dirope.calidad_datos import CP, ISHIKAWA, P, PARETO, XR, casos_calidad
from dirope.entradas import errores_entrada
from dirope.graficos import componer_grafico, grafico_svg
from dirope.informe import celda_tabla, guardar_resultados_csv, informe_html, resultados_csv
from dirope.modulos.calidad import CALIDAD, exacto, f, grafico_control, paso
from dirope.web import resolver


def ejemplo(modo):
    return deepcopy(next(d for d in CALIDAD.ejemplos.values() if d["modo"] == modo))


def valores(resultado):
    return {p.titulo: p.resultado for p in resultado.pasos}


class CalculosCalidad(unittest.TestCase):
    def test_conversion_y_presentacion_no_redondean_el_calculo(self):
        self.assertEqual(exacto("1 500.125", "Dato"), Fraction(12001, 8))
        self.assertEqual(exacto("0.100000000000000001", "Dato"), Fraction("0.100000000000000001"))
        self.assertEqual(f(Fraction(3, 10)), "0.3")
        self.assertEqual(
            paso("P", "a / b", "1 / 3", Fraction(1, 3), "u", "Divide").resultado, 1 / 3
        )

    def test_pareto_referencia_y_agrupacion(self):
        r = CALIDAD.calcular(ejemplo(PARETO))
        self.assertEqual(valores(r)["Total de casos"], 68)
        self.assertEqual(r.principal.resultado, 4)
        self.assertAlmostEqual(r.tablas[0].filas[0][2], 100 * 25 / 68)
        self.assertAlmostEqual(r.tablas[0].filas[3][3], 100 * 56 / 68)
        self.assertEqual(r.tablas[0].filas[-1][3], 100)
        d = dict(
            modo=PARETO,
            insumos=[
                dict(nombre=n, frecuencia=v)
                for n, v in [("A", "20"), ("B", "20"), ("A", "60"), ("C", "0")]
            ],
        )
        r = CALIDAD.calcular(d)
        self.assertEqual(r.principal.resultado, 1)
        self.assertEqual(r.tablas[0].filas[0], ("A", 80, 80, 80))

    def test_pareto_empates_y_frecuencia_nula(self):
        d = dict(modo=PARETO, insumos=[dict(nombre=n, frecuencia="1") for n in ("B", "A", "C")])
        self.assertEqual([f[0] for f in CALIDAD.calcular(d).tablas[0].filas], ["B", "A", "C"])
        d["insumos"] = [dict(nombre="A", frecuencia="0")]
        with self.assertRaisesRegex(ValueError, "total"):
            CALIDAD.calcular(d)

    def test_ishikawa_agrupa_sin_inventar_causalidad(self):
        r = CALIDAD.calcular(ejemplo(ISHIKAWA))
        self.assertEqual(r.principal.resultado, 12)
        self.assertEqual(len(r.graficos[0].grupos), 4)
        self.assertEqual(len(r.tablas[0].filas), 12)
        self.assertIn("hipótesis", r.interpretacion)
        for cambio in (
            dict(efecto=""),
            dict(insumos=[dict(categoria="", causa="Algo")]),
            dict(insumos=[]),
        ):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(ejemplo(ISHIKAWA) | cambio)

    def test_xr_pistones_con_referencia_decimal(self):
        datos = deepcopy(CALIDAD.ejemplos["Pistones · media observada"])
        r = CALIDAD.calcular(datos)
        esperado = {
            "Media observada": 155.16,
            "Rango promedio": 4.48,
            "LCI de X̄": 153.78016,
            "LCS de X̄": 156.53984,
            "LCI de R": 0.99904,
            "LCS de R": 7.96096,
        }
        for nombre, valor in esperado.items():
            self.assertAlmostEqual(valores(r)[nombre], valor, places=10)
        self.assertEqual(r.graficos[0].alertas, (0, 1, 2, 4))
        self.assertEqual(r.graficos[1].alertas, ())
        self.assertEqual(r.tablas[1].filas[0], ("X̄", 153.78016, 155.16, 156.53984, "mm"))
        self.assertEqual(CALIDAD.calcular(datos | dict(centro="   ")).graficos, r.graficos)
        nominal = CALIDAD.calcular(datos | dict(centro="155"))
        self.assertAlmostEqual(valores(nominal)["LCI de X̄"], 153.62016)
        self.assertEqual(nominal.graficos[0].eje_y, "mm")

    def test_xr_centro_cero_negativos_y_constantes_extremas(self):
        base = dict(
            modo=XR,
            unidad_medida="°C",
            centro="0",
            insumos=[dict(media="-1", rango="2"), dict(media="1", rango="2")],
        )
        for n, a, d3, d4 in ((2, 1.880, 0, 3.267), (10, 0.308, 0.223, 1.777)):
            r = CALIDAD.calcular(base | dict(subgrupo=str(n)))
            v = valores(r)
            self.assertEqual(v["Centro de X̄"], 0)
            self.assertAlmostEqual(v["LCI de X̄"], -a * 2)
            self.assertAlmostEqual(v["LCI de R"], d3 * 2)
            self.assertAlmostEqual(v["LCS de R"], d4 * 2)
        for cambio in (
            dict(subgrupo="1"),
            dict(subgrupo="11"),
            dict(subgrupo="2.5"),
            dict(subgrupo=True),
            dict(centro="nan"),
        ):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(base | dict(subgrupo="4") | cambio)

    def test_xr_rechaza_rangos_cero_y_menos_de_dos_muestras(self):
        d = ejemplo(XR)
        for filas in ([dict(media="1", rango="0")] * 2, [dict(media="1", rango="1")]):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(d | dict(insumos=filas))

    def test_unidad_editable_no_trunca_medias_ni_limites(self):
        datos = dict(
            modo=XR,
            unidad_medida="casos",
            subgrupo="4",
            centro="",
            insumos=[dict(media="1", rango="1"), dict(media="2", rango="1")],
        )
        r = CALIDAD.calcular(datos)
        self.assertEqual(valores(r)["Media observada"], 1.5)
        self.assertEqual(valores(r)["LCI de X̄"], 0.771)
        self.assertEqual(valores(r)["LCS de X̄"], 2.229)

    def test_grafica_p_referencia_y_tamanos_variables(self):
        r = CALIDAD.calcular(ejemplo(P))
        self.assertEqual(valores(r)["Proporción central"], 0.025)
        self.assertAlmostEqual(r.tablas[0].filas[0][6], 0.025 + 3 * math.sqrt(0.025 * 0.975 / 200))
        self.assertEqual(r.graficos[0].alertas, ())
        d = dict(
            modo=P,
            insumos=[
                dict(no_conformes="0", inspeccionados="10"),
                dict(no_conformes="20", inspeccionados="100"),
            ],
        )
        r = CALIDAD.calcular(d)
        self.assertAlmostEqual(valores(r)["Proporción central"], 20 / 110)
        self.assertNotEqual(r.tablas[0].filas[0][6], r.tablas[0].filas[1][6])
        self.assertEqual(CALIDAD.calcular(CALIDAD.ejemplos["Envases"]).graficos[0].alertas, (4,))

    def test_grafica_p_extremos_no_dividen_por_cero(self):
        for defectos in ("0", "10"):
            r = CALIDAD.calcular(
                dict(modo=P, insumos=[dict(no_conformes=defectos, inspeccionados="10")] * 2)
            )
            self.assertEqual(r.graficos[0].alertas, ())
            self.assertEqual(r.tablas[0].filas[0][4:7], (int(defectos) / 10,) * 3)

    def test_grafica_p_limite_exacto_no_genera_falsas_senales(self):
        for conteos, esperadas in (((1, 19), ()), ((0, 20), (0, 1))):
            datos = dict(
                modo=P, insumos=[dict(no_conformes=str(d), inspeccionados="100") for d in conteos]
            )
            r = CALIDAD.calcular(datos)
            self.assertEqual(r.graficos[0].alertas, esperadas)
            self.assertEqual(r.principal.resultado, len(esperadas))
            self.assertEqual(
                [fila[-1] for fila in r.tablas[0].filas], ["Fuera" if esperadas else "Dentro"] * 2
            )

    def test_capacidad_normal_referencia_independiente(self):
        r = CALIDAD.calcular(ejemplo(CP))
        v = valores(r)
        self.assertAlmostEqual(v["Cp"], 25 / 17)
        self.assertAlmostEqual(v["Cpk"], 18 / 17)
        normal = NormalDist(3.042, 0.034)
        self.assertAlmostEqual(
            v["Conformidad normal estimada"], (normal.cdf(3.15) - normal.cdf(2.85)) * 100
        )
        self.assertIn("normalidad", r.interpretacion)

    def test_capacidad_negativa_centrada_y_colas(self):
        base = dict(modo=CP, unidad_medida="mm", lie="-3", lse="3", media="0", sigma="1")
        r = CALIDAD.calcular(base)
        self.assertEqual(valores(r)["Cp"], 1)
        self.assertEqual(valores(r)["Cpk"], 1)
        self.assertAlmostEqual(valores(r)["Conformidad normal estimada"], 99.73002039367398)
        r = CALIDAD.calcular(base | dict(media="5"))
        self.assertAlmostEqual(r.principal.resultado, -2 / 3)
        # La cola entre 9 y 10 sigmas no se pierde al restar CDF redondeadas a uno.
        r = CALIDAD.calcular(base | dict(lie="9", lse="10"))
        self.assertGreater(valores(r)["Conformidad normal estimada"], 0)

    def test_conformidad_pequena_se_conserva_o_se_rechaza_si_no_es_representable(self):
        base = dict(modo=CP, unidad_medida="mm", media="0", sigma="1")
        for li, ls, ancho in (
            ("-1e-18", "1e-18", 2e-18),
            ("0", "1e-18", 1e-18),
            ("-1e-18", "0", 1e-18),
        ):
            r = CALIDAD.calcular(base | dict(lie=li, lse=ls))
            # En torno a cero la densidad es 1 / √(2π), constante a esta precisión.
            esperado = ancho / math.sqrt(2 * math.pi) * 100
            self.assertTrue(
                math.isclose(valores(r)["Conformidad normal estimada"], esperado, rel_tol=1e-14)
            )
        for li, ls in (("40", "41"), ("9", "9.000000000000000001")):
            with self.assertRaisesRegex(ValueError, "representar"):
                CALIDAD.calcular(base | dict(lie=li, lse=ls))

    def test_validacion_numerica_compartida_en_todas_las_columnas(self):
        casos = [
            (PARETO, "frecuencia", False),
            (XR, "rango", False),
            (XR, "media", True),
            (P, "no_conformes", False),
            (P, "inspeccionados", False),
        ]
        for modo, clave, negativos in casos:
            for invalido in ("nan", "inf", "", "2,5", "1_000", "1 00", "1e-999", True, "1e999") + (
                () if negativos else ("-1",)
            ):
                d = ejemplo(modo)
                d["insumos"][0][clave] = invalido
                with self.subTest(modo=modo, clave=clave, valor=invalido):
                    self.assertIn(f"insumos.0.{clave}", errores_entrada("calidad", d))
                    with self.assertRaises(ValueError):
                        CALIDAD.calcular(d)
        for modo, clave in ((PARETO, "frecuencia"), (P, "no_conformes"), (P, "inspeccionados")):
            d = ejemplo(modo)
            d["insumos"][0][clave] = "1.5"
            with self.assertRaises(ValueError):
                CALIDAD.calcular(d)

    def test_relaciones_invalidas_y_tablas_danadas(self):
        for datos in (None, [], "datos", 3, True):
            self.assertIn("modo", errores_entrada("calidad", datos))
            with self.assertRaises(ValueError):
                CALIDAD.calcular(datos)
        for modo in (PARETO, ISHIKAWA, XR, P):
            for filas in (None, "datos", ["fila"], []):
                with self.assertRaises(ValueError):
                    CALIDAD.calcular(ejemplo(modo) | dict(insumos=filas))
        for fila in (
            dict(no_conformes="11", inspeccionados="10"),
            dict(no_conformes="0", inspeccionados="0"),
        ):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(ejemplo(P) | dict(insumos=[fila] * 2))
        for cambio in (
            dict(sigma="0"),
            dict(sigma="-1"),
            dict(lie="3.15"),
            dict(lse="2"),
            dict(media="NaN"),
            dict(unidad_medida=""),
        ):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(ejemplo(CP) | cambio)
        with self.assertRaises(ValueError):
            CALIDAD.calcular(dict(modo=[]))

    def test_magnitudes_no_representables_se_rechazan(self):
        for d in (
            ejemplo(CP) | dict(sigma="1e-320"),
            dict(modo=P, insumos=[dict(no_conformes="1", inspeccionados="1e308")] * 2),
            dict(
                modo=PARETO,
                insumos=[
                    dict(nombre="A", frecuencia="1e308"),
                    dict(nombre="B", frecuencia="1e308"),
                ],
            ),
        ):
            with self.assertRaises(ValueError):
                CALIDAD.calcular(d)

    def test_control_marca_estrictamente_fuera_y_conserva_datos(self):
        r = grafico_control("Control", [0, 1, 2], [0] * 3, [1] * 3, [1] * 3, "u")
        self.assertEqual(r.alertas, (2,))
        self.assertEqual(r.series[0].valores, (0, 1, 2))

    def test_trece_ejemplos_sin_mutacion_ni_dependencias_y_puente_web(self):
        casos = casos_calidad()
        self.assertEqual(len(casos), 13)
        esperados = (4, 12, 0, 4, 4, 0, 0, 18 / 17, 3, 12, 1, 1, 8 / 9)
        for caso, esperado in zip(casos, esperados):
            copia = deepcopy(caso)
            r = CALIDAD.calcular(caso["datos"])
            self.assertAlmostEqual(r.principal.resultado, esperado, places=12)
            self.assertEqual(errores_entrada("calidad", caso["datos"]), {})
            json.dumps(asdict(r), allow_nan=False)
            self.assertEqual(caso, copia)
            respuesta = json.loads(
                resolver(
                    json.dumps(
                        dict(
                            modulo="calidad",
                            datos=caso["datos"],
                            titulo=caso["nombre"],
                            enunciado=caso["enunciado"],
                        )
                    )
                )
            )
            self.assertIn("<svg", respuesta["html"])
            self.assertIn("<table", respuesta["html"])
            self.assertEqual(respuesta["csv"], resultados_csv(r))


class GraficosExportacionesCalidad(unittest.TestCase):
    def test_ishikawa_adapta_efecto_largo_y_multiples_paneles(self):
        efecto = "Retrasos de las entregas y variación de los tiempos del proceso " * 12
        datos = dict(
            modo=ISHIKAWA,
            efecto=efecto,
            insumos=[
                dict(
                    categoria=f"Categoría {i} de investigación",
                    causa=f"Causa {i} por verificar con registros del proceso",
                )
                for i in range(8)
            ],
        )
        resultado = CALIDAD.calcular(datos)
        for ancho in (680, 900, 1280):
            w, h, trazos = componer_grafico(resultado.graficos[0], ancho)
            textos = [t for t in trazos if t.tipo == "texto"]
            self.assertTrue(all(0 <= t.puntos[0] <= w and 0 < t.puntos[1] < h for t in textos))
            contenido = " ".join(t.texto for t in textos)
            self.assertIn(efecto.strip(), contenido)
            for fila in datos["insumos"]:
                self.assertIn(fila["categoria"], contenido)
                self.assertIn(fila["causa"], contenido)
            self.assertEqual(sum(t.texto == "EFECTO" for t in textos), 2)

    def test_vectores_finitos_y_svg_valido_de_los_trece_casos(self):
        for datos in CALIDAD.ejemplos.values():
            r = CALIDAD.calcular(datos)
            for grafico in r.graficos:
                for ancho in (680, 900, 1280):
                    w, h, trazos = componer_grafico(grafico, ancho, 8)
                    self.assertTrue(w >= 680 and h > 100)
                    self.assertTrue(all(math.isfinite(v) for t in trazos for v in t.puntos))
                svg = grafico_svg(grafico)
                ElementTree.fromstring(svg)
                self.assertIn('role="img"', svg)
                self.assertNotIn("<script", svg)
        extremo = CALIDAD.calcular(
            dict(modo=PARETO, insumos=[dict(nombre="Grande", frecuencia="1.7e308")])
        )
        self.assertNotIn("inf", grafico_svg(extremo.graficos[0]))

    def test_textos_escapados_y_todas_las_causas_presentes(self):
        datos = ejemplo(ISHIKAWA)
        datos["efecto"] = '<script>alert("hola")</script>'
        r = CALIDAD.calcular(datos)
        svg = grafico_svg(r.graficos[0])
        self.assertNotIn("<script>", svg)
        self.assertIn("&lt;script&gt;", svg)
        for fila in datos["insumos"]:
            self.assertIn(fila["causa"], svg)
        a = analizar_datos("calidad", datos, resultado=r)
        self.assertNotIn("<script>", informe_html("Calidad", "", a, r, 6))

    def test_csv_conserva_precision_y_exportacion_atomica(self):
        r = CALIDAD.calcular(ejemplo(CP))
        filas = list(csv.DictReader(StringIO(resultados_csv(r))))
        valor = next(f for f in filas if f["Dato"] == "Cp")["Valor"]
        self.assertEqual(float(valor), valores(r)["Cp"])
        with TemporaryDirectory() as tmp:
            destino = Path(tmp) / "resultado.csv"
            destino.write_text("Anterior", encoding="utf-8")
            with patch("dirope.informe.os.replace", side_effect=OSError("Disco lleno")):
                with self.assertRaises(OSError):
                    guardar_resultados_csv(destino, r)
            self.assertEqual(destino.read_text(encoding="utf-8"), "Anterior")
            guardar_resultados_csv(destino, r)
            self.assertEqual(
                destino.read_text(encoding="utf-8-sig").splitlines(), resultados_csv(r).splitlines()
            )
            self.assertEqual(len(list(Path(tmp).iterdir())), 1)
        self.assertEqual(celda_tabla(1500, 4), "1\u00a0500")
        self.assertEqual(celda_tabla(1500.125, 4), "1\u00a0500.1250")

    def test_csv_trata_nombres_como_texto(self):
        r = CALIDAD.calcular(ejemplo(PARETO) | dict(insumos=[dict(nombre="=1+1", frecuencia="5")]))
        self.assertIn("'=1+1", resultados_csv(r))


if __name__ == "__main__":
    unittest.main()
