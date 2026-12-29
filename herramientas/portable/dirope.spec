# -*- mode: python ; coding: utf-8 -*-
"""Especificación de PyInstaller para DIROPE Calc (Windows y Linux)."""

import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, copy_metadata

AQUI = Path(SPECPATH)
RAIZ = AQUI / "app"
ES_WINDOWS = sys.platform == "win32"
UNO = os.environ.get("DIROPE_UNO") == "1"
NOMBRE = "DIROPE Calc" if ES_WINDOWS else "dirope-calc"
ICONO = AQUI / "icono.ico"
ICONO_PNG = AQUI / "icono.png"

sys.path.insert(0, str(RAIZ / "src"))

datas = collect_data_files("dirope")
datas += collect_data_files("reportlab")
datas += [(str(ICONO_PNG), "recursos")]
datas += copy_metadata("Pillow")
datas += copy_metadata("reportlab")
datas += copy_metadata("charset-normalizer")

binarios = []
LIBZ = AQUI / "libz.so.1"
if not ES_WINDOWS and LIBZ.is_file():
    # zlib no está en la lista de bibliotecas del sistema en algunas distribuciones
    # (por ejemplo NixOS); se incluye junto a la aplicación.
    binarios.append((str(LIBZ), "."))

hiddenimports = ["PIL._tkinter_finder"]

excludes = [
    "doctest",
    "ensurepip",
    "idlelib",
    "lib2to3",
    "pip",
    "pydoc",
    "pydoc_data",
    "setuptools",
    "test",
    "tkinter.test",
    "turtledemo",
    # La comprobación de interfaz usa unittest.mock.
    # El formato AVIF no se usa y su complemento exige libstdc++ reciente.
    "PIL.AvifImagePlugin",
    "PIL._avif",
]

a = Analysis(
    [str(RAIZ / "iniciar.py")],
    pathex=[str(RAIZ / "src")],
    binaries=binarios,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[str(AQUI / "rthook_icono.py"), str(AQUI / "rthook_diagnostico.py")],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

comunes = dict(
    name=NOMBRE,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICONO) if ES_WINDOWS else None,
)

if UNO:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], **comunes)
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, **comunes)
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name=NOMBRE,
    )
