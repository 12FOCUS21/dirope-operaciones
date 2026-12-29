# DIROPE Calc

Calculadora de productividad, capacidad y gestión de calidad, en el navegador o en el escritorio.

> **[Abrir DIROPE Calc en el navegador](https://12focus21.github.io/dirope-operaciones/)** · **[↓ Descargar ZIP de escritorio](https://github.com/12FOCUS21/dirope-operaciones/releases/latest/download/DIROPE-Calc.zip)**
>
> En la web no necesitas ejecutar un `.bat` ni instalar Python. Si prefieres usar la aplicación sin internet, descarga y extrae el ZIP; esa edición sí requiere Python con Tkinter.

**Contexto:** proyecto universitario de Dirección de Operaciones, desarrollado como aplicación web y de escritorio para practicar cálculos de productividad y capacidad.

[Recorrido del código en Visual Studio](#recorrido-del-código) · [Inicio rápido](#inicio-rápido) · [Verificación](#verificación) · [Edición portable (experimental)](#edición-portable-experimental)

### 📌 Práctica a desarrollar

[Abre los ejercicios fijados al inicio de DIROPE Calc](https://12focus21.github.io/dirope-operaciones/#practica). La edición de escritorio también los muestra en **Inicio → Práctica a desarrollar**. Cada acceso abre una copia editable del ejercicio.

| Ejercicio en `DIROPE.01.docx` | Tema | Problema del libro |
|---|---|---|
| 1 | Chuck Sox: cajas de madera | 1.1 |
| 2 | Lori Cook: paquetes para exámenes | 1.5 |
| 3 | Kleen Karpet: limpieza de alfombras | 1.8 |
| 4 | Lakefront Manufacturing: ahorro energético | 1.9 |
| 5 | Charles Lackey: personal adicional | 1.13 |
| 6 | Susan Williams: prendas de distinta calidad (adicional) | 1.17 |
| 7 | Charles Lackey: contratación o batidora (adicional) | 1.14 |

En **Ejercicios complementarios**, fuera del Word del curso, están **8A: Placas — calidad y productividad laboral**, **8B: Placas — costos y productividad multifactor** y **9: Mesa de ayuda — conformidad**. El banco generado mantiene su propia numeración por método.

**Recursos:** [Guía para empezar](docs/INICIO_RAPIDO.md) · [Versiones publicadas](https://github.com/12FOCUS21/dirope-operaciones/releases) · [Índice de documentación](docs/README.md) · [Contribuir](CONTRIBUTING.md)

## Edición portable (experimental)

> **Aviso:** los portables de DIROPE Calc para Windows x64 y Linux x86_64 están en **fase experimental**. El aporte original de la rama `portable` se conserva en la etiqueta `r1`. Los scripts de [`herramientas/portable/`](herramientas/portable/) permiten construir y verificar nuevas copias; su integración no reemplaza GitHub Pages ni el ZIP oficial de escritorio. Los binarios se distribuyen aparte y no se guardan en Git.

Esta edición empaqueta la misma aplicación de escritorio (Tkinter/Tcl-Tk y motor Python 3.12) con PyInstaller para funcionar sin instalar Python, sin navegador y sin conexión. Conserva los 15 métodos, la biblioteca local, los informes HTML/PDF/CSV, los gráficos y los temas Claro, Oscuro y Aurora. Los cálculos auxiliares se consultan individualmente en Detalle para evitar superficies excesivas en Linux; el informe conserva todas las operaciones.

Consulta la [guía de portables experimentales](docs/PORTABLES.md) para conocer los artefactos, las instrucciones de uso, las limitaciones, la verificación realizada y los pasos para reconstruirlos.

## Inicio rápido

### Navegador

Abre el enlace en un navegador moderno con JavaScript y WebAssembly. Puedes elegir un ejercicio o editar sus datos mientras se carga el motor. La primera apertura necesita internet; el botón **Calcular** se habilita cuando el motor está listo. Los cálculos se realizan dentro del navegador, sin enviar los datos. Cada recuadro explica qué escribir y señala qué corregir.

La web incluye los quince métodos y el informe con fórmulas, sustituciones y gráficos, descargable en HTML y con resultados en CSV. Para un PDF, abre el informe y usa la impresión del navegador. Las tarjetas de área permiten cambiar de módulo y recuperar el último método usado durante la sesión. La edición web no guarda ejercicios al cerrar la página ni sincroniza la biblioteca de escritorio. Si no carga, usa **Reintentar** o el ZIP de escritorio.

### Escritorio

En Windows, abre `Abrir_programa.bat`. En macOS o Linux puedes usar `python3 preparar.py` con una instalación de Python que incluya Tk. La versión actual se verificó en Windows. `python iniciar.py` sigue disponible para abrir la aplicación directamente, sin asistente de instalación.

Si descargaste el ZIP de GitHub, **extrae la carpeta completa** antes de abrir la aplicación. No ejecutes el `.bat` dentro del ZIP ni lo copies por separado: debe estar junto a `iniciar.py` y `src/`. En Windows, el lanzador verifica Python 3.10 o superior con Tkinter. Pillow no es obligatorio y ReportLab solo es necesario para exportar PDF directamente.

El lanzador comprueba que Tk abra y que se puedan cargar las versiones de Pillow, ReportLab y charset-normalizer. **Solo si faltan o son incompatibles**, indica qué versiones se instalarían, para qué sirve cada paquete y si se usará internet. Selecciona **Sí** para autorizar la creación de un entorno local (`.venv-dirope/`) junto al programa. **No** abre el modo básico —cálculos, historial y HTML— sin instalar ni descargar nada. Si el entorno ya pasa la comprobación, no vuelve a instalar.

El repositorio incluye los paquetes para **Windows x64 con CPython 3.10–3.14**, que se instalan sin internet y con verificación SHA-256. En otras plataformas, o si faltan los archivos incluidos, el lanzador puede ofrecer descargarlos de PyPI con autorización. Python con Tcl/Tk se instala por separado; el lanzador no lo instala ni requiere permisos de administrador. Si la carpeta del programa no admite escritura, extráela a una carpeta propia, como Documentos.

En **Inicio**, abre una de las cuatro tarjetas o continúa un cálculo guardado. Cada módulo se prepara al abrirlo por primera vez e incluye ejemplos editables en **Planteamiento**. En **Datos**, usa **Ver resultado** cuando las entradas sean válidas o avanza por Identificación y Desarrollo para revisar el procedimiento. Cambiar de módulo conserva el borrador de cada uno durante la sesión.

| Módulo | Cálculos disponibles |
|---|---|
| Un factor | Productividad individual, comparación, producción o recurso requerido, y productividad ajustada por conformidad. |
| Multifactor | Costos unitarios y directos, composición de costos, productividad con hasta dos alternativas frente al escenario inicial, y valor producido por categorías de calidad. |
| Capacidad y personal | Meta directa o crecimiento porcentual, horas-persona, personal requerido y diferencia respecto de la capacidad disponible. |
| Gestión de calidad | Pareto, Ishikawa, medias y rangos X̄–R, gráfica p con tamaños variables, y capacidad Cp/Cpk. |

Usa punto decimal y espacios para agrupar miles, como `1 500.25`. Las comparaciones comparten unidades y moneda. Mantén el mismo período para la producción y los recursos de cada escenario. La aplicación usa los datos estructurados que ingresas y el enunciado es opcional.

### Apariencia: Claro, Oscuro y Aurora

En la cabecera, **Tema → Claro / Oscuro / Aurora** cambia la apariencia al instante, sin reiniciar ni perder entradas o resultados, tanto en escritorio como en navegador. Las paletas distinguen cabecera, área de trabajo y tarjetas; el verde identifica resultados y el ámbar, notas y supuestos. En escritorio, la preferencia queda en `ajustes/preferencias.json`; en la web, se guarda únicamente el tema en el almacenamiento local del navegador. Si ese almacenamiento está bloqueado, puedes cambiar la apariencia durante la visita. Los informes exportados conservan su diseño claro de impresión.

**Aurora** usa un fondo ambiental lavanda–cian, tarjetas blancas, texto azul tinta y acciones principales azul oscuro. El degradado ocupa el entorno del contenido; los campos permanecen sobre superficies opacas. Consulta el [diseño de Aurora en escritorio](docs/diseno/AURORA.md).

### Entradas y mensajes de ayuda

Cada campo dice qué significa, muestra un ejemplo concreto y aclara si es opcional. Escribe el número sin unidades ni símbolos: `2.5`, `1 500.25` o `25` para el 25 %. También se admite notación científica como `1e3`. No se admiten comas decimales, guiones bajos, NaN ni infinito. El crecimiento puede ser negativo hasta −100 %; los no conformes no pueden superar la producción o 100 %, según la medida seleccionada.

Puedes escribir y pegar sin que se bloquee el teclado. Los errores aparecen junto al campo y con borde de aviso; al intentar continuar se señalan los datos faltantes y se enfoca el primer campo incorrecto. Las filas de insumos muestran sus propios mensajes: cantidad y costo unitario, o costo directo, pero no ambos costos simultáneamente. No se guarda una resolución con entradas inválidas. Al corregirlas se elimina el aviso y se vuelve a calcular.

En **Un factor → Comparar conformidad**, «No conformes» son las unidades que no cumplen los requisitos de calidad. Si 5 de 125 unidades no cumplen, escribe `5` al elegir **Cantidad**, o `4` al elegir **%**. En ambos casos quedan 120 unidades conformes. Usa la misma medida en los dos escenarios. Si no hubo unidades no conformes, escribe `0`; dejar el campo vacío no confirma que no hubo defectos.

Las horas por trabajador y las horas-persona totales son variables distintas. El personal requerido en la interfaz se redondea hacia arriba. Si registras una plantilla, la diferencia de personal se calcula frente a ella. Si indicas la producción actual, también puedes ver las horas adicionales respecto de esa producción.

En **Resultados** puedes volver al procedimiento, copiar el informe y exportar a HTML, PDF o CSV. El CSV conserva los valores del cálculo sin redondeo de presentación, en columnas Sección/Fila/Dato/Valor/Unidad.

### Gráficos y ejemplos de calidad

En **Inicio → Ejemplos de gestión de calidad** hay 13 casos editables aportados por el compañero y adaptados al motor común. También se accede desde la tarjeta **Gestión de calidad**. Sus tablas permiten añadir y quitar filas; el procedimiento, los borradores y la biblioteca funcionan igual que en productividad.

- **Pareto:** barras de frecuencia, porcentaje acumulado y referencia del 80 %. Agrupa causas con el mismo nombre.
- **Ishikawa:** diagrama de causas posibles por categoría, con el efecto que se investiga.
- **X̄–R:** cartas de medias y rangos, unidad física, líneas LCI/LC/LCS y puntos fuera de límites.
- **Gráfica p:** proporción no conforme y límites específicos para el tamaño de cada muestra.
- **Cp/Cpk:** curva normal estandarizada, especificaciones y área conforme sombreada. Los índices se interpretan bajo estabilidad; la conformidad estimada supone normalidad.

Los gráficos son vectoriales y se incluyen en HTML y PDF; las tablas conservan los valores para consulta y exportación. En navegador, **Ver gráficos y tablas** lleva a los resultados del informe. El módulo de valor por calidad también muestra el valor producido por categoría. La integración no añade paquetes de ejecución: funciona con Python/Tkinter y el motor web existente; PDF continúa usando ReportLab opcional.

Consulta el [detalle de integración](docs/INTEGRACION_CALIDAD.md) y el [recorrido para la presentación](docs/GUIA_PRESENTACION.md).

Cada herramienta de calidad detalla **Qué necesitas** y **Qué obtienes**. Las filas están numeradas y conservarán sus datos al añadir o eliminar otras. Ishikawa adapta el espacio al texto de las causas y al efecto; sus categorías y leyendas comparten el diseño de escritorio, HTML y PDF.

El desarrollo muestra la fórmula, los valores sustituidos y el resultado con su unidad. En capacidad se ven las cifras exactas que justifican redondear el personal hacia arriba. Un cambio de 94 % a 98 % de conformidad se muestra como **4 puntos porcentuales**; no se confunde con la variación porcentual de productividad.

### Recuperar la aplicación

Si un control no responde, pulsa **Refrescar aplicación**. En escritorio también puedes usar **Ctrl+R**: reconstruye la interfaz y conserva los datos, los borradores y la biblioteca. En la web, el botón reinicia el motor sin cerrar la pestaña; si aparece un aviso de fallo, usa **Reintentar**. El botón de escritorio necesita que la ventana aún responda.

## Mi biblioteca de ejercicios

- Cada ejercicio válido se guarda automáticamente al entrar en **Desarrollo** o usar **Ver resultado**. Las previsualizaciones y entradas inválidas no se guardan. Si falla el guardado, aparece un aviso y se conserva el borrador.
- Se conservan título, enunciado, datos, fecha, fórmulas, sustituciones, resultados sin redondear y una copia del informe con la precisión visible al guardar.
- En **Inicio → Ver todos / Buscar** puedes buscar por título, enunciado o datos, filtrar por módulo, abrir un ejercicio, consultar su resolución guardada sin recalcular o eliminarlo con confirmación.
- Editar y resolver de nuevo actualiza el mismo ejercicio. **Guardar copia**, en Resultados, crea otro registro independiente para conservar variantes. No hay historial de versiones de un mismo registro.
- Al abrir se recalcula con la versión actual del programa; **Ver resolución guardada** muestra el informe conservado. Los ejercicios antiguos siguen disponibles y reciben la resolución completa al abrirlos.
- Los borradores que todavía no se han desarrollado no se guardan automáticamente. **Guardar cálculo** permite reintentar un guardado fallido.

La minibase usa archivos JSON versionados (uno por ejercicio), con escritura atómica; no requiere servidor, internet ni dependencias nuevas. En Windows se encuentra en `%LOCALAPPDATA%/DIROPE Calc`, en macOS en `~/Library/Application Support/DIROPE Calc` y en Linux en `$XDG_DATA_HOME/DIROPE Calc` o `~/.local/share/DIROPE Calc`. Para respaldarla, cierra la aplicación y copia esa carpeta completa. Los datos se guardan localmente sin cifrado; no publiques esa carpeta si contiene información privada.

### Práctica inicial resuelta

`python cargar_practica.py` importa bajo demanda los siete ejercicios del Word y los complementarios. Son nueve ejercicios en diez registros, porque Placas tiene dos partes. Cada registro incluye el enunciado, entradas editables y resolución completa. Repetir la carga no duplica ni sobrescribe los registros existentes, aunque conserven un título anterior. No necesitas importar nada para abrir un ejercicio desde Inicio.

### Cambiar de método y banco de práctica

**¿Qué calcular?** conserva un borrador independiente por opción durante la sesión: título, enunciado, datos e identidad del ejercicio guardado. Al elegir otra opción por primera vez, se presenta un formulario limpio; al volver, se recuperan sus datos. No se convierte automáticamente una tabla de costos en categorías de calidad ni se sobrescribe un ejercicio de otro método. Volver a desarrollar recalcula el resultado. El selector **Ejemplo** muestra únicamente ejemplos compatibles; se desactiva su botón si no hay ninguno. **Nuevo problema** limpia solo el método activo, previa confirmación cuando corresponde. Al cerrar se avisa también de borradores en opciones no visibles.

En **Inicio → Banco de práctica** hay **1 000 ejercicios sintéticos: 100 por cada uno de los 10 métodos de productividad y capacidad**. Filtra por método y abre el caso para resolverlo. Solo se incorpora a tu biblioteca personal al desarrollarlo. Los casos varían producciones, recursos, defectos en cantidades y porcentajes, costos directos o unitarios, número de insumos y alternativas, monedas, unidades, períodos, crecimientos negativos y plantillas opcionales. Los resultados de referencia se calculan de forma independiente con fracciones racionales, no copiando la salida del módulo que se evalúa.

**Planteamiento** presenta el caso en prosa; **Datos** agrupa los campos editables por tema y conserva las tablas de insumos y categorías. **Identificación** y **Desarrollo** muestran fracciones apiladas y notación matemática sin instalar LaTeX. Usa **Ctrl+C** sobre una fórmula enfocada para copiar su versión en texto.

Las fórmulas y expresiones tienen recuadros que explican variables, términos y operaciones. Se sitúan a la derecha cuando hay espacio y debajo en ventanas estrechas. El componente se comparte entre método, pasos y detalles auxiliares; las explicaciones de los términos se mantienen en `src/dirope/leyendas.py`. Una fórmula futura con símbolos nuevos debe añadir sus descripciones y pruebas: no se interpreta automáticamente el significado de variables desconocidas.

`python herramientas/generar_banco.py` escribe los enunciados, datos y respuestas de referencia en `ejemplos/banco_generado.json`. La semilla fija permite repetir exactamente las pruebas y no modifica la biblioteca personal.

Al final de **Resultados → Informe completo**, puedes leer el ejercicio de corrido, o usar **Exportar** para guardar PDF o HTML. El HTML se adapta al ancho de la pantalla y muestra fórmula, sustitución y resultado en cada paso, sin una tabla de procedimiento. Para generar PDF A4 directamente, instala la dependencia opcional ReportLab una vez:

```text
python -m pip install -r requirements.txt
```

La aplicación y la exportación funcionan localmente después de instalarla. Los cálculos, el historial, la copia y la exportación HTML funcionan con Python y Tcl/Tk.

HTML y PDF separan fórmula y sustitución de sus explicaciones en dos columnas, con resultados independientes. Las exportaciones se escriben primero en un archivo temporal junto al destino y solo reemplazan el anterior si la operación termina correctamente.

## Si aparece un error en otro equipo

Los avisos que aparecen junto a los campos se corrigen en **Datos**. Si aparece «No se pudo completar la operación», copia el detalle técnico de la ventana y abre **Ajustes → Información y diagnóstico**. Si la ventana no abre, desde la carpeta extraída ejecuta:

```text
Abrir_programa.bat --diagnostico
```

Alternativa: `python iniciar.py --diagnostico` en Windows o `python3 iniciar.py --diagnostico` en macOS y Linux. La huella distingue copias del código, incluso sin Git. Para comprobar el arranque de una ventana de Tk en ese mismo intérprete, ejecuta `python -m tkinter` (o `py -3 -m tkinter` si el diagnóstico muestra que el lanzador usa ese Python).

Comparte el diagnóstico, el método, el paso exacto y las últimas líneas de `registro.log` relacionadas con el error. En Windows puedes abrir `%LOCALAPPDATA%\DIROPE Calc` desde el Explorador. No compartas toda la carpeta: contiene ejercicios personales. El diagnóstico no lee esos ejercicios, pero las rutas pueden mostrar tu nombre de usuario.

## Recorrido del código

La [arquitectura y organización de carpetas](docs/diseno/ARQUITECTURA.md) explica qué se edita, qué se genera y cómo limpiar cachés. Los aportes originales y PDF de presentación se conservan localmente en `local/`.

Abre la carpeta que contiene `iniciar.py` en Visual Studio o Visual Studio Code. Para ejecutar la aplicación de escritorio desde la terminal, usa `python iniciar.py` con Python 3.10 o posterior y Tkinter.

Para seguir un cálculo, elige **Un factor → Comparar escenarios**. Con 240 piezas en 30 horas y luego 360 en 36 horas, la productividad pasa de 8 a 10 piezas por hora. El cambio es del 25 %. Puedes seguir esos valores en este orden.

| Paso | Archivo y punto de entrada |
|---|---|
| 1. Abrir la ventana | [iniciar.py](iniciar.py) llama a [`ejecutar`](src/dirope/interfaz/ventana.py). La clase `Aplicacion` gestiona el inicio y crea un panel por módulo. |
| 2. Leer los datos | En [asistente.py](src/dirope/interfaz/asistente.py), `Panel.obtener_resultado` recoge los campos y llama a [`errores_entrada`](src/dirope/entradas.py). |
| 3. Aplicar las fórmulas | [productividad.py](src/dirope/modulos/productividad.py) dirige el caso a [`factor_flexible`](src/dirope/modulos/variantes.py). En [nucleo.py](src/dirope/nucleo.py), `productividad` divide piezas entre horas y `cambio_pct` compara ambos valores. |
| 4. Mostrar y guardar | [modelos.py](src/dirope/modelos.py) define `Paso` y `Resultado`. [informe.py](src/dirope/informe.py) genera el informe y [historial.py](src/dirope/historial.py) guarda los ejercicios de escritorio. |

En el navegador, [web/app.js](web/app.js) recoge el formulario y [web/motor.js](web/motor.js) ejecuta Python en segundo plano. [`resolver`](src/dirope/web.py) usa los mismos cálculos y el mismo informe HTML que el escritorio.

Los [ejercicios del curso](src/dirope/practica_inicial.py) y el [banco generado](ejemplos/) están separados. En [pruebas/](pruebas/) encontrarás los casos de regresión y en [herramientas/](herramientas/) los scripts para generar ejemplos, comprobar el contraste y empaquetar ambas ediciones. El recorrido automático de escritorio está en [comprobacion.py](src/dirope/interfaz/comprobacion.py) y se ejecuta con `python iniciar.py --comprobar-interfaz`.

## Verificación

```text
python -m unittest discover -s pruebas -v
python iniciar.py --comprobar-interfaz
python pruebas/comprobar_banco_interfaz.py
python pruebas/comprobar_navegacion.py
python herramientas/verificar_contraste.py
```

La comprobación de interfaz recorre 22 ejemplos (9 anteriores y 13 de calidad), datos propios, cambios de módulo, edición, duplicación de insumos, acceso directo a resultados, guardado y reapertura, informes y gráficos. El banco sintético mantiene sus 1 000 casos de productividad y capacidad; calidad tiene referencias y pruebas específicas. Consulta los [requisitos pendientes para la versión 1.0](docs/VIABILIDAD.md).

Consulta la [última verificación](docs/VERIFICACION.md) y sus limitaciones.

La prueba intensiva recorre los 1 000 ejercicios por la interfaz real, con acceso directo y desarrollo guiado, escritura y lectura en una carpeta temporal, cambios Claro/Oscuro y pares de métodos con borradores guardados o sin guardar. Las pruebas del núcleo añaden miles de mutaciones inválidas: vacíos, texto, negativos, NaN/Infinity, booleanos, denominadores nulos, monedas incompatibles, filas contradictorias, porcentajes fuera de dominio, sobreflujo y límites decimales de personal. No se afirma cobertura exhaustiva de todos los errores posibles ni validación de otros sistemas operativos.

Las pruebas de recuadros verifican anchos grandes y pequeños, ambos temas, escala aumentada y funcionamiento sin Pillow. Las pruebas PDF requieren ReportLab; si no está instalado se omiten explícitamente. Las pruebas Tk se omiten si el entorno no tiene pantalla disponible. La integración continua incluye una ejecución Windows con ReportLab, comprobación de interfaz y contraste, además de la matriz sin dependencias opcionales.

Los ejemplos 1.14 y 1.17 usan los datos de Heizer y Render, *Principios de administración de operaciones*, 7.ª edición, capítulo 1. [Enunciados del capítulo](https://matrixeducacion.com/wp-content/uploads/2023/07/Libro-5-Heizer-and-Render-Principios-de-Operaciones.pdf)

Consulta `CONTRIBUTING.md` para colaborar. Conserva los documentos privados del curso fuera de las publicaciones del proyecto.
