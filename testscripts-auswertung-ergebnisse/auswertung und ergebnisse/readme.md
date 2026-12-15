# Beschreibung
Hier befinden sich der Pythoncode der zur Auswertung genutzt wurde, sowie in [analysis_out](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/analysis_out/) alle daraus resultierenden Grafiken und Tabellen. Zusätzlich findet man hier ebenfalls die Testergebnisse als .zip unter [results](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/results/). Diese müssen vor dem Start der Anwendung entpackt werden.

## Anwendungshinweis
Es sollte zuerst der Befehl "python -m pip install -r .\requirements.txt" ausgeführt werden, um vor dem Starten alle Bibliotheken zu laden. Anschließend die Anwendung starten mit dem Befehl "python .\run_analysis.py --results-dir .\results --out-dir .\analysis_out --runs r2 r3 r4 r5 r6". Die jeweiligen Angaben können durch die eigenen ersetzt werden, sofern sich Dateinamen oder Ordnernamen ändern.

HINWEIS: Im Umfang meiner Auswertung hat diese Pythonanwendung ein Peak von 6.8GB an Arbeitsspeicher genutzt. Deshalb ist dieser Aufbau mit Vorsicht zu genießen.


## Auflistung der Komponenten:

- [requirements.txt](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/requirements.txt): Alle requirements für die erfolgreiche Anwendung des Pythoncodes.
- [data_loader.py](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/data_loader.py): Hier werden alle Daten der .csvs geladen, sortiert und normalisiert um anschließend eine saubere Datengrundlage zu gewährleisten, welche anschließend für die beiden export-scripts bereitgestellt wird.
- [run_analysis.py](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/run_analysis.py): Das Hauptscript, welches die Main-Methode enthält, sowie die Optionen für den Startbefehl bereitstellt.
- [tables_export.py](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/tables_export.py): Über dieses Script werden die 5 csv Dateien generiert, welche die Auswertung wiederspiegeln. Zusätzlich werden für die tabellen eine passende .md und .tex Datei generiert.
- [charts_export.py](/testscripts-auswertung-ergebnisse/auswertung%20und%20ergebnisse/tables_export.py): Hierrüber werden die grafiken als .svg und .pdf generiert.