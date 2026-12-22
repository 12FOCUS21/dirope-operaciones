# Verificación de DIROPE Calc

## Integración de calidad — 22 de diciembre de 2026

Entorno de esta revisión: Windows 11, Python 3.12.7, Tcl/Tk 8.6, Pillow 13.0.0 y ReportLab 4.5.1. Las pruebas usan bibliotecas temporales.

| Comprobación | Resultado observado |
|---|---|
| Suite completa | **187 pruebas aprobadas**, sin omisiones, en 243.851 s |
| Calidad sin paquetes opcionales | **23 pruebas aprobadas** con `python -S`; 13 ejemplos y referencias numéricas independientes |
| Escritorio sin paquetes opcionales | Recorrido aprobado de **22 ejemplos**, persistencia, borradores, navegación, gráficos y tamaños 960×600 y 1280×760 |
| Edición y gráficos Tk | Añadir/quitar filas, errores por celda, cambio de tema, rueda sobre los gráficos, guardado, copia y reapertura aprobados en la suite completa |
| Navegador real | **15 métodos** en Chrome mediante Playwright/Chromium; ancho de 360 px, gráficos, tablas, HTML, CSV y recuperación del motor aprobados |
| Cálculo web local | Sin nuevas solicitudes HTTP al calcular después de cargar el motor |
| Exportaciones | HTML y PDF reales de los 15 métodos y sus ejemplos; CSV sin redondeo visual y escrituras atómicas |
| Fórmulas | Cobertura completa de símbolos, constantes, funciones y operadores en el banco y ejemplos |
| Contraste | **162 pares**, cero fallos |
| Sintaxis y diagnóstico | Compilación Python y diagnóstico local aprobados; revisión Ruff de errores de sintaxis y nombres indefinidos aprobada |

La revisión corrigió falsas señales de la gráfica p en límites exactos, truncamiento de medias al usar una unidad editable como «casos», pérdida de probabilidades pequeñas próximas a la media, leyendas incompletas y foco incorrecto al añadir filas en la web. Los conteos de las tablas usan espacio sin salto para miles; el CSV conserva los valores numéricos.

En ejecuciones previas aparecieron dos fallos intermitentes de visibilidad de controles Tk. Los recorridos aislados, la suite completa final y la comprobación general sin paquetes opcionales terminaron correctamente. Se mantienen las comprobaciones de visibilidad; no se omiten ni se atribuye una causa no confirmada.

Comandos principales ejecutados desde la raíz:

```text
python -m unittest discover -s pruebas -v
python -S -m unittest pruebas.test_calidad -v
python -S iniciar.py --comprobar-interfaz
python herramientas/verificar_contraste.py
python -m compileall -q src pruebas herramientas iniciar.py preparar.py
python iniciar.py --diagnostico
python herramientas/preparar_web.py
```

Prueba web en este Windows:

```powershell
$env:CHROME_BIN = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
node pruebas/web/navegador.cjs
```

La integración continua comprueba también la web en los pull requests. Esta sección acredita las ejecuciones locales; los resultados remotos se consultan en GitHub Actions. Firefox, WebKit, macOS y Linux no se volvieron a validar localmente para esta integración. El alcance funcional y los requisitos pendientes siguen documentados en [Integración de calidad](INTEGRACION_CALIDAD.md) y [Viabilidad](VIABILIDAD.md).

## Historial: revisión de estabilidad — 27 de noviembre de 2026

Entorno local: Windows, Python 3.12.7, Tcl/Tk 8.6 y ReportLab 4.5.1.
Los ensayos de biblioteca emplean carpetas temporales, no los ejercicios personales.

## Comprobaciones realizadas

