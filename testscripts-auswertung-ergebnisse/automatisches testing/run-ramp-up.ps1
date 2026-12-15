param(
    [Parameter(Mandatory = $true)][string]$BaseUrl,
    [string]$ApiPrefix = "",
    [Parameter(Mandatory = $true)][string]$RunId,
    [string]$OutDir = "",
    [string]$ReadRatio = "0.8",
    [string]$SleepSec = "0.1"
)

$K6Dir = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($OutDir)) {
    $OutDir = Join-Path $K6Dir "results"
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$CsvFile = Join-Path $OutDir "requests_$RunId.csv"
$K6Script = Join-Path $K6Dir "ramp-up.js"

k6 run `
    -e BASE_URL="$BaseUrl" `
    -e API_PREFIX="$ApiPrefix" `
    -e RUN_ID="$RunId" `
    -e READ_RATIO="$ReadRatio" `
    -e SLEEP_SEC="$SleepSec" `
    "$K6Script" 2>&1 | ForEach-Object {
    $line = $_.ToString()
    if ($line -match 'CSV_HEADER;(.+)$') {
        $matches[1].Trim() -replace ';', ',' | Out-File -FilePath $CsvFile -Encoding utf8
    }
    elseif ($line -match 'CSV_ROW;(.+)$') {
        $matches[1].Trim() -replace ';', ',' | Add-Content -Path $CsvFile -Encoding utf8
    }
    else {
        Write-Host $line
    }
}