## Beschreibung
Hier befinden sich die 3 Scripts zur automatisierung der jeweiligen Tests, sowie das master-script, um diese zu steuern.

## [run-all-benchmarks.ps](/testscripts-auswertung-ergebnisse/automatisches%20testing/run-all-benchmarks.ps1)
Über dieses Script werden Zentral die anderen drei Automatisierungsscripts gesteuert. Es müssen dabei folgende Parameter angepasst werden:

- Zeile 6: $Iteration sollte auf den namen des aktuellen laufs gesetzt werden (r0,r1,r2 etc.)
- Zeile 10: Name auf Endpunkt von Azure-Functions setzen
- Zeile 15: Name auf Endpunkt von aws-lambda setzen
- Zeile 20: Name auf Endpunkt/ip von aws-fargate setzen
- Zeile 25: Name auf Endpunkt von Azure-Container setzen

Die Ergebnisse landen dann alle in dem Unterordner results, den man am ende der Auswertung zum Python-Code kopieren/verschieben kann. In diesem Fall wurde er verschoben.

## Die Steuerungsscripts
Diese Scripts steuern die Tests jeweils einzeln und erstellen die csvs für den jeweiligen Test. Sie werden vom Masterscript koordiniert und alle relevanten Parameter erhalten sie von eben diesem Script.
- [run-ramp-up.ps1](/testscripts-auswertung-ergebnisse/automatisches%20testing/run-ramp-up.ps1)
- [run-soak.ps1](/testscripts-auswertung-ergebnisse/automatisches%20testing/run-soak.ps1)
- [run-spike.ps1](/testscripts-auswertung-ergebnisse/automatisches%20testing/run-spike.ps1)