| Área | Resultado |
|---|---|
| Pruebas automatizadas | 125 pruebas aprobadas, con ReportLab disponible |
| Cálculos | Banco de 1 000 casos con referencias independientes, ejemplos originales y entradas inválidas |
| Persistencia | Guardado, reapertura, edición, copias, archivos dañados y fallos de disco |
| Entradas | Ayudas para cada campo, 1 000 casos válidos, tipos incorrectos, límites, relaciones entre campos y corrección desde Tk en los 10 métodos |
| Interfaz general | Ejemplos, navegación guiada y directa, borradores, biblioteca, informes y gráficos |
| Recuadros de fórmulas | Columnas proporcionadas, apilado, actualización, copia y términos de sustituciones |
| Adaptación | Anchos grandes y pequeños, temas Claro/Oscuro/Aurora y escala aumentada; Aurora sin Pillow |
| Navegación mixta | 180 acciones, sin errores de interfaz |
| Sin Pillow | Comprobación general de interfaz aprobada con `DIROPE_SIN_PILLOW=1` |
| Copia limpia de Windows | Lanzador y diagnóstico probados en una ruta con espacios y acento. Comprobación de interfaz desde otro directorio sin paquetes opcionales (`python -S`) |
| Preparación de paquetes | Se verificaron los siete archivos y sus hashes. Instalación real sin índice de pip en un entorno limpio de Windows x64 con Python 3.12, `pip check` y comprobación de interfaz aprobados. El consentimiento, la cancelación y el modo básico se prueban de forma automatizada. |
| No conformes | Desplegable real en los tres temas; vacío rechazado, cero explícito y equivalencia de 5 unidades o 4 % sobre 125 |
| Exportación | HTML y PDF de los 10 métodos y ejemplos originales; contenido escapado y explicaciones extensas paginadas |
| Protección de exportaciones | Fallos simulados de sincronización, reemplazo y generación conservan el documento anterior |
| Contraste | 162 pares comprobados, sin fallos |
| Fondo Aurora | 441 puntos del degradado: texto ≥ 7:1 y controles ≥ 3:1; redimensionado, caché, limpieza de tareas y alternativa sin Pillow |
| Sintaxis | Compilación de los archivos Python sin errores |

Una ejecución general de interfaz superó su límite de 120 segundos durante los cambios de tamaño. Una repetición con diagnóstico terminó correctamente; esto no acredita un objetivo formal de rendimiento.

La revisión de entradas detectó un ciclo de ajuste del ancho de los mensajes en páginas ocultas. Se corrigió evitando recalcular el ancho de texto hasta que el control es visible, y las pruebas de cambio de método y recuperación de entradas pasan. La comprobación general, su variante sin Pillow y las 180 acciones mixtas se repitieron correctamente tras estos cambios. Aurora se inspeccionó también mediante una captura de su propia ventana con mensajes de entrada inválida.

La revisión del degradado amplió el fondo al área de trabajo, conservando tarjetas blancas y botones principales azul oscuro. Se repitieron las 110 pruebas, las comprobaciones generales con y sin Pillow, las 180 acciones mixtas y el contraste de las tres paletas. Se inspeccionó una captura de la propia ventana con el fondo actualizado. Fuentes y decisiones en [Aurora](diseno/AURORA.md).

La revisión de conformidad corrigió una excepción reproducible al introducir exponentes fuera de rango. Ahora aparece un aviso de campo en vez del diálogo genérico. Se añadió diagnóstico local y una comprobación de instalación completa en el lanzador de Windows. No se reprodujo el fallo del equipo que envió la captura al elegir el método: para confirmar su causa falta el `registro.log` de ese equipo.

## Edición web y desarrollo visible

- En Chromium, Firefox y WebKit se comprobaron los diez métodos, los ejercicios fijados, los avisos de entrada, la exportación HTML y el ancho de 360 px. Se simuló una primera carga fallida y se comprobó **Reintentar**. No se observaron solicitudes HTTP nuevas al calcular.
- En Windows, la prueba de Desarrollo con Lakefront verifica que se dibujen la fórmula y la sustitución al abrir el paso y que **Detalle del cálculo** salte a su contenido sin usar la rueda. El salto espera a que Tk coloque ese panel en el lienzo.

## Cambio de ejercicio y recuperación (v0.2.3–v0.2.4)

