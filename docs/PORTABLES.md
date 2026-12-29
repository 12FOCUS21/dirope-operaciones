# Edición portable de DIROPE Calc (experimental)

> **Estado experimental.** Los portables de DIROPE Calc para Windows x64 y Linux
> x86_64 están en fase experimental. El aporte original procede de la rama `portable`.
> Integrar los scripts no convierte los binarios en una versión estable ni cambia
> GitHub Pages o el ZIP oficial de escritorio. Los ejecutables no se guardan en el repositorio: los scripts de
> [`herramientas/portable/`](../herramientas/portable/) los generan y se
> distribuyen aparte, por ejemplo en una publicación marcada como preliminar.

## Decisión técnica

Se empaquetó la **aplicación de escritorio existente** (Tkinter/Tcl-Tk + motor
Python 3.12) con PyInstaller. No se reescribió la interfaz en egui, Slint ni
WebView y no se añadió React, Electron, navegador ni servidor local. Así se
conservan los 15 métodos, la biblioteca local, los informes HTML/PDF/CSV, los
gráficos y el rendimiento actual, sin duplicar la lógica ni introducir
dependencias pesadas.

Se usó Python 3.12.16 de `python-build-standalone` (compilado para glibc antigua)
en Linux y Windows, con las versiones fijadas del proyecto:
`Pillow 13.0.0`, `ReportLab 4.5.1`, `charset-normalizer 3.5.3` y
`PyInstaller 6.22.3`. El aporte original no modificaba el código de la aplicación.
La revisión de integración añade pruebas y limita el panel de detalles a un cálculo
auxiliar visible a la vez para no agotar superficies gráficas en X11. El motor,
los resultados y los informes completos no cambian. El empaquetado vive en
`herramientas/portable/` y en esta guía.

## Artefactos que generan los scripts

Los scripts escriben en `dist/portable/` (ignorada por Git) de forma
predeterminada. Cada carpeta puede cambiarse con `DIROPE_SALIDA`.

| Archivo | Tamaño aprox. | Uso |
|---|---:|---|
| `windows/DIROPE Calc/` | 43 MB | Carpeta portable lista para ejecutar (`DIROPE Calc.exe` + `_internal/`). |
| `windows/DIROPE-Calc-Windows-x64.zip` | 17.5 MB | La misma carpeta comprimida. |
| `windows/DIROPE-Calc-Windows-x64.exe` | 18 MB | Ejecutable único (se extrae a temporal en cada arranque). |
| `linux/DIROPE-Calc-Linux-x86_64.AppImage` | 22 MB | AppImage con todo incluido, para Linux x86_64. |
| `linux/DIROPE-Calc-Linux-x86_64.tar.gz` | 23 MB | Carpeta portable alternativa si no hay FUSE. |
| `linux/dirope-calc.desktop` | 299 B | Lanzador opcional para el menú Linux. |

## Uso de los portables

Las instrucciones para la persona usuaria se entregan dentro del paquete como
[`LEEME.txt`](../herramientas/portable/LEEME.txt). Resumen:

### Windows x64

1. Descomprime `DIROPE-Calc-Windows-x64.zip` en una carpeta propia (por ejemplo
   `Documentos\DIROPE Calc`) o usa la carpeta `windows/DIROPE Calc/`.
2. Ejecuta `DIROPE Calc.exe` con doble clic. No requiere instalación ni permisos
   de administrador. No muevas el `.exe` fuera de su carpeta: necesita
   `_internal/`.
3. Alternativa en un solo archivo: `DIROPE-Calc-Windows-x64.exe`. Se descomprime
   en una carpeta temporal en cada inicio, por lo que tarda un poco más en abrir.
4. Los ejecutables no están firmados digitalmente. Si SmartScreen avisa de un
   programa sin firma comercial, pulsa **Más información → Ejecutar de todas
   formas** solo si confías en el archivo.

### Linux x86_64

1. AppImage (recomendada):

   ```bash
   chmod +x DIROPE-Calc-Linux-x86_64.AppImage
   ./DIROPE-Calc-Linux-x86_64.AppImage
   ```

   Si FUSE no está disponible, ejecútala sin instalar nada con
   `APPIMAGE_EXTRACT_AND_RUN=1 ./DIROPE-Calc-Linux-x86_64.AppImage` o con
   `./DIROPE-Calc-Linux-x86_64.AppImage --appimage-extract-and-run`.

2. Carpeta portable:

   ```bash
   tar -xzf DIROPE-Calc-Linux-x86_64.tar.gz
   ./dirope-calc/dirope-calc
   ```

Requiere un escritorio X11 o XWayland con bibliotecas gráficas básicas
(X11/Xft y fuentes del sistema). Incluye Python, Tcl/Tk, Pillow, ReportLab y
zlib; no requiere Python del sistema. Los binarios incluidos requieren
glibc 2.27 o posterior (Ubuntu 18.04+, Debian 10+, Fedora 28+).

