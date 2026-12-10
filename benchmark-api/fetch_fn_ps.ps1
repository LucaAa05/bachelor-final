$appId = "57dd48ef-5f11-4e90-ab44-42ff453790a9"
$start = [datetimeoffset]"2026-12-08T20:45:23Z"
$end = [datetimeoffset]"2026-12-08T21:08:22Z"
$step = [timespan]::FromMinutes(1)

$token = az account get-access-token --resource "https://api.applicationinsights.io" --query accessToken -o tsv
$headers = @{
    Authorization  = "Bearer $token"
    "Content-Type" = "application/json"
}

function Export-AiTableFast {
    param(
        [string]$Table,
        [string]$OutCsv,
        [string]$ProjectClause = ""
    )

    $rowsList = [System.Collections.Generic.List[object]]::new()
    $cur = $start

    while ($cur -lt $end) {
        $nxt = $cur + $step
        if ($nxt -gt $end) { $nxt = $end }

        $t0 = $cur.ToString("yyyy-MM-ddTHH:mm:ssZ")
        $t1 = $nxt.ToString("yyyy-MM-ddTHH:mm:ssZ")

        $proj = if ($ProjectClause) { " | project $ProjectClause" } else { "" }
        $kql = "$Table | where timestamp between (datetime($t0) .. datetime($t1))$proj | order by timestamp asc"
        $body = @{ query = $kql } | ConvertTo-Json -Compress

        $resp = Invoke-RestMethod -Method Post -Uri "https://api.applicationinsights.io/v1/apps/$appId/query" -Headers $headers -Body $body
        $tbl = $resp.tables[0]
        $cols = @($tbl.columns | ForEach-Object { $_.name })
        $colCount = $cols.Count

        foreach ($row in $tbl.rows) {
            $hash = [ordered]@{}
            for ($i = 0; $i -lt $colCount; $i++) {
                $val = $row[$i]
                if ($null -ne $val -and ($val -is [System.Collections.IDictionary] -or ($val -is [System.Collections.IEnumerable] -and -not ($val -is [string])))) {
                    $hash[$cols[$i]] = ($val | ConvertTo-Json -Compress -Depth 3)
                }
                else {
                    $hash[$cols[$i]] = $val
                }
            }
            $rowsList.Add([PSCustomObject]$hash)
        }

        Write-Host "$Table [$t0 .. $t1]: bisher $($rowsList.Count) Zeilen"
        $cur = $nxt
    }

    $rowsList | Export-Csv -Path $OutCsv -NoTypeInformation -Encoding UTF8
    Write-Host "FERTIG: $OutCsv ($($rowsList.Count) Zeilen)"
}

Export-AiTableFast -Table "requests" -OutCsv "azure-fn-requests-r1.csv"
Export-AiTableFast -Table "traces"   -OutCsv "azure-fn-traces-r1.csv" -ProjectClause "timestamp, message, severityLevel, operation_Id, customDimensions"