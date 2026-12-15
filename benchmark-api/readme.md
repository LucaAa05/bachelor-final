# Beschreibung
Hier liegt die gesamte Anwendungsbasis für die Cloud-Umgebungen.

## Installationsanweisungen und Verwendung des Projekts
Um das Projekt zu starten werden zunächst folgende Parameter als Umgebungsvariablen (gesetzt oder in einer .env festgelegt) benötigt, um den Code überhaupt benutzen zu können:

- RUNTIME_TARGET= "Target was angesprochen werden soll"
- PORT= "Port auf dem die Anwendung laufen soll
- DB_HOST= "Endpunkt der Datenbank"
- DB_PORT= "Port der Datenbank"
- DB_NAME= "Name der Datenbank
- DB_USER= "Nutzer zum einloggen in die Datenbank"
- DB_PASSWORD= "Passwort zum einloggen in die Datenbank"
- DB_SSL= "Boolean zum erlauben von SSL-Verbindungen - eigentlich immer true"

- DB_POOL_MAX= "Maximaler Datenbankpool"

Um das Projekt nach der vorherigen Konfiguration zu starten, muss man folgende befehle ausführen:

- npm install
- npm run build
- npm run start oder node dist/server.js

Um das Image für den Container zu bauen, folgenden Befehl ausführen:
 - Docker build -t "gewünschtes tag"

Um den Container direkt zu starten:
 - docker compose up

## Auflistung des Inhalts

- [src](/benchmark-api/src/): Hier ist der gesamte source-code der selbstgebauten API hinterlegt.
- [Dockerfile](/benchmark-api/Dockerfile): Das dockerfile zum erstellen des Docker-images für die Container. HINWEIS: Vorher das projekt in einen dist Ordner kompilieren.
- [host.json](/benchmark-api/host.json): Wird benötigt, damit Azure-Functions funktioniert. Spezifiziert in kleinem Umfang die Kofiguration der Version von Azure-Functions und welche logging-Optionen anzuwenden sind.
- [local.settings.json](/benchmark-api/local.settings.json) Ebenfalls zur spezifikation für Azure-Functions.
- [schema.sql](/benchmark-api/schema.sql): SQL-Befehle zum aufsetzen der Datenbank.

## Anmerkung(en)
package.json, package-lock.json und tsconfig.json werden bewusst nicht erwähnt, das sind standard Dateien.

## Deployment-Hinweis:
Um den Cntainer bzw. das Image von AWS-Fargate und Azure-Cotainer nutzen zu lassen, benötigt mein ein eigenes Cotainer-Image registry. Beide Anwendungen müssen darauf zugriff haben.
Für AWS-Lambda muss man den, aus dem build resultierenden, dist Ordner mit dem Ordner node_modules zusammen als .zip komprimieren und dann dort in AWS-lambda über den Browser hochladen.
WICHTIG: Vorher in [package.json](/benchmark-api/package.json) die Option "main" in Zeile 4 auf "dist/lambda.js" setzen.
Für Azure-Functions müssen die Dateien über den Azure-Client hochgeladen werden.
WICHTIG: Vorher in [package.json](/benchmark-api/package.json) die Option "main" in Zeile 4 auf "dist/azurefunc.js" setzen.