### Datos, diagnóstico e integridad

- La biblioteca personal, las preferencias y `registro.log` se guardan fuera de
  la carpeta del programa: en Windows `%LOCALAPPDATA%\DIROPE Calc` y en Linux
  `$XDG_DATA_HOME/DIROPE Calc` (normalmente `~/.local/share/DIROPE Calc`).
- El diagnóstico está en **Ajustes → Información y diagnóstico** o se abre
  añadiendo `--diagnostico` al ejecutable. En Windows sin consola se muestra en
  un cuadro de diálogo; en Linux se imprime en la salida estándar.
- Los paquetes publicados pueden acompañarse de `SHA256SUMS.txt` para verificar
  su integridad. Las licencias de los componentes de terceros están en
  [`LICENCIAS-TERCEROS.txt`](../herramientas/portable/LICENCIAS-TERCEROS.txt),
  que se copia dentro de cada paquete.

## Comprobaciones comunicadas por el autor para r1

Los resultados de esta sección pertenecen a la construcción original de `r1`.
La integración añade comprobaciones automatizadas independientes en Windows nativo
y Linux/Xvfb mediante `.github/workflows/portables.yml`. Consulta sus checks antes
de distribuir una compilación nueva; no se garantiza la ausencia total de errores.

Todas las compilaciones finales se comprobaron con el recorrido oficial
`--comprobar-interfaz`, que abre la aplicación real y valida 22 ejemplos, datos
propios, despeje, duplicación de escenario, navegación, borradores, acceso
directo, persistencia, informes HTML/PDF, gráficos y tamaños 960×600 y
1280×760.

| Artefacto | Prueba | Resultado |
|---|---|---|
| `dirope-calc` (tar.gz) | `--diagnostico` y `--comprobar-interfaz` bajo Xvfb | OK; `registro.log` vacío (0 bytes) |
| `DIROPE-Calc-Linux-x86_64.AppImage` | `--comprobar-interfaz` con `APPIMAGE_EXTRACT_AND_RUN=1` bajo Xvfb | OK; `registro.log` vacío |
| ZIP de Windows extraído (onedir) | `--comprobar-interfaz` con Wine 11 bajo Xvfb | OK; `registro.log` vacío |
| `DIROPE-Calc-Windows-x64.exe` (único) | `--comprobar-interfaz` con Wine 11 bajo Xvfb | OK; `registro.log` vacío |
| ZIP de Windows | `zipfile.testzip()` | Sin errores (1021 entradas) |
| Iconos y ventana | Capturas revisadas de Linux (Tk 9.0) y Windows/Wine (Tk 8.6) | Interfaz y textos correctos |

Otras comprobaciones:

- **Diagnóstico**: Linux muestra Python 3.12.16, Tcl/Tk 9.0, Pillow 13.0.0,
  ReportLab 4.5.1; Windows muestra Tcl/Tk 8.6 y las mismas versiones de paquetes.
- **Portabilidad Linux**: las únicas versiones de símbolos GLIBC usadas por los
  binarios incluidos llegan a `GLIBC_2.27` (requiere glibc ≥ 2.27). Se excluyó
  el complemento AVIF de Pillow para no arrastrar `libstdc++`/`libgcc_s`
  recientes. `libz.so.1` va incluida en `_internal` y el ejecutable usa
  `RPATH=$ORIGIN/_internal`.
- **Arranque** (mediana de 3 ejecuciones bajo Xvfb, desde el proceso hasta que la
  ventana está mapeada): Python fuente 287–350 ms; carpeta portable Linux
  348–354 ms; AppImage con extracción y ejecución 463–468 ms. La carpeta
  onedir evita la extracción de un ejecutable único en cada inicio.
- **Aislamiento**: todas las pruebas usaron `XDG_DATA_HOME` temporales o el
  prefijo Wine de pruebas; no se tocaron datos personales.

## Alcance y limitaciones conocidas

- Windows se validó en **Wine 11** sobre Linux, no en una máquina Windows física.
  El binario usa Python oficial para Windows (MSVC) y Tcl/Tk 8.6.
- Linux se validó en NixOS con Xvfb. No se probó el montaje real con FUSE del
  AppImage (se usó `APPIMAGE_EXTRACT_AND_RUN=1` / `appimage-run`); sí se probó
  el mismo contenido ejecutándose desde la carpeta extraída.
- Los ejecutables no están firmados digitalmente. No se incluyó instalador,
  actualizador automático ni firma de código.
- La huella de código del diagnóstico aparece como «No disponible» porque en la
  copia empaquetada el código fuente viaja compilado dentro del ejecutable.
