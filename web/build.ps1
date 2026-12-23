param([string]$RaylibRoot='C:\raylib', [switch]$PythonOnly)
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot)
$oldPython=$env:EMSDK_PYTHON
try {
    $files='py/main.py','py/game.py','py/art.py','py/ui.py','py/numeric.py','py/content.py','py/mono.ttf','py/sky.png','py/font-license.txt','py/requirements.txt'
    Compress-Archive -LiteralPath $files -DestinationPath docs/python.zip -Force
    Copy-Item py/sky.png,py/font-license.txt,c/raylib-license.txt -Destination docs
    if (!$PythonOnly) {
        $sdk=Join-Path $RaylibRoot 'emsdk'
        $src=Join-Path $RaylibRoot 'raylib\src'
        $env:EMSDK_PYTHON=(Get-ChildItem "$sdk\python\*\python.exe" | Select-Object -First 1).FullName
        & "$sdk\upstream\emscripten\emcc.bat" c/main.c -std=gnu99 -Wall -Wextra -O2 -DPLATFORM_WEB -I "$src" "$src\libraylib.web.a" `
            -sUSE_GLFW=3 -sSTACK_SIZE=2097152 -sALLOW_MEMORY_GROWTH=1 -sENVIRONMENT=web --embed-file 'py/mono.ttf@mono.ttf' -o docs/game.js
        if ($LASTEXITCODE -ne 0) { throw 'Raylib build failed' }
    }
} finally {
    $env:EMSDK_PYTHON=$oldPython
    Pop-Location
}
