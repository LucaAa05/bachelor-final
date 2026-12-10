$ErrorActionPreference = "Continue"

$PsDir = $PSScriptRoot
$K6Dir = Split-Path -Parent $PsDir
$OutDir = Join-Path $K6Dir "results"
$Iteration = "r6"

$Targets = @(
    @{
        Name      = "azure-fn"
        BaseUrl   = "https://fn-api-benchmark-neu-gggbhfatahfbftck.northeurope-01.azurewebsites.net"
        ApiPrefix = "/api"
    },
    @{
        Name      = "aws-lambda"
        BaseUrl   = "https://rs6ufva73ib7yof6ooahiwuq3e0wwjqf.lambda-url.eu-central-1.on.aws"
        ApiPrefix = ""
    },
    @{
        Name      = "aws-fargate"
        BaseUrl   = "http://3.64.58.47:8080"
        ApiPrefix = ""
    },
    @{
        Name      = "azure-ca"
        BaseUrl   = "https://ca-api-benchmarrk.agreeableglacier-d91f5844.northeurope.azurecontainerapps.io"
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