- Solo se generaron binarios **x86_64** (Windows y Linux). No hay build ARM64.
- Es una edición **experimental**: no sustituye la versión estable de `main` ni
  el ZIP oficial de escritorio. La rama `portable` no modifica el código fuente
  de la aplicación.

## Herramientas usadas

- `python-build-standalone` release `20261215`, Python `3.12.16`, variante
  `install_only_stripped`:
  - `cpython-3.12.16+20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz`
    SHA-256 `482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad`
  - `cpython-3.12.16+20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz`
    SHA-256 `51ce1061f62891598a63d3adefd55d4e6381ac82f2d2dbc7fe352511789831da`
- Paquetes instalados con `pip` en ambos Python:
  `Pillow==13.0.0`, `reportlab==4.5.1`, `charset-normalizer==3.5.3`,
  `pyinstaller==6.22.3`.
- `patchelf`, `file`, `zlib` (solo Linux) y `appimagetool` continuo extraído
  (`AppRun` en `/tmp/opencode/tools/appimagetool/AppRun`).
- Wine 11 (`wineWowPackages.stable`) y `xvfb-run` para compilar y probar Windows
  desde Linux.
- NixOS 26.11 como entorno anfitrión; no se instaló nada globalmente.

## Revisión de integración y construcción nativa

- Los directorios de trabajo son únicos y se conservan con sus registros. Los
  scripts no borran recursivamente `DIROPE_TRABAJO` ni una entrega de Windows previa.
- El diagnóstico de un EXE sin consola puede escribirse en el archivo temporal
  `DIROPE_DIAGNOSTICO_ARCHIVO`. Evita el diálogo modal que impedía una prueba automática.
- `verificar.py` exige diagnóstico, código de salida correcto y registro de errores
  vacío tras `--comprobar-interfaz`, con datos aislados y tiempo limitado.
- El ZIP se crea atómicamente y rechaza un destino dentro de la carpeta empaquetada.
- El lanzador Linux no pasa archivos (`%F`) a una aplicación que no admite abrirlos.
- La construcción en GitHub Actions no publica ni reemplaza ninguna release.

En **Windows nativo**, usa un entorno de compilación propio:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r herramientas/portable/requirements-build.txt
.\herramientas\portable\build_windows.ps1 -Python "$PWD\.venv\Scripts\python.exe"
```

PyInstaller es una dependencia de construcción, no de ejecución desde fuentes.
El script genera carpeta, ZIP y EXE único y recorre ambos ejecutables. Si la carpeta
de salida ya existe, usa `-Salida otra-carpeta`; no se borra automáticamente.

En Linux, `DIROPE_PYTHON` usa `python3` de PATH si no se indica otro. `DIROPE_LIBZ`
es opcional en distribuciones convencionales; en NixOS se obtiene con `nix-build`
o se indica explícitamente. El AppImage sigue siendo opcional y necesita
`DIROPE_APPIMAGETOOL`. La CI prueba el tar.gz desde su contenido onedir; no certifica
un AppImage si no se construyó. Un binario creado con el Python del runner tiene
los requisitos ABI de ese entorno; no hereda automáticamente el mínimo glibc 2.27
del artefacto original.

## Reconstrucción del entorno original con Wine

Los scripts de [`herramientas/portable/`](../herramientas/portable/) son los
usados para generar los artefactos. Se ejecutan desde la raíz del repositorio.
Ajusta las rutas con las variables `DIROPE_*` si tu entorno es distinto:
`DIROPE_FUENTE` (por defecto, la raíz del repositorio), `DIROPE_PYTHON`,
`DIROPE_WINPY`, `DIROPE_PYTHON_LINUX`, `DIROPE_TRABAJO`, `DIROPE_SALIDA`,
`DIROPE_LIBZ` y `DIROPE_APPIMAGETOOL`.

### 1. Preparar los Python aislados

```bash
mkdir -p /tmp/opencode/toolchains /tmp/opencode/tools
cd /tmp/opencode/toolchains
# Descargar los dos tar.gz de python-build-standalone indicados arriba y verificar su SHA-256.
tar -xzf 'cpython-3.12.16+20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz' -C linux-python --strip-components=1
tar -xzf 'cpython-3.12.16+20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz' -C win-python --strip-components=1

./linux-python/bin/python3 -m pip install --no-cache-dir \
  'Pillow==13.0.0' 'reportlab==4.5.1' 'charset-normalizer==3.5.3' 'pyinstaller==6.22.3'

# Wine crea el prefijo y se instala lo mismo en el Python de Windows:
WINEPREFIX=/tmp/opencode/wineprefix xvfb-run -a wineboot --init
WINEPREFIX=/tmp/opencode/wineprefix xvfb-run -a wine \
  'Z:\tmp\opencode\toolchains\win-python\python.exe' -m pip install --no-cache-dir \
  'Pillow==13.0.0' 'reportlab==4.5.1' 'charset-normalizer==3.5.3' 'pyinstaller==6.22.3'
