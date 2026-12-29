param(
    [string]$Python = "python",
    [string]$Salida = "",
    [string]$Trabajo = ""
)
# Construcción nativa de Windows; no instala paquetes ni borra carpetas existentes.
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$Aqui = $PSScriptRoot
$Raiz = (Resolve-Path (Join-Path $Aqui "../..")).Path
if (!$Salida) { $Salida = Join-Path $Raiz "dist/portable/windows" }
if (!$Trabajo) { $Trabajo = [IO.Path]::GetTempPath() }
$Salida = [IO.Path]::GetFullPath($Salida)
$Trabajo = Join-Path ([IO.Path]::GetFullPath($Trabajo)) ("dirope-build-" + [guid]::NewGuid().ToString("N"))
if (Test-Path (Join-Path $Salida "DIROPE Calc")) {
    throw "La salida ya contiene DIROPE Calc. Elige otra carpeta para conservarla."
}
& $Python -c "import sys,struct; assert sys.platform == 'win32' and struct.calcsize('P') == 8; import tkinter,PIL,reportlab,charset_normalizer,PyInstaller"
if ($LASTEXITCODE) { throw "Se necesita Python Windows x64 con requirements-build.txt." }
New-Item -ItemType Directory -Force $Trabajo, $Salida | Out-Null
New-Item -ItemType Directory (Join-Path $Trabajo "app") | Out-Null
Copy-Item (Join-Path $Raiz "iniciar.py"), (Join-Path $Raiz "src") (Join-Path $Trabajo "app") -Recurse
foreach ($Nombre in @("dirope.spec", "rthook_icono.py", "rthook_diagnostico.py", "icono.ico", "icono.png")) {
    Copy-Item (Join-Path $Aqui $Nombre) $Trabajo
}
$Anterior = $env:DIROPE_UNO
Push-Location $Trabajo
try {
    foreach ($Unico in @($false, $true)) {
        $env:DIROPE_UNO = if ($Unico) { "1" } else { "0" }
        $Nombre = if ($Unico) { "uno" } else { "carpeta" }
        & $Python -m PyInstaller --noconfirm --clean --distpath "dist-$Nombre" --workpath "build-$Nombre" dirope.spec *> "build-$Nombre.log"
        if ($LASTEXITCODE) {
            Get-Content "build-$Nombre.log" -Tail 40
            throw "Falló la compilación $Nombre. Registros conservados en $Trabajo."
        }
    }
    Copy-Item "dist-carpeta/DIROPE Calc" $Salida -Recurse
    $Carpeta = Join-Path $Salida "DIROPE Calc"
    Copy-Item (Join-Path $Aqui "LEEME.txt"), (Join-Path $Aqui "LICENCIAS-TERCEROS.txt") $Carpeta
    $Unico = Join-Path $Salida "DIROPE-Calc-Windows-x64.exe"
    Copy-Item "dist-uno/DIROPE Calc.exe" $Unico
    foreach ($Exe in @((Join-Path $Carpeta "DIROPE Calc.exe"), $Unico)) {
        & $Python (Join-Path $Aqui "verificar.py") $Exe
        if ($LASTEXITCODE) { throw "Falló el recorrido de $Exe." }
    }
    & $Python (Join-Path $Aqui "crear_zip.py") $Carpeta (Join-Path $Salida "DIROPE-Calc-Windows-x64.zip") "DIROPE Calc"
    if ($LASTEXITCODE) { throw "No se pudo crear el ZIP." }
    Write-Output "Windows verificado en $Salida. Registros de compilación: $Trabajo"
} finally {
    $env:DIROPE_UNO = $Anterior
    Pop-Location
}
