# Beschreibung
Hier liegen die 3 Test-Dateien sowie die beiden benutzten powershellscripts zum erstellen/extrahieren der csv-dateien von Azure.

## Auflistung des Inhalts

- [auswertung und ergebnisse](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/): Hier befinden sich die Auswertungsscripts, die Resultate dieser und die .zip Dateien der Testruns
- [automatisches testing](/testscripts-auswertung-ergebnisse/automatisches%testing/): Hier befinden sich die drei scripts zum automatischen steuern der Tests, sowie ein Master script, das diese scripts verwaltet. Das System auf dem die Tests durchgeführt wurden nutzte als Betriebssystem Windows 10 - daher wurden die Masterscripts als .ps1 geschrieben.
- [fetch_fn](/testscripts-auswertung-ergebnisse/fetch_fn.ps1): Das script, welches benutzt wurde um die testdaten von r1 von Azure zu holen. Da diese aber nicht in dem vorgesehenem Workspace abgelegt wurden, wurde dieses Script danach nicht mehr verwendet und durch 
- [get_azure_logs.ps1](/testscripts-auswertung-ergebnisse/get_azure_logs.ps1) ersetzt. Es muss der Parameter appId in Zeile 1 auf die jeweilige ID des Azure services gesetzt werden. Die Parameter start und end in Zeile 2 & 3 sollten auf die jeweiligen Timestamps des Starts und des Endes des Tests gesetzt werden, nach dem angegebenen Format. In zeile 60/61 befinden sich jeweils die Zeilen, die die Csvs ausgeben. Hier den Namen der Dateien je nach run ändern.
- [get_azure_logs.ps1](/testscripts-auswertung-ergebnisse/get_azure_logs.ps1): In diesem script befindet sich die gesamte Logik, um sich die Testdaten aus Azure zu holen, sofern der Workspace vernünftig konfiguriert wurde. Der Paramter workspaceId in Zeile 1 muss auf die Id des jeweiligen Workspaces gesetzt werden, indem die logs abgelegt werden. Außerdem müssen die Parameter in Zeile 59/60 bzw. 80/81 auf den Start bzw. das Ende des Tests angepasst werden. Zudem sollten die Dateinamen in den Zeilen 66/72/78 und 97 auf den jeweiligen Test angepasst werden.
- [ramp-up.js](/testscripts-auswertung-ergebnisse/ramp-up.js): Hier steckt der Kern und die gesamte Logik hinter dem ramp-up Test drin.
- [soak.js](/testscripts-auswertung-ergebnisse/soak.js): Hierin befindet sich die Logik hinter dem soak Test.
- [spike.js](/testscripts-auswertung-ergebnisse/spike.js): In diesem Script befindet sich der code für den spike Test.

## Anmerkung(en)
In den Test-Dateien werden bestimmte Parameter abgefragt, welche erst von den Powershellscripts abgerufen werden. Der genaue Inhalt dieser wird im [readme](/testscripts-auswertung-ergebnisse/automatisches%20testing/readme.md) des Unterordners beschrieben.
Im Code wurde außerdem bewusst auf Kommentare verzichtet, da dieser (aus meiner Sicht) übersichtlich und einfach aufgebaut ist, mit Ausnahme des Auswertungsscripts. Außerdem wurden die Fehlermeldungen bzw. allgemein die Meldungen großteils auf deutsch verfasst, um mir die Fehlersuche einfacher zu machen.
Zusätzlich wurden die Testdaten aus der AWS-Cloud mit folgenden zwei befehlen geholt:

aws logs filter-log-events \
  --region eu-central-1 \
  --log-group-name "/aws/lambda/benchmark-api-lambda" \
  --start-time start \
  --end-time ende \
  --output json \
| jq -r '["timestamp","ingestionTime","logStreamName","message"], (.events[] | [.timestamp, .ingestionTime, .logStreamName, .message]) | @csv' \
> aws-lambda-logs-r0.csv

aws logs filter-log-events \
  --region eu-central-1 \
  --log-group-name "/ecs/benchmark-api-fargate-task" \
  --start-time start \
  --end-time ende \
  --output json \
| jq -r '["timestamp","ingestionTime","logStreamName","message"], (.events[] | [.timestamp, .ingestionTime, .logStreamName, .message]) | @csv' \
> aws-fargate-logs-r0.csv