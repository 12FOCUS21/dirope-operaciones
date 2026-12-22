"""Comprueba que las cifras y las unidades visibles describan el cálculo real."""

from decimal import Decimal
from fractions import Fraction
from math import ceil, isclose
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dirope.analisis import analizar_datos
from dirope.banco import generar_banco
from dirope.formato import numero, numero_formula, unidad_cociente
from dirope.informe import formula_html, informe_html, valor_paso
from dirope.modulos import MODULOS
from dirope.modulos.productividad import CAPACIDAD, MULTIFACTOR, UN_FACTOR
from dirope.modelos import Paso
from dirope.notacion import componer
from dirope.practica_inicial import casos_practica


def evaluar_sustitucion(nodo):
    """Evalúa solo el árbol aritmético de la expresión que ve el usuario."""
    tipo, *partes = nodo
    if tipo == "texto":
        return Fraction(Decimal(partes[0].replace("\u00a0", "").replace("−", "-")))
    if tipo == "fraccion":
        return evaluar_sustitucion(partes[0]) / evaluar_sustitucion(partes[1])
    if tipo == "grupo":
        valor = evaluar_sustitucion(partes[1])
        return Fraction(ceil(valor)) if partes[0] == "⌈" else valor
    valor = evaluar_sustitucion(partes[0])
    for (_, operador), operando in zip(partes[1::2], partes[2::2]):
        otro = evaluar_sustitucion(operando)
        if operador.strip() == "+":
            valor += otro
        elif operador.strip() == "−":
            valor -= otro
        elif operador.strip() == "×":
            valor *= otro
        else:
            raise AssertionError(f"Operador inesperado: {operador}")
    return valor


