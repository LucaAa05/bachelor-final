# Beschreibung
Kurzer überblick über die Anwendung selbst. Die Drei Endpunkte sind zustande gekommen, da Azure-Functions und AWS-Lambda jeweils eigene Logische Konstrukte vorgeben. SOmit muss dann die Logik auf eben diese Vorgaben angepasst werden.

- [types.ts](/benchmark-api/src/types.ts): Hier werden die Interfaces gespeichert, welche von allen Dateien genutzt werden.
- [logger.ts](/benchmark-api/src/logger.ts): Eigener gebauter Logger.
- [db.ts](/benchmark-api/src/db.ts): Die Logik in diesem Script regel die Datenbankverbindung.
- [handler.ts](/benchmark-api/src/handlers.ts): Das Herzstück der Anwendung. Die Hauptlogik spielt sich hier ab und alle 3 Anbindungspunkte greifen hierrauf zwangsläufig zu.
- [server.ts](/benchmark-api/src/server.ts): Endpunkt für den container. Hier werden alle http-Anfragen abgefangen.
- [lambda.ts](/benchmark-api/src/lambda.ts): Endpunkt für AWS-Lambda.
- [azurefunc.ts](/benchmark-api/src/azurefunc.ts): Endpunkt für Azure-Functions.