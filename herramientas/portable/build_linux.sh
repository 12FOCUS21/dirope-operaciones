#!/usr/bin/env bash
# Construye DIROPE Calc para Linux x86_64 (carpeta portable, tar.gz y AppImage).
# Requiere: Python de python-build-standalone con PyInstaller y dependencias,
# patchelf, libz.so.1 (se obtiene con nix-build o DIROPE_LIBZ), appimagetool
# extraído (DIROPE_APPIMAGETOOL) y el comando file.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
FUENTE="${DIROPE_FUENTE:-$RAIZ}"
PYTHON="${DIROPE_PYTHON:-$(command -v python3)}"
BASE_TRABAJO="${DIROPE_TRABAJO:-${TMPDIR:-/tmp}/dirope-build}"
SALIDA="${DIROPE_SALIDA:-$RAIZ/dist/portable/linux}"
APPIMAGETOOL="${DIROPE_APPIMAGETOOL:-/tmp/opencode/tools/appimagetool/AppRun}"

[ -f "$FUENTE/iniciar.py" ] || { echo "No se encontró el proyecto en $FUENTE" >&2; exit 1; }
[ -x "$PYTHON" ] || { echo "No se encontró el Python de compilación en $PYTHON" >&2; exit 1; }
test "$(uname -m)" = x86_64 || { echo "Solo se admite Linux x86_64" >&2; exit 1; }
command -v patchelf >/dev/null || { echo "Falta patchelf en PATH" >&2; exit 1; }
"$PYTHON" -c 'import tkinter, PIL, reportlab, charset_normalizer, PyInstaller' \
  || { echo "Faltan dependencias en $PYTHON" >&2; exit 1; }

LIBZ="${DIROPE_LIBZ:-}"
if [ -z "$LIBZ" ]; then
  if command -v nix-build >/dev/null 2>&1; then
    LIBZ="$(nix-build '<nixpkgs>' -A zlib --no-out-link 2>/dev/null | tail -1)/lib/libz.so.1"
  fi
fi
[ -z "$LIBZ" ] || [ -f "$LIBZ" ] || { echo "DIROPE_LIBZ no apunta a un archivo" >&2; exit 1; }

mkdir -p "$BASE_TRABAJO"
TRABAJO="$(mktemp -d "$BASE_TRABAJO/linux-XXXXXXXX")"
echo "Trabajo y registros conservados en $TRABAJO"
mkdir -p "$TRABAJO/app" "$SALIDA"
cp -a "$FUENTE/iniciar.py" "$FUENTE/src" "$TRABAJO/app/"
cp "$AQUI/dirope.spec" "$AQUI/rthook_icono.py" "$AQUI/rthook_diagnostico.py" \
   "$AQUI/icono.ico" "$AQUI/icono.png" "$AQUI/icono-256.png" "$TRABAJO/"
if [ -n "$LIBZ" ]; then cp -L "$LIBZ" "$TRABAJO/libz.so.1"; fi

cd "$TRABAJO"
"$PYTHON" -m PyInstaller --noconfirm --clean --distpath dist --workpath build dirope.spec \
  > build.log 2>&1 || { tail -40 build.log >&2; exit 1; }
patchelf --set-rpath '$ORIGIN/_internal' dist/dirope-calc/dirope-calc
"$PYTHON" "$AQUI/verificar.py" "$TRABAJO/dist/dirope-calc/dirope-calc"

# Documentación y lanzador dentro de la carpeta portable.
cp "$AQUI/LEEME.txt" "$AQUI/LICENCIAS-TERCEROS.txt" "$AQUI/dirope-calc.desktop" dist/dirope-calc/
cp -a "$AQUI/dirope-calc.desktop" "$SALIDA/dirope-calc.desktop"
tar -C dist -czf "$SALIDA/DIROPE-Calc-Linux-x86_64.tar.gz" dirope-calc

if [ -x "$APPIMAGETOOL" ] && command -v file >/dev/null 2>&1; then
  mkdir -p AppDir/usr/lib AppDir/usr/bin AppDir/usr/share/applications \
    AppDir/usr/share/icons/hicolor/256x256/apps AppDir/usr/share/icons/hicolor/512x512/apps \
    AppDir/usr/share/doc/dirope-calc
  cp -a dist/dirope-calc AppDir/usr/lib/dirope-calc
  ln -sf ../lib/dirope-calc/dirope-calc AppDir/usr/bin/dirope-calc
  cat > AppDir/AppRun <<'APP'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
export LD_LIBRARY_PATH="$HERE/usr/lib/dirope-calc/_internal${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PYTHONNOUSERSITE=1
exec "$HERE/usr/lib/dirope-calc/dirope-calc" "$@"
APP
  chmod +x AppDir/AppRun
  cp "$AQUI/dirope-calc.desktop" AppDir/dirope-calc.desktop
  cp "$AQUI/dirope-calc.desktop" AppDir/usr/share/applications/dirope-calc.desktop
  cp "$AQUI/icono.png" AppDir/dirope-calc.png
  cp "$AQUI/icono.png" AppDir/usr/share/icons/hicolor/512x512/apps/dirope-calc.png
  cp "$AQUI/icono-256.png" AppDir/usr/share/icons/hicolor/256x256/apps/dirope-calc.png
  ln -sf dirope-calc.png AppDir/.DirIcon
  cp "$AQUI/LEEME.txt" "$AQUI/LICENCIAS-TERCEROS.txt" AppDir/usr/share/doc/dirope-calc/
  ARCH=x86_64 "$APPIMAGETOOL" --no-appstream AppDir "$SALIDA/DIROPE-Calc-Linux-x86_64.AppImage"
else
  echo "Aviso: no se generó el AppImage (revisa DIROPE_APPIMAGETOOL y el comando file)." >&2
fi

echo "Linux listo en $SALIDA"
ls -lh "$SALIDA"
