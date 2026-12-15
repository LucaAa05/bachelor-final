$ErrorActionPreference = "Continue"

$PsDir = $PSScriptRoot
$K6Dir = Split-Path -Parent $PsDir
$OutDir = Join-Path $K6Dir "results"
$Iteration = "r0"

$Targets = @(
    @{
        Name      = "azure-fn"
        BaseUrl   = ""
        ApiPrefix = "/api"
    },
    @{
        Name      = "aws-lambda"
        BaseUrl   = ""
        ApiPrefix = ""
    },
    @{
        Name      = "aws-fargate"
        BaseUrl   = ""
        ApiPrefix = ""
    },
    @{
        Name      = "azure-ca"
        BaseUrl   = ""
        ApiPrefix = ""
    }
)

foreach ($t in $Targets) {
    Write-Host "=== Starte Ziel: $($t.Name) ($($t.BaseUrl)) ===" -ForegroundColor Cyan

    & (Join-Path $PsDir "run-ramp-up.ps1") `
        -BaseUrl $t.BaseUrl `
        -ApiPrefix $t.ApiPrefix `
        -RunId "$($t.Name)-ramp-up-$Iteration" `
        -OutDir $OutDir

    & (Join-Path $PsDir "run-soak.ps1") `
        -BaseUrl $t.BaseUrl `
        -ApiPrefix $t.ApiPrefix `
        -RunId "$($t.Name)-soak-$Iteration" `
        -OutDir $OutDir

    & (Join-Path $PsDir "run-spike.ps1") `
        -BaseUrl $t.BaseUrl `
        -ApiPrefix $t.ApiPrefix `
        -RunId "$($t.Name)-spike-$Iteration" `
        -OutDir $OutDir
}