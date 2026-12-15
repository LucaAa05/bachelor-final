# Beschreibung
Dieses Repository beinhaltet den gesamten Code zur Bachelorarbeit. Das Projekt teilt sich
in zwei Ordner auf:
 - [Benchmark-api](/benchmark-api/): Hier befindet sich der gesamte Code für die Verwendeten APIs, ebenso wie die benötigten Konfigurationsdateien für die jeweiligen Umgebungen, das Dockerfile für den Container, ein sql Script für den Aufbau der Datenbank und ein weiteres readme mit Installationsanweisungen und spezifischen Informationen.
 - [testscripts-auswertung-ergebnisse](/testscripts-auswertung-ergebnisse/): In diesem Unterordner befinden sich die k6-Testscripts, die Steuerungsscripts für die Automatisierung der Testläufe, die Pythonscripts für die Auswertung, die Resultate aus diesem script, sowie alle Csvs aus den Testruns. Diese wurden jeweils in .zip-Dateien gebunden, damit die Dateien nicht zu groß für das repository sind.

Jede spezifische Angabe befindet sich jeweils in dem Readme der Unterordner.

## Vorraussetzungen zum Starten der scripts
Folgende Tools bzw. Software muss zuvor installiert werden, um die scripts in diesem Repository auszuführen/zu verwenden:

- Windowspowershell
- Node.js - Version 24.13.0
- npm - Version 11.21.3
- Python - Version 3.14.2
- pip - Version 26.3
- k6 - Version 2.4.0
- Azure-Client - Version 2.94.1
- Aws-Client - Version 2.43.3
- Docker - Version 29.10.1

Zum Azure Client gehört folgende Software und extensions:
 - azure-cli-telemetry - Version 1.1.0
 - log-analytics - Version 1.0.0b3

Minimale Systemanforderungen:
 - Betriebssystem: Windows 10, Windows 11, unter umständen Linux.
 - Prozessor: Jeder Moderne Prozessor reicht.
 - Arbeitsspeicher: mind. 2GB, für die Auswertung mindestens 7GB freier Arbeitsspeicher
 - Speicherplatz: 10GB (Wenn .zips entpackt wurden)
 - Grafikkarte: Nicht notwendig.

 Außerdem sollte sich vor dem Starten über den AWS-Client und Azure-Client angemeldet werden, um ein sicheres und direktes Starten zu gewährleisten.

 ## Anmerkungen
Sollte man meinen exakten Versuchsaufbau nachbauen, so muss man bei beiden Diensten eine Kreditkarte hinterlegen. Zusätlich können kosten entstehen - in meinem Fall waren es 2.32$.