- Pasaron **139 pruebas automatizadas** y **360 acciones mixtas** de escritorio. Las pruebas de regresión escriben con eventos de teclado tras cambios rápidos de ejercicio, comprueban que los menús no retengan el control de la entrada y verifican que editar el enunciado justo antes de **Continuar** no devuelva al planteamiento.
- La recuperación de escritorio se comprobó desde el botón, **Ctrl+R** y el aviso de error, conservando los datos en edición, los borradores por método y la biblioteca. También pasó la comprobación general sin paquetes opcionales (`python -S iniciar.py --comprobar-interfaz`).
- En Chromium, Firefox y WebKit se simuló un motor que dejaba de responder. Se comprobó el reinicio manual y el aviso de espera agotada, y se volvió a calcular tras **Reintentar** sin perder los datos.
- GitHub Actions detectó que Tk en Windows con Python 3.10 no reconoce `ISO_Left_Tab`. La versión 0.2.4 registra esa tecla solo en X11 y conserva **Mayús+Tab** para retroceder en los menús.

## Arranque y fluidez (v0.2.5)

- En Windows con Python 3.12 se compararon cinco arranques por versión, en procesos nuevos y con bibliotecas temporales vacías. Desde la creación de la aplicación hasta completar las tareas iniciales de Tk, la mediana bajó de **2,50 s** (v0.2.4) a **0,96 s**. Se excluyeron la importación inicial y el lanzador de paquetes. Los tiempos pueden variar según el equipo.
- En Chromium, Firefox y WebKit se mantuvo detenido el inicio de Pyodide mientras se abría y editaba un ejercicio. Al liberar la carga, el formulario conservó los cambios y el foco, y pudo calcular. También se comprobó la edición durante un fallo de carga y su recuperación.

## Fórmulas, resultados y unidades

- Se comprueba la unidad del resultado y del gráfico para los diez métodos. En una comparación con productividad inicial cero no se ofrece un porcentaje: el resultado principal es la diferencia de productividad, no la diferencia de producción.
- Las sustituciones del banco de 1 000 casos se vuelven a evaluar desde su notación. Hay pruebas específicas para operandos diminutos, porcentajes frente a puntos porcentuales, unidades compuestas y redondeo de personal junto a un entero exacto.
- Los siete ejercicios del curso tienen pruebas de orden de los pasos principales. La productividad laboral de Lakefront aparece en el desarrollo guiado y el cambio de horas-persona precede al cálculo de personal adicional cuando no se declara una plantilla.
- En los informes, la fórmula, la sustitución y el resultado permanecen juntos. El PDF dibuja fracciones y signos de techo cuando caben; para expresiones largas usa texto ajustable. El HTML mantiene las expresiones anchas dentro de su propio recuadro.

## Protección y mantenimiento

- Núcleo, formato e informes separados de Tkinter.
- Ejecución local sin internet. ReportLab sigue siendo opcional y no se añadieron dependencias.
- Informes escritos en un temporal junto al destino y reemplazados solo al completarse.
- Descripciones centralizadas y pruebas de cobertura de términos en las fórmulas actuales. Los símbolos nuevos requieren descripción explícita.
- Integración continua ampliada para ejecutar PDF, interfaz y contraste en Windows. El resultado remoto solo podrá comprobarse tras publicar los cambios.

## Pendiente o fuera de esta verificación

- La prueba intensiva anterior de los 1 000 ejercicios por Tk fue cancelada por reinicio del servidor, no aprobada. En esta revisión se validó el banco completo sin interfaz y la corrección de entradas por Tk en los 10 métodos, no se afirma una nueva ejecución intensiva completa por Tk.
- Inspección visual manual de todas las páginas de exportación y combinaciones de pantalla.
- Validación local en macOS y Linux, lectores de pantalla y medición formal de cobertura y rendimiento.
- Ejecutable sin Python y exportación nativa a Word/Excel: siguen pendientes según `VIABILIDAD.md`.

Estas comprobaciones no demuestran ausencia de todos los errores posibles. Comandos reproducibles en el [README](../README.md#verificación).
