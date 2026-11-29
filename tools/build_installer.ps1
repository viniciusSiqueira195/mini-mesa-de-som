param(
    [switch]$SkipTests,
    [switch]$SkipDependencyDownload
)

$ErrorActionPreference = "Stop"
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$installerScript = Join-Path $projectRoot "installer\MiniMesaDeSom.iss"
$versionMatch = [regex]::Match(
    (Get-Content -LiteralPath $installerScript -Raw),
    '#define AppVersion "([^"]+)"'
)
if (-not $versionMatch.Success) {
    throw "Não foi possível ler a versão do instalador."
}
$appVersion = $versionMatch.Groups[1].Value

if (-not (Test-Path -LiteralPath $python)) {
    $python = (Get-Command py.exe, python.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1)
}
if (-not $python -or -not (Test-Path -LiteralPath $python)) {
    throw "Python não encontrado para o build."
}

Push-Location $projectRoot
try {
    if (-not $SkipTests) {
        & $python -m pytest
        if ($LASTEXITCODE -ne 0) {
            throw "A suíte de testes falhou."
        }
    }

    if (-not (Test-Path -LiteralPath (Join-Path $projectRoot "Placasom.exe"))) {
        & .\tools\build_process_capture.ps1
        if ($LASTEXITCODE -ne 0) {
            throw "O componente de captura de programas não foi compilado."
        }
    }

    & $python -m PyInstaller --clean --noconfirm .\MiniMesaDeSom.spec
    if ($LASTEXITCODE -ne 0) {
        throw "O PyInstaller não conseguiu gerar o aplicativo."
    }

    & $python .\tools\verify_frozen_app.py `
        --executable .\dist\MiniMesaDeSom\MiniMesaDeSom.exe `
        --result .\build\frozen-self-test.json
    if ($LASTEXITCODE -ne 0) {
        throw "O executável empacotado falhou no autoteste. Instalador não será gerado."
    }

    if (-not $SkipDependencyDownload) {
        if (-not (Test-Path -LiteralPath (Join-Path $projectRoot ".installer-dependencies\vbcable\vbaudio_cable64_win10.inf"))) {
            & .\installer\prepare_dependencies.ps1
        }
    }

    $compilerCandidates = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"),
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        "C:\Program Files\Inno Setup 6\ISCC.exe"
    )
    $compiler = $compilerCandidates |
        Where-Object { Test-Path -LiteralPath $_ } |
        Select-Object -First 1
    if (-not $compiler) {
        throw "Inno Setup 6 não encontrado. Instale JRSoftware.InnoSetup com o winget."
    }

    & $compiler .\installer\MiniMesaDeSom.iss
    if ($LASTEXITCODE -ne 0) {
        throw "O Inno Setup não conseguiu gerar o instalador."
    }

    $installerPath = Join-Path $projectRoot "installer-output\MiniMesaDeSom-Setup-$appVersion.exe"
    $checksumPath = "$installerPath.sha256"
    $checksum = (Get-FileHash -LiteralPath $installerPath -Algorithm SHA256).Hash.ToLowerInvariant()
    "$checksum *$(Split-Path -Leaf $installerPath)" |
        Set-Content -LiteralPath $checksumPath -Encoding ascii
}
finally {
    Pop-Location
}

Write-Host "Instalador e assinatura SHA-256 gerados em installer-output."