class UnidadesFormulas(unittest.TestCase):
    def test_ejercicios_del_curso_con_pasos_principales_en_orden(self):
        secuencias = {
            "T1": (
                "Productividad · Inicial",
                "Productividad · Final",
                "Diferencia de productividad",
                "Cambio de productividad",
            ),
            "T2": ("Productividad · Inicial", "Productividad · Final", "Cambio de productividad"),
            "T3": (
                "Costo total · Base",
                "Productividad · Base",
                "Productividad por costo laboral · Base",
            ),
            "T4": (
                "Costo total · Inicial",
                "Productividad · Inicial",
                "Productividad laboral por hora · Inicial",
                "Costo total · Alternativa",
                "Productividad · Alternativa",
                "Cambio de productividad · Alternativa",
            ),
            "T5": (
                "Meta de producción",
                "Horas-persona requeridas",
                "Personal necesario",
                "Cambio de horas-persona",
                "Personal adicional (+) o excedente (−)",
            ),
            "1.17": ("Valor total", "Productividad económica"),
            "1.14": (
                "Productividad · Inicial",
                "Productividad · Alternativa",
                "Productividad · Alternativa 2",
                "Cambio de productividad · Alternativa",
                "Cambio de productividad · Alternativa 2",
            ),
        }
        modulos = {m.clave: m for m in MODULOS}
        for caso in casos_practica():
            codigo = caso["codigo"]
            with self.subTest(caso=codigo):
                resultado = modulos[caso["modulo"]].calcular(caso["datos"])
                principales = [paso.titulo for paso in resultado.procedimiento]
                indices = [principales.index(titulo) for titulo in secuencias[codigo]]
                self.assertEqual(indices, sorted(indices))
                self.assertTrue(all(paso.explicacion for paso in resultado.pasos))

    def test_unidad_de_la_respuesta_y_del_grafico_en_los_diez_metodos(self):
        esperadas = {
            "Comparar escenarios": (
                "cajas/h-persona",
                "cajas/h-persona",
            ),  # el caso del banco tiene base cero
            "Productividad individual": ("cajas/h-persona", ""),
            "Producción requerida": ("cajas", ""),
            "Recurso requerido": ("h-persona", ""),
            "Comparar conformidad": ("%", "cajas/h-persona"),
            "Escenario individual": ("cajas/$", "$"),
            "Comparar alternativas": ("cajas/$", "cajas/$"),  # el caso del banco tiene base cero
            "Valor por calidad": ("$/h-persona", "$"),
            "Crecimiento porcentual": ("personas", "cajas/día"),
            "Meta directa": ("personas", ""),
        }
        modulos = {m.clave: m for m in MODULOS}
        for caso in generar_banco(1):
            datos = caso["datos"]
            with self.subTest(modo=datos["modo"]):
                resultado = modulos[caso["modulo"]].calcular(datos)
                principal, grafico = esperadas[datos["modo"]]
                if principal is not None:
                    self.assertEqual(resultado.principal.unidad, principal)
                self.assertEqual(resultado.unidad_grafico if resultado.serie else "", grafico)

    def test_lee_operaciones_de_igual_precedencia_y_signos(self):
        for expresion, esperado in (
            ("2 × 3 / 4", "1.5"),
            ("8 × 4 / 2 × 3", "48"),
            ("1 + −2 / 4", "0.5"),
            ("1e−12 / 2", "5e-13"),
        ):
            with self.subTest(expresion=expresion):
                self.assertEqual(evaluar_sustitucion(componer(expresion)), Decimal(esperado))
        self.assertIn("<msup><mn>10</mn><mn>−12</mn></msup>", formula_html("1e−12 / 2"))

    def test_sustituciones_del_banco_reproducen_los_resultados(self):
        modulos = {m.clave: m for m in MODULOS}
        for caso in generar_banco():
            datos = caso["datos"]
            pasos = modulos[caso["modulo"]].calcular(datos).pasos
            for paso in pasos:
                mostrado = evaluar_sustitucion(componer(paso.sustitucion))
                if not isclose(float(mostrado), paso.resultado, rel_tol=1e-10, abs_tol=1e-10):
                    self.fail(
                        f"{caso['nombre']} · {paso.titulo}: {paso.sustitucion} → {mostrado} != {paso.resultado}"
                    )
                self.assertTrue(paso.unidad)

    def test_operando_diminuto_y_personal_al_limite_entero(self):
        datos = dict(
            modo="Meta directa",
            meta="2.10000000000000000001",
            productividad="0.3",
            horas="1",
            unidad_salida="piezas",
            periodo="semana",
        )
        pasos = {paso.titulo: paso for paso in CAPACIDAD.calcular(datos).pasos}
        personal = pasos["Personal necesario"]
        self.assertEqual(personal.resultado, 8)
        self.assertIn(datos["meta"], personal.sustitucion)
        self.assertEqual(evaluar_sustitucion(componer(personal.sustitucion)), 8)
        self.assertEqual(valor_paso(personal, 6), "8 personas")
        self.assertEqual(pasos["Horas-persona requeridas"].unidad, "h-persona")
        self.assertEqual(pasos["Meta de producción"].unidad, "piezas/semana")
        caso = dict(
            modo="Productividad individual",
            antes="1e-12",
            insumo_antes="2e-12",
            unidad_salida="kg",
            unidad_recurso="h",
        )
        paso = UN_FACTOR.calcular(caso).principal
        self.assertEqual(paso.resultado, 0.5)
        self.assertIn("e−12", paso.sustitucion)

    def test_crecimiento_muy_cerca_de_menos_cien_no_muestra_meta_cero(self):
        datos = dict(
            modo="Crecimiento porcentual",
            actual="100",
            crecimiento="-99.99999999999999999",
            productividad="2",
            horas="10",
            unidad_salida="piezas",
            periodo="día",
        )
        pasos = {paso.titulo: paso for paso in CAPACIDAD.calcular(datos).pasos}
        meta = pasos["Meta de producción"]
        self.assertEqual(meta.resultado, 1e-17)
        self.assertEqual(evaluar_sustitucion(componer(meta.sustitucion)), Decimal("1e-17"))
        self.assertEqual(pasos["Personal necesario"].resultado, 1)

    def test_formato_de_monedas_puntos_porcentuales_y_unidades_compuestas(self):
        self.assertEqual(numero_formula(1.0000000001), "1.0000000001")
        self.assertEqual(numero(-0.0, 2), "0.00")
        self.assertEqual(numero(1e-14, 2), "1.00e−14")
        self.assertEqual(unidad_cociente("kg/día", "kWh/día"), "(kg/día)/(kWh/día)")
        self.assertEqual(valor_paso(Paso("", "", "", "", -3, "€"), 2), "−€3.00")
        self.assertEqual(valor_paso(Paso("", "", "", "", 0.5, "personas"), 2), "0.50 personas")
        datos = dict(
            modo="Comparar conformidad",
            antes="100",
            despues="100",
            insumo_antes="10",
            insumo_despues="10",
            defecto_antes="6",
            defecto_despues="2",
            medida_calidad="%",
            unidad_salida="kg",
            unidad_recurso="h",
        )
        resultado = UN_FACTOR.calcular(datos)
        self.assertEqual(resultado.unidad_grafico, "kg/h")
        tasas = {p.titulo: p for p in resultado.pasos}
        self.assertEqual(valor_paso(tasas["Cambio de conformidad"], 2), "4.00 puntos porcentuales")
        self.assertEqual(tasas["Cambio de productividad conforme"].unidad, "%")

    def test_multifactor_documenta_tarifa_horas_y_costos_directos(self):
        datos = dict(
            modo="Escenario individual",
            produccion="12",
            unidad_salida="cajas",
            moneda="EUR",
            insumos=[
                dict(nombre="Trabajo", cantidad="5", unidad="horas", precio="3", es_laboral=True),
                dict(nombre="Transporte", directo="6"),
            ],
        )
        resultado = MULTIFACTOR.calcular(datos)
        pasos = {p.titulo: p for p in resultado.pasos}
        self.assertEqual(pasos["Costo · Base · Transporte"].formula, "Cᵢ = directo")
        self.assertEqual(pasos["Productividad laboral por hora · Base"].unidad, "cajas/h-persona")
        self.assertEqual(pasos["Productividad por costo laboral · Base"].unidad, "cajas/EUR")
        analisis = analizar_datos("multifactor", datos, resultado=resultado)
        self.assertIn(
            ("Trabajo", "Cantidad: 5 h-persona · Costo unitario: 3 EUR/h-persona"), analisis.datos
        )
        self.assertIn(("Transporte", "Costo directo: 6 EUR"), analisis.datos)
        html = informe_html("Prueba", "", analisis, resultado, 3)
        self.assertIn("0.571 cajas/EUR", html)
        self.assertIn("<mfrac>", html)
