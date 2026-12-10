$workspaceId = "e27d1254-f03d-452a-951c-be75f922ff1f"
$step = [timespan]::FromMinutes(1)

function Export-LawRange {
    param(
        [Parameter(Mandatory)] [string]$QueryTemplate,
        [Parameter(Mandatory)] [datetimeoffset]$StartUtc,
        [Parameter(Mandatory)] [datetimeoffset]$EndUtc,
        [Parameter(Mandatory)] [string]$OutCsv
    )

    $rowsList = [System.Collections.Generic.List[object]]::new()
    $cur = $StartUtc

    while ($cur -lt $EndUtc) {
        $nxt = $cur + $step
        if ($nxt -gt $EndUtc) { $nxt = $EndUtc }

        $t0 = $cur.UtcDateTime.ToString("yyyy-MM-ddTHH:mm:ssZ")
        $t1 = $nxt.UtcDateTime.ToString("yyyy-MM-ddTHH:mm:ssZ")

        $kql = $QueryTemplate.Replace("__T0__", $t0).Replace("__T1__", $t1)
        $rawJson = az monitor log-analytics query `
            --workspace $workspaceId `
            --timespan "PT24H" `
            --analytics-query $kql `
            --output json

        if ($LASTEXITCODE -ne 0) {
            throw "Log-Analytics-Abfrage fehlgeschlagen fuer [$t0 .. $t1] ($OutCsv)."
        }

        $resp = $rawJson | ConvertFrom-Json
        if ($resp -and $resp.Count -gt 0) {
            $cols = @($resp[0].PSObject.Properties.Name | Where-Object { $_ -ne "TableName" })
            foreach ($item in $resp) {
                $hash = [ordered]@{}
                foreach ($c in $cols) {
                    $val = $item.$c
                    if ($null -ne $val -and ($val -is [System.Collections.IDictionary] -or ($val -is [System.Collections.IEnumerable] -and -not ($val -is [string])))) {
                        $hash[$c] = ($val | ConvertTo-Json -Compress -Depth 4)
                    }
                    else {
                        $hash[$c] = $val
                    }
                }
                $rowsList.Add([PSCustomObject]$hash)
            }
        }

        Write-Host "$OutCsv [$t0 .. $t1]: bisher $($rowsList.Count) Zeilen"
        $cur = $nxt
    }

    $rowsList | Export-Csv -Path $OutCsv -NoTypeInformation -Encoding UTF8
    Write-Host "FERTIG: $OutCsv ($($rowsList.Count) Zeilen)"
}

$fnStart = [datetimeoffset]"2026-12-09T19:44:13Z"
$fnEnd = [datetimeoffset]"2026-12-09T20:07:03Z"

Export-LawRange `
    -QueryTemplate "AppRequests | where TimeGenerated between (datetime(__T0__) .. datetime(__T1__)) | order by TimeGenerated asc" `
    -StartUtc $fnStart `
    -EndUtc $fnEnd `
    -OutCsv "azure-fn-requests-r6.csv"

Export-LawRange `
    -QueryTemplate "AppTraces | where TimeGenerated between (datetime(__T0__) .. datetime(__T1__)) | project TimeGenerated, Message, SeverityLevel, OperationId, Properties | order by TimeGenerated asc" `
    -StartUtc $fnStart `
    -EndUtc $fnEnd `
    -OutCsv "azure-fn-traces-r6.csv"

Export-LawRange `
    -QueryTemplate "FunctionAppLogs | where TimeGenerated between (datetime(__T0__) .. datetime(__T1__)) | order by TimeGenerated asc" `
    -StartUtc $fnStart `
    -EndUtc $fnEnd `
    -OutCsv "azure-fn-logs-r6.csv"

$caStart = [datetimeoffset]"2026-12-09T20:53:40Z"
$caEnd = [datetimeoffset]"2026-12-09T21:16:04Z"

Export-LawRange `
    -QueryTemplate "union ContainerAppConsoleLogs_CL, ContainerAppSystemLogs_CL | where TimeGenerated between (datetime(__T0__) .. datetime(__T1__)) | order by TimeGenerated asc" `
    -StartUtc $caStart `
    -EndUtc $caEnd `
    -OutCsv "azure-ca-logs-r6.csv"