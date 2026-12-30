# cloudflare – der Speicher für Abgleich und Freunde

Damit ein Profil auf mehreren Geräten gleich bleibt, braucht es eine Stelle, an der die Geräte ihre Daten ablegen. Das ist dieses kleine Programm: ein Cloudflare Worker mit einer Datenbank (D1). Die App selbst liegt weiter bei GitHub Pages und läuft auch ohne den Speicher.

| Datei | Aufgabe |
|---|---|
| `worker.js` | das Programm: nimmt verschlüsselte Pakete an, gibt sie zurück und löscht sie |
| `wrangler.jsonc` | Einstellungen: Name, erlaubte Adresse der App und die ID der Datenbank |

## Was der Speicher sieht

Pro abgeglichenem Profil eine Zeile, pro Freundschaft zwei, dazu eine je offener Einladung: eine zufällig aussehende Nummer, das verschlüsselte Paket, seine Version und den Zeitpunkt der letzten Änderung. Namen, Trainings und der Code selbst kommen nie dort an. Beides, die Nummer und der Schlüssel, entsteht auf dem Gerät aus dem Code. Schreiben und löschen darf nur, wer den vollständigen Code hat; der Code zum Ansehen reicht dafür nicht.

Grenzen gegen Missbrauch stehen oben in `worker.js`: höchstens 4000 Pakete und 1,8 Millionen Zeichen pro Paket.

## Einrichten

1. Bei Cloudflare unter **Storage & databases → D1** eine Datenbank `mytraining` anlegen und dabei unter **Data location → Specify jurisdiction** **The European Union** wählen. Das lässt sich später nicht mehr ändern. Die Tabelle legt der Worker selbst an.
2. Die **Database ID** in `wrangler.jsonc` eintragen. Sie ist kein Geheimnis: Ohne Zugang zum Cloudflare-Konto lässt sich damit nichts anfangen.
3. Unter **Workers & Pages → Create application → Import a repository** das Repository `mytraining` auswählen:
   - Name: `mytraining-sync`, genau wie in `wrangler.jsonc`
   - Root directory: `cloudflare`
   - Build command: leer
   - Deploy command: `npx wrangler deploy`
4. Die Adresse, die danach erscheint (`https://mytraining-sync.….workers.dev`), in `index.html` bei `SYNC_URL` eintragen (erledigt). Erst damit zeigt die App unter Infos die Karte „Auf mehreren Geräten“.

Danach veröffentlicht Cloudflare jede Änderung in diesem Ordner von selbst.

## Auf dem eigenen Rechner ausprobieren

```
python3 -m http.server 8765 --bind 127.0.0.1 &
npx wrangler dev --config cloudflare/wrangler.jsonc --local --port 8787 --var "ORIGINS:http://localhost:8765" &
python3 tools/test_sync.py
python3 tools/test_friends.py
```

Auf `localhost` nimmt die App die Adresse nur aus `localStorage['mytraining-sync-url']`; der Test setzt sie selbst. Die echte Datenbank ist dabei nicht beteiligt.

## Schnittstelle

`/v1/<32 Hex-Zeichen>`, Version im Kopf `x-rev`, Schreibrecht im Kopf `x-write`

| Anfrage | Antwort |
|---|---|
| `GET ?rev=3` | 200 mit Paket, 204 wenn Version 3 noch aktuell ist, 404 wenn es nichts gibt |
| `PUT` mit `x-rev` | 200 mit neuer Version; 409 wenn ein anderes Gerät schneller war, dann holt die App dessen Stand und führt beide zusammen |
| `DELETE` | 200, das Paket ist gelöscht |

Passt das Schreibrecht nicht, antwortet der Server mit 403.
