#!/usr/bin/env bash
# Construye DIROPE Calc para Windows x64 desde Linux usando Wine + PyInstaller.
# Requiere: wine en PATH, un prefijo Wine (WINEPREFIX), Python de Windows con
# PyInstaller/Pillow/ReportLab/charset-normalizer, xvfb-run si no hay DISPLAY
# y un Python Linux para crear el ZIP.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
FUENTE="${DIROPE_FUENTE:-$RAIZ}"
WINPY="${DIROPE_WINPY:-/tmp/opencode/toolchains/win-python/python.exe}"
PYLINUX="${DIROPE_PYTHON_LINUX:-/tmp/opencode/toolchains/linux-python/bin/python3}"
TRABAJO="${DIROPE_TRABAJO:-/tmp/opencode/dirope-build/win}"
SALIDA="${DIROPE_SALIDA:-$RAIZ/dist/portable/windows}"

[ -f "$FUENTE/iniciar.py" ] || { echo "No se encontró el proyecto en $FUENTE" >&2; exit 1; }
[ -f "$WINPY" ] || { echo "No se encontró Python de Windows en $WINPY" >&2; exit 1; }
command -v wine >/dev/null || { echo "Falta wine en PATH" >&2; exit 1; }
[ -x "$PYLINUX" ] || PYLINUX="$(command -v python3 || true)"
[ -n "$PYLINUX" ] || { echo "Falta un python3 Linux para crear el ZIP" >&2; exit 1; }

export WINEPREFIX="${WINEPREFIX:-/tmp/opencode/wineprefix}"
export WINEDEBUG="${WINEDEBUG:--all}"
export WINEDLLOVERRIDES="${WINEDLLOVERRIDES:-mscoree,mshtml=}"

ruta_wine() { printf 'Z:%s' "${1//\//\\}"; }
ejecutar_wine() {
  if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null 2>&1; then
    xvfb-run -a wine "$@"
  else
    wine "$@"
  fi
}

if [ ! -d "$WINEPREFIX/drive_c" ]; then
  ejecutar_wine wineboot --init >/dev/null 2>&1 || true
  wineserver -w || true
fi

rm -rf "$TRABAJO"
mkdir -p "$TRABAJO/app" "$SALIDA"
cp -a "$FUENTE/iniciar.py" "$FUENTE/src" "$TRABAJO/app/"
cp "$AQUI/dirope.spec" "$AQUI/rthook_icono.py" "$AQUI/rthook_diagnostico.py" \
   "$AQUI/icono.ico" "$AQUI/icono.png" "$TRABAJO/"
cd "$TRABAJO"

# 1) Carpeta portable (recomendada: sin extracción en cada arranque).
unset DIROPE_UNO
ejecutar_wine "$(ruta_wine "$WINPY")" -m PyInstaller --noconfirm --clean \
  --distpath "$(ruta_wine "$TRABAJO/dist")" --workpath "$(ruta_wine "$TRABAJO/build")" \
  "$(ruta_wine "$TRABAJO/dirope.spec")" > build.log 2>&1 || { tail -40 build.log >&2; exit 1; }

rm -rf "$SALIDA/DIROPE Calc"
cp -a "$TRABAJO/dist/DIROPE Calc" "$SALIDA/DIROPE Calc"
cp "$AQUI/LEEME.txt" "$AQUI/LICENCIAS-TERCEROS.txt" "$SALIDA/DIROPE Calc/"
"$PYLINUX" "$AQUI/crear_zip.py" "$SALIDA/DIROPE Calc" "$SALIDA/DIROPE-Calc-Windows-x64.zip" "DIROPE Calc"

# 2) Ejecutable único (cómodo; se descomprime en una carpeta temporal al iniciar).
export DIROPE_UNO=1
ejecutar_wine "$(ruta_wine "$WINPY")" -m PyInstaller --noconfirm --clean \
  --distpath "$(ruta_wine "$TRABAJO/dist-uno")" --workpath "$(ruta_wine "$TRABAJO/build-uno")" \
  "$(ruta_wine "$TRABAJO/dirope.spec")" > build-uno.log 2>&1 || { tail -40 build-uno.log >&2; exit 1; }
unset DIROPE_UNO
cp "$TRABAJO/dist-uno/DIROPE Calc.exe" "$SALIDA/DIROPE-Calc-Windows-x64.exe"

# Comprobación mínima de ambos ejecutables.
ejecutar_wine "$(ruta_wine "$SALIDA/DIROPE Calc/DIROPE Calc.exe")" --diagnostico 2>/dev/null \
  | tr -d '\r' | grep -q '^Python: 3.12' || { echo "Falló el diagnóstico de la carpeta Windows" >&2; exit 1; }
ejecutar_wine "$(ruta_wine "$SALIDA/DIROPE-Calc-Windows-x64.exe")" --diagnostico 2>/dev/null \
  | tr -d '\r' | grep -q '^Python: 3.12' || { echo "Falló el diagnóstico del EXE único" >&2; exit 1; }

echo "Windows listo en $SALIDA"
ls -lh "$SALIDA"
