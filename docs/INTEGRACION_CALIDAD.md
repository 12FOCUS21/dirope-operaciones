# Integración selectiva del ZIP del compañero

## Alcance local

Integración sobre `mejora/interfaz-y-precision`, tomando como referencia el commit `9260705` y el archivo importado `DIROPE_Calc_2.zip`, conservado ahora en `local/aportes/`. La aplicación reúne cuatro módulos y quince métodos. Los siete ejercicios oficiales mantienen su numeración y referencias.

## Aportes incorporados

| Aporte del ZIP | Integración en esta aplicación |
|---|---|
| Pareto | Conteos enteros, agrupación de nombres repetidos, orden decreciente, acumulado y corte exacto del 80 %. |
| Ishikawa | Categorías y causas editables, diagrama extensible en altura y distinción entre hipótesis y evidencia. |
| X̄–R | Medias y rangos, centro observado o nominal, constantes para n = 2…10, dos gráficos con unidades y límites. |
| Gráfica p | Conteos validados, centro ponderado y límites por muestra para tamaños iguales o distintos. |
| Cp/Cpk | Índices potencial y laterales, Cpk con signo, conformidad normal estimada y curva con especificaciones. |
| Trece ejemplos | Datos adaptados al formato común, sin colisión con los ejercicios oficiales del Word. |
| Exportación de tablas y gráficos | SVG en HTML, vectores en PDF y CSV sin redondeo de presentación. |
| Productividad monetaria | Se aprovecha el método existente «Multifactor → Valor por calidad» y se añade su gráfico por categoría. |

## Decisiones técnicas

- El cálculo reside en `src/dirope/modulos/calidad.py`. Usa los validadores comunes, fracciones de las entradas decimales y funciones matemáticas de Python. La raíz cuadrada y la distribución normal se evalúan en coma flotante, sin redondeos intermedios de presentación.
- La gráfica p decide las señales mediante la comparación racional exacta de la distancia al centro al cuadrado y nueve veces la varianza. Así, una muestra en el límite no se marca fuera por la aproximación de la raíz.
- Una unidad editable como «casos» no convierte una media fraccionaria en un entero. La conformidad normal conserva intervalos pequeños próximos a la media y colas representables; si el intervalo se pierde por la escala numérica, devuelve un aviso de validación.
- `Paso` y `Resultado` contienen el procedimiento, las tablas y los gráficos; escritorio, web e informes consumen esos mismos resultados.
- `src/dirope/graficos.py` compone los trazos vectoriales para Canvas, SVG y ReportLab. No importa Tkinter. La curva normal usa el eje estandarizado z, explicado junto con la media y la desviación en su unidad física.
- El asistente conserva los identificadores al editar y utiliza la biblioteca existente en `DIROPE Calc`. Las escrituras de JSON, HTML, PDF y CSV son atómicas.
- La web sigue ejecutando Python mediante Pyodide/Web Worker y admite el despliegue estático existente.
- Los nuevos ejemplos se cargan como recurso del paquete y se incluyen en `dirope.zip` al preparar la web. No se añaden dependencias de ejecución.

## Resultado de la comparación

El gráfico `GraficoBarras` de productividad era idéntico en el ZIP y en la rama local; el principal avance estaba en las cinco herramientas de calidad. El ZIP también llevaba copias duplicadas del motor y un entorno `.venv` de aproximadamente 350 MB sin comprimir.

Las cinco pruebas de precisión de la rama local aprobaron antes de integrar. Al aplicarlas al ZIP fallaron cuatro métodos de prueba: falsas diferencias entre costos equivalentes y pérdida de avisos de magnitudes demasiado pequeñas. La integración conserva el motor y las protecciones actuales.

Las cinco pruebas propias del ZIP aprobaron en un entorno temporal con sus dependencias. Este resultado comprueba su cobertura declarada, pero no sustituye las regresiones de precisión ni las nuevas pruebas de la integración.

## Límites explícitos

- Pareto usa frecuencias de casos enteras; no interpreta textos ni demuestra causalidad.
- X̄–R recibe medias y rangos ya calculados, de subgrupos de igual tamaño. Se marcan puntos estrictamente fuera de límites. No se implementan reglas de corridas, tendencias ni todas las reglas de Nelson/Western Electric.
- La gráfica p usa límites binomiales aproximados a tres sigmas. No es una carta de múltiples defectos por artículo.
- Cp/Cpk recibe la desviación estándar; no determina por sí solo estabilidad ni normalidad. El área conforme es una estimación del modelo. El dibujo normal se limita a ±8 sigmas como máximo y señala los límites externos en la leyenda.
- Los ejemplos del ZIP sin unidad física documentada usan «unidades», editable por el usuario. No se les atribuyen unidades inventadas.
- CSV tiene formato largo: Sección, Fila, Dato, Valor y Unidad. Incluye todos los pasos y todas las celdas; las cifras conservan el valor numérico del resultado, no el formato visual de decimales.
- Los tres PDF importados describen la arquitectura anterior. No se han regenerado como documentación de esta integración.

Consulta `VERIFICACION.md` para los resultados de las comprobaciones y `GUIA_PRESENTACION.md` para un recorrido breve.
