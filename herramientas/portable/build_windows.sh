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
BASE_TRABAJO="${DIROPE_TRABAJO:-${TMPDIR:-/tmp}/dirope-build}"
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

mkdir -p "$BASE_TRABAJO"
TRABAJO="$(mktemp -d "$BASE_TRABAJO/windows-XXXXXXXX")"
echo "Trabajo y registros conservados en $TRABAJO"
if [ -e "$SALIDA/DIROPE Calc" ]; then
  echo "La carpeta de salida ya existe. Usa otra DIROPE_SALIDA para conservarla." >&2
  exit 1
fi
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

# El EXE sin consola escribe el diagnóstico en un archivo, sin un diálogo bloqueante.
export DIROPE_DIAGNOSTICO_ARCHIVO
DIROPE_DIAGNOSTICO_ARCHIVO="$(ruta_wine "$TRABAJO/diagnostico.txt")"
for EXE in "$SALIDA/DIROPE Calc/DIROPE Calc.exe" "$SALIDA/DIROPE-Calc-Windows-x64.exe"; do
  ejecutar_wine "$(ruta_wine "$EXE")" --diagnostico
  grep -q 'Python: ' "$TRABAJO/diagnostico.txt" || { echo "Falló el diagnóstico de $EXE" >&2; exit 1; }
  rm -- "$TRABAJO/diagnostico.txt"
done

echo "Windows listo en $SALIDA"
ls -lh "$SALIDA"
