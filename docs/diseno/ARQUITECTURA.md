# Arquitectura de DIROPE Calc

## Organización del directorio

| Carpeta | Contenido y criterio |
|---|---|
| `src/dirope/` | Fuente única del motor, validación, formatos, informes y adaptador JSON. |
| `src/dirope/modulos/` | Casos de uso de productividad, capacidad y calidad. |
| `src/dirope/interfaz/` | Controles de escritorio, navegación y temas. `calidad.py` edita observaciones; `graficos.py` representa resultados. |
| `web/` | Fuentes HTML/CSS/JavaScript y manifiestos de desarrollo. `src/dirope/web.py` es su adaptador Python, no una segunda interfaz. |
| `pruebas/` | Referencias numéricas y regresiones; `web/` contiene el recorrido de navegador. |
| `herramientas/` | Generación, empaquetado, contraste y limpieza. |
| `docs/` | Guías vigentes; `diseno/historico/` reúne briefs, planes y especificaciones anteriores. |
| `ejemplos/` | Banco sintético reproducible. Los recursos de ejecución de calidad viven dentro del paquete Python. |
| `dependencias/wheels/` | Paquetes para instalación offline. Las variantes de Pillow corresponden a versiones distintas de Python. |
| `local/` | Aportes originales, PDF y material de presentación del equipo. Ignorada por Git. |
| `build/web/` | Sitio generado para probar o publicar; se reconstruye desde `src/` y `web/`. |
| `dist/` | ZIP de distribución y su suma de verificación, generados desde un commit. |

Los lanzadores permanecen en la raíz para conservar el arranque con doble clic. La biblioteca personal reside en la carpeta de datos del sistema, fuera de este árbol.

Las carpetas `__pycache__` contienen bytecode regenerable, no copias del proyecto. `web/node_modules` conserva las herramientas y el runtime fijados por npm; `build/web/runtime` es su copia de distribución. Ambas tienen funciones diferentes. Para limpiar las cachés propias: `python -B herramientas/limpiar.py`. Añade `--ver` para listar o `--web` para retirar también el sitio generado. No se recorren los materiales de `local/`, las dependencias ni las entregas.

## Decisión

Mantener **un solo motor de cálculo en Python**, sin Tkinter, JavaScript, red ni persistencia en el núcleo. El escritorio llama al motor directamente; la web lo ejecuta con Pyodide en un Web Worker. Los dos usan los mismos datos de práctica, reglas, pasos e informes. **No añadir un servidor ni reescribir el motor** para mejorar la presentación.

## Separación de responsabilidades

| Capa | Tecnología y responsabilidad |
|---|---|
| Dominio | Python, `dataclasses`, `Decimal` y `Fraction` para operaciones y decisiones exactas. Produce `Resultado`, `Paso`, gráficos y tablas. Las raíces y probabilidades normales usan coma flotante validada. Los adaptadores no recalculan las fórmulas. |
| Escritorio actual | Tkinter/ttk. Mantiene el ZIP con Python y Tcl/Tk y el trabajo sin conexión. La biblioteca local sigue usando JSON versionado; no se toca al actualizar la interfaz. |
| Web actual | HTML, CSS y JavaScript nativos. GitHub Pages puede servirlos sin backend; el formulario se habilita antes de Pyodide. MathML presenta fracciones y exponentes sin descargar una biblioteca de fórmulas. |
| Exportación | HTML autocontenido, CSV sin redondeo de presentación y ReportLab opcional para PDF. `graficos.py` compone una escena vectorial compartida; Canvas, SVG y PDF solo la representan. |
| Verificación | Framework de Python `unittest`: referencias numéricas independientes, relectura de sustituciones, orden de los pasos, unidades y pruebas de Tk. Playwright comprueba la web y el diseño móvil. |

## Fluidez y presentación

- Los módulos se crean al abrirlos. La pantalla de Identificación se construye al visitarla y se reutiliza mientras conserve el mismo análisis.
- Las observaciones se cargan una vez por fila. Añadir una fila o quitar otra conserva los controles y datos restantes.
- El lienzo vectorial agrupa eventos de tamaño y reutiliza los trazos si no cambiaron ancho, precisión o tema; cancela sus tareas al destruirse.
- La validación usa las mismas claves de campo en escritorio y web. Los errores de campos vacíos permanecen hasta corregirse.
- Ishikawa distribuye categorías, causas y efecto en bloques con altura adaptable; utiliza paneles adicionales cuando hay más de seis categorías.
- Las guías «Qué necesitas / Qué obtienes» de calidad se mantienen en `calidad_datos.py` y se comparten entre las dos interfaces.

## Cuándo cambiar de tecnología

- **PySide6 (Qt for Python)** es el candidato para un rediseño de escritorio, si se busca una interfaz con tablas más completas, navegación por teclado y una distribución autocontenida. Antes de migrar, prototipar un solo módulo y comparar arranque, tamaño del instalador, calidad al ampliar la escala, accesibilidad y condiciones de licencia/distribución. El motor, las pruebas y el formato del historial se mantienen.
- **FastAPI** tendría sentido si aparece un requisito de cuentas, sincronización o una API para terceros. Debería envolver ese mismo motor, con un contrato de datos versionado. No conviene hoy: exigiría servidor, conexión para calcular y decisiones sobre protección de datos. **Django** sería razonable solo si se requiere además un portal con administración y autenticación.
- **Streamlit o Dash** son útiles para prototipos y demostraciones, pero su modelo con servidor activo no encaja mejor que GitHub Pages y Tkinter con el requisito actual de cálculo local y funcionamiento sin conexión en el escritorio. Un framework de interfaz web como React o Vue se justifica si crece la complejidad de navegación, no para quince métodos de esquema común.

## Contrato de presentación

1. El procedimiento muestra las operaciones en orden de dependencia; un detalle complementario no reemplaza un cálculo pedido por el enunciado.
2. Cada paso conserva por separado fórmula, sustitución, explicación, valor y unidad. En cálculos de personal se muestran los operandos exactos del techo.
3. Los informes y pantallas comparten los valores, diferencian porcentajes de puntos porcentuales y no convierten automáticamente unidades ni monedas declaradas por el usuario.
