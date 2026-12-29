# Trabajo en equipo

## Preparación

Instala Python 3.10+ con Tkinter y Git. Clona el repositorio y entra en su carpeta. Para probar la app sin instalar paquetes ejecuta `python iniciar.py`; para preparar las dependencias opcionales, usa el lanzador.

## Estilo del código

El archivo `.editorconfig` define cuatro espacios para Python y dos para los archivos web. Los comentarios en español explican decisiones y responsabilidades. Consulta el [recorrido del código](README.md#recorrido-del-código) para seguir un cálculo completo.

Consulta la [organización de carpetas](docs/diseno/ARQUITECTURA.md) antes de mover archivos. Edita `src/` y `web/`; `build/web/` es generado. Guarda aportes y capturas personales en `local/`. `python -B herramientas/limpiar.py` elimina las cachés propias; con `--web` elimina también el sitio construido. Las dependencias offline y `node_modules` permiten reconstruir y verificar el proyecto.

Para reproducir el formato desde la raíz, usa `ruff format .` con Ruff 0.11.12 y `npx prettier@3.5.3 --write web/app.js web/motor.js web/tema.js web/estilos.css pruebas/web/navegador.cjs`. Ambas herramientas son opcionales para el desarrollo. Mantén los marcadores de la plantilla [web/index.html](web/index.html) al editarla.

## Flujo recomendado

1. Actualiza `main`: `git switch main` y luego `git pull --ff-only`.
2. Crea una rama para una tarea: `git switch -c mejora/calidad`.
3. Haz cambios pequeños. No mezcles tareas sin relación.
4. Ejecuta `python -m unittest discover -s pruebas -v` y prueba la interfaz con `python iniciar.py`.
5. Revisa `git diff`, selecciona tus archivos con `git add` y crea un commit descriptivo.
6. Sube tu rama con `git push -u origin mejora/calidad` y abre un pull request en GitHub.
7. Pide revisión a un compañero antes de integrar a `main`.

## Política de ramas y revisión

- `main` debe permanecer publicable. Se integra por pull request con checks aprobados;
  no se usa como espacio de trabajo ni se fuerza su historial.
- Ramas cortas y de una tarea: `mejora/<tema>`, `correccion/<tema>`,
  `integracion/<aporte>` o `docs/<tema>`. No hace falta una rama `develop`
  permanente para este tamaño de equipo.
- Antes de iniciar otra tarea, guarda los cambios en su rama. Para revisar un
  aporte sin interrumpirlos, usa `git worktree add -b integracion/aporte <ruta> origin/<rama>`.
- Revisa el diff completo, las dependencias, los datos y las pruebas del compañero.
  Conserva su autoría: usa merge commit para integrar su serie de commits;
  squash es adecuado para una tarea propia con commits intermedios.
- La revisión humana es recomendable incluso con checks verdes. La configuración
  de `main` debe exigir PR, conversaciones resueltas y checks; puede permitir
  cero aprobaciones obligatorias para que el propietario no quede bloqueado
  cuando no hay otro revisor disponible.
- Tras el merge, elimina únicamente la rama de tarea integrada. Antes comprueba
  `git branch --merged origin/main` o `git branch -r --merged origin/main`.
  No borres ramas ajenas activas, no integradas, ni uses `-D` para limpiar.
- Las versiones se identifican con etiquetas inmutables y Releases, no con ramas
  permanentes `entrega/*`. No muevas ni reutilices `v*` o `r1`.
- No publiques binarios, bibliotecas personales ni archivos de construcción en Git.
  Los artefactos de CI son temporales; una release exige revisión explícita.

La CI separa núcleo y GUI: `DIROPE_SIN_INTERFAZ=1` omite explícitamente las pruebas
que abren ventanas. Se usa para Linux/macOS en la matriz del núcleo. Windows prueba
la GUI nativa y Linux la recorre bajo Xvfb en el workflow portable. macOS **no tiene
certificación gráfica**: las ejecuciones anteriores se bloqueaban dentro de Tk.
El comando local sin esa variable continúa ejecutando la suite completa.

Los nuevos cálculos no deben importar Tkinter; añade pruebas y ejemplos. Antes de agregar paquetes externos, acuerda la dependencia con el equipo. No incluyas credenciales, `.venv`, resultados privados ni `registro.log` en commits.

El propietario debe invitar a los compañeros desde **Settings → Collaborators**. En un repositorio privado los colaboradores necesitan invitación. La licencia de distribución debe acordarse con el equipo; esta entrega no asigna una licencia automáticamente.

## Preparar el ZIP de una versión

Ejecuta `python herramientas/empaquetar.py --ref <etiqueta-o-commit>` desde un repositorio Git. Adjunta `dist/DIROPE-Calc.zip` y `dist/DIROPE-Calc.zip.sha256` en GitHub Releases. Usa siempre el mismo nombre para el ZIP y marca la versión publicada como **Latest**: así se mantiene el enlace directo del README. El empaquetador usa una lista explícita de archivos; no incluye pruebas, `.git`, materiales del curso ni datos locales.

## Probar la edición web

Con Node.js 22+ y Python 3.10+, ejecuta `npm --prefix web ci --ignore-scripts` y `python herramientas/preparar_web.py`. La preparación descarga el runtime fijado en el lock de npm y comprueba las huellas de sus licencias. Sirve `build/web` con `python -m http.server --bind 127.0.0.1 --directory build/web` y abre `http://127.0.0.1:8000/`; no abras el HTML directamente como archivo.

Para la prueba de navegador, ejecuta `npx --no-install playwright install chromium` desde `web/` y `npm --prefix web run probar` desde la raíz. `DIROPE_NAVEGADORES=chromium,firefox,webkit` selecciona los tres motores (instálalos primero). GitHub Actions prueba el sitio y publica el contenido estático en GitHub Pages al actualizar `main`. No subas `build/` ni `node_modules/` al repositorio.
