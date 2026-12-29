# mytraining

Kettlebell-Homegym als Web-App für iPhone, iPad und Browser. Fünf Reiter:

- **Plan:** Trainingsplan mit drei Workouts pro Woche, einer Mobility- und einer Sprungkraft-Einheit, direkt in der App bearbeitbar
- **Kalender:** Trainingstage eintragen, auch mehrere Workouts an einem Tag; jedes Workout hat eine eigene Farbe
- **Übungen:** 36 Kraft- und 9 Mobility-Übungen mit animierten Figuren und Muskelkarten, das eigene Gewicht pro Übung einstellbar; die ersten Übungen als drehbare 3D-Figuren (waagerecht ziehen oder Blickwinkel antippen)
- **Sprung:** 9 Sprungübungen für Schnell- und Sprungkraft, mit Hinweisen zu Umfang, Pausen und Steigerung
- **Infos:** eigene Glocken einstellen („Meine Glocken“), Steigerung und Tipps

## Installieren

1. Die Seite in **Safari** öffnen: https://justusgruesing.github.io/mytraining/
2. Auf **Teilen** tippen und **Zum Home-Bildschirm** wählen.
3. Die App startet danach vom Home-Bildschirm im Vollbild und funktioniert auch offline.

## Updates

Die App aktualisiert sich selbst. Neue Versionen lädt sie im Hintergrund, sobald sie online geöffnet wird, und zeigt dann „mytraining wurde aktualisiert – Neu laden“.

Nur das App-Symbol auf dem Home-Bildschirm übernimmt iOS nicht automatisch. Für ein neues Symbol: erst **Daten sichern**, die App vom Home-Bildschirm entfernen, in Safari neu hinzufügen und die Sicherung **importieren**.

## Daten, Freunde und mehrere Geräte

Alles, was du einträgst, bleibt auf deinem Gerät. Freunde, die denselben Link öffnen, starten mit eigenem, leerem Kalender und sehen nichts von deinen Daten.

- **Plan teilen:** gibt nur den Plan weiter, ohne Kalender, zum Beispiel an Freunde.
- **Daten sichern:** speichert Plan, Gewichte, Glocken und Kalender als Datei, zum Beispiel in iCloud Drive.
- **Importieren:** spielt eine geteilte oder gesicherte Datei ein.

## Dateien

- `index.html` – die komplette App (Schriften, Grafiken und Daten sind eingebettet)
- `manifest.webmanifest`, `icons/` – Name und App-Symbol
- `sw.js` – Offline-Speicher
