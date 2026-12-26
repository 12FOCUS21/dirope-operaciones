# Abrir DIROPE Calc

## En un navegador

**[Abrir DIROPE Calc sin instalar Python](https://12focus21.github.io/dirope-operaciones/)**. Usa un navegador moderno y conexión a internet para cargar el motor. No necesitas descargar un ZIP ni ejecutar un `.bat`. Si no carga, pulsa **Reintentar** o usa la edición de escritorio.

1. En **Práctica a desarrollar**, elige un ejercicio del 1 al 7 en el orden de `DIROPE.01.docx`. Los casos creados fuera del Word están en **Ejercicios complementarios** (8A, 8B y 9). Puedes abrirlos o editar el formulario sin esperar al motor.
2. Lee el enunciado y las notas junto a los recuadros. Si un dato dice `2.5 kg`, escribe `2.5` en la cantidad y `kg` en la unidad. Para `4 %`, escribe `4` en el campo de porcentaje.
3. Pulsa **Calcular** cuando se habilite. Si hay un aviso junto a un recuadro, corrígelo y vuelve a calcular.
4. Descarga el informe HTML si lo quieres conservar. Puedes abrirlo para imprimir o guardar en PDF si tu navegador lo ofrece. La web no guarda la biblioteca al cerrar la página.

En la cabecera puedes elegir **Claro, Oscuro o Aurora**. El navegador recuerda tu tema; cambiarlo conserva el formulario y el resultado abierto. Las tarjetas de área recuperan el último método usado y su borrador durante la sesión. Las herramientas de calidad incluyen las guías **Qué necesitas / Qué obtienes**.

## En el escritorio (sin conexión)

**[Descargar DIROPE-Calc.zip](https://github.com/12FOCUS21/dirope-operaciones/releases/latest/download/DIROPE-Calc.zip)** · [Versiones publicadas](https://github.com/12FOCUS21/dirope-operaciones/releases)

1. Instala **Python 3.10 o superior con Tcl/Tk** si aún no lo tienes. En Windows puedes obtenerlo en [python.org](https://www.python.org/downloads/windows/). El ZIP no es un instalador de Python.
2. Elige **Extraer todo** y abre la carpeta `DIROPE Calc`. No abras el lanzador dentro del ZIP.
3. En Windows, ejecuta `Abrir_programa.bat`. En macOS o Linux, usa `python3 preparar.py` desde la carpeta extraída.
4. Si necesitas paquetes adicionales, el lanzador te dirá cuáles son, para qué sirven y si requiere internet. Instala solo con **Sí**. Con **No** puedes calcular, usar tu biblioteca y exportar HTML sin instalar paquetes.
5. En **Inicio**, abre un caso numerado de **Práctica a desarrollar** o de **Ejercicios complementarios** y sigue las notas en **Datos**. También puedes usar tu propio ejercicio.

En Windows x64 con CPython 3.10–3.14, el ZIP incluye los paquetes para instalar sin conexión. Si ya usas DIROPE, puedes extraer esta copia en otra carpeta: los ejercicios guardados residen en la carpeta de datos, no en la carpeta del programa.

## Herramientas de calidad y gráficos

En **Inicio → Gestión de calidad** elige Pareto, Ishikawa, medias y rangos, gráfica p o Cp/Cpk. Pulsa **Cargar ejemplo**, revisa sus campos y filas en **Datos** y usa **Ver resultado**. Hay 13 ejemplos de calidad también accesibles desde Inicio.

Los resultados incluyen gráficos y tablas. Puedes añadir y quitar filas, cambiar la unidad física cuando corresponda y volver al desarrollo. **Exportar** ofrece HTML, PDF y CSV. En la web, **Ver gráficos y tablas** abre esa sección del informe. El CSV conserva las cifras del cálculo, independientemente de los decimales visibles.

Para exponer la aplicación, consulta `GUIA_PRESENTACION.md`.

## Si algo no abre

- **Si un campo no responde o un cálculo se queda esperando**, pulsa **Refrescar aplicación**. En escritorio está en la cabecera y también se activa con **Ctrl+R**: abre de nuevo la interfaz y conserva los datos, los borradores y la biblioteca. En la web recarga el motor sin cerrar la pestaña ni borrar los borradores; si el motor falla, usa **Reintentar**. No recargues la pestaña con el navegador si quieres conservar lo que escribiste.
- El botón de escritorio necesita que la ventana aún responda. Si Windows indica que no responde y tienes que cerrarla, los cálculos guardados se conservan, pero puedes perder lo que todavía no guardaste.
- Comprueba que extrajiste `iniciar.py`, `preparar.py`, `src/` y `dependencias/` junto al lanzador.
- Usa `Abrir_programa.bat --diagnostico` en Windows, o `python3 iniciar.py --diagnostico` en macOS/Linux. Dentro de la app está en **Ajustes → Información y diagnóstico**.
- Si aparece un error al pulsar un botón, anota la acción y adjunta el fragmento reciente de `registro.log`. El diagnóstico indica la ruta. No compartas la carpeta de datos completa.