```

Para `appimagetool`, descarga el AppImage continuo oficial en
`https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage`,
extráelo (por ejemplo con `appimage-run` en NixOS) y deja su `AppRun` en
`/tmp/opencode/tools/appimagetool/AppRun`, o exporta
`DIROPE_APPIMAGETOOL=/ruta/AppRun`.

### 2. Linux

```bash
LIBZ="$(nix-build '<nixpkgs>' -A zlib --no-out-link | tail -1)/lib/libz.so.1"
nix-shell -p patchelf file --run "
  export DIROPE_LIBZ='$LIBZ'
  export DIROPE_APPIMAGETOOL=/tmp/opencode/tools/appimagetool/AppRun
  bash herramientas/portable/build_linux.sh
"
```

Genera `dist/portable/linux/DIROPE-Calc-Linux-x86_64.AppImage`, el `.tar.gz` y
el `.desktop`. El script copia la especificación, los hooks, el icono y
`libz.so.1` a `/tmp/opencode/dirope-build/linux`, ejecuta PyInstaller y aplica
`patchelf --set-rpath '$ORIGIN/_internal'`.

### 3. Windows

```bash
nix-shell -p wineWowPackages.stable xvfb-run --run \
  "bash herramientas/portable/build_windows.sh"
```

Genera la carpeta `dist/portable/windows/DIROPE Calc`, el ZIP y el ejecutable
único. El script usa `Z:` para traducir las rutas Linux a rutas Windows. La
misma especificación `dirope.spec` sirve para ambos sistemas (`DIROPE_UNO=1`
activa el modo de archivo único).

### 4. Verificación y sumas

```bash
# Carpeta Linux (Xvfb + datos temporales)
mkdir -p /tmp/dirope-xdg && tar -xzf dist/portable/linux/DIROPE-Calc-Linux-x86_64.tar.gz -C /tmp/dirope-xdg
xvfb-run -a -s '-screen 0 1280x960x24' \
  env XDG_DATA_HOME=/tmp/dirope-xdg-datos \
  /tmp/dirope-xdg/dirope-calc/dirope-calc --comprobar-interfaz

# AppImage
APPIMAGE_EXTRACT_AND_RUN=1 xvfb-run -a -s '-screen 0 1280x960x24' \
  env XDG_DATA_HOME=/tmp/dirope-xdg-app \
  dist/portable/linux/DIROPE-Calc-Linux-x86_64.AppImage --comprobar-interfaz

# Windows con Wine (ajusta la ruta Z: a la ubicación real del repositorio)
WINEPREFIX=/tmp/opencode/wineprefix xvfb-run -a -s '-screen 0 1280x960x24' \
  wine 'Z:\ruta\al\repositorio\dist\portable\windows\DIROPE Calc\DIROPE Calc.exe' --comprobar-interfaz

# Sumas de verificación de la carpeta de distribución
cd dist/portable
find . -maxdepth 2 -type f ! -name SHA256SUMS.txt ! -path './herramientas/*' -print0 \
  | sort -z | xargs -0 sha256sum > SHA256SUMS.txt
```

## Archivos de empaquetado

| Archivo | Función |
|---|---|
| `dirope.spec` | Especificación PyInstaller común: datos de `dirope`, ReportLab, metadatos, exclusión de AVIF, `libz`, hooks e icono. |
| `rthook_icono.py` | Fija `iconphoto` en toda ventana Tk con el icono del paquete (sin tocar el código del proyecto). |
| `rthook_diagnostico.py` | En Windows sin consola, `--diagnostico` muestra el resultado en un cuadro de diálogo. |
| `icono.py` + `icono.png`, `icono-256.png`, `icono-64.png`, `icono.ico` | Genera y conserva el icono de la marca (barras ascendentes azules). |
| `build_linux.sh` | Compila onedir, aplica RPATH, arma el `.tar.gz` y el AppImage. |
| `build_windows.sh` | Compila onedir y onefile con Wine, crea el ZIP y prueba el diagnóstico. |
| `crear_zip.py` | ZIP portable con carpeta raíz `DIROPE Calc/`. |
| `dirope-calc.desktop` | Entrada de escritorio para Linux. |
| `LEEME.txt` | Instrucciones para la persona usuaria; se copia dentro de cada paquete. |
| `LICENCIAS-TERCEROS.txt` | Avisos y textos de licencias de los componentes incluidos; se copia dentro de cada paquete. |

Los artefactos binarios (`dist/`, ejecutables, ZIP, AppImage y `build/`) no se
versionan en la rama `portable`. Tampoco se versionan `local/`, entornos
virtuales ni registros de ejecución.
