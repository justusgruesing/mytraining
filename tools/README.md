# tools – Hilfsprogramme

Für die App selbst ist dieser Ordner nicht nötig: Sie läuft allein aus `index.html`. Hier liegen die Quellen der 3D-Figuren, das Programm, das sie in `index.html` einsetzt, und die Prüfprogramme, mit denen Gelenkwinkel, Bewegungen und Bedienung kontrolliert werden.

## Inhalt

| Datei | Wozu |
|---|---|
| `3d/engine3d.js` | 3D-Motor: Skelett, Gelenkgrenzen (`ROM`), Ausweichen der Arme um Kopf und Hals, weiche Bewegung zwischen den Positionen, Zeichnen als SVG, Matte, Bänder, feste Gegenstände |
| `3d/exercises3d.js` | die Schlüsselpositionen der Übungen (`A3.swing`, `A3.goblet` …) und ihre Hilfsfunktionen |
| `3d/barbell3d.js` | Langhantel (`barbell`), Landmine (`landmine`, Stange dreht sich um ein Gelenk am Boden) und der Schwimmer |
| `3d/cable3d.js` | Kabelturm (`tower`: Turm vor oder neben der Figur, Höhe der Rolle, Kabel und Gewichtsblock, der mit dem Kabel steigt), Griffe (Stange, Seil, Einzelgriff) und die Übungen dazu |
| `3d/dumbbell3d.js` | Kurzhantel (`dumbbell`: Größe und Zahl nach Gewicht, Ausrichtung nach Griff) und die Übungen dazu |
| `3d/single3d.js` | Übungen auf einem Bein: Step-up, Step-down, einbeinige Kniebeuge, seitlicher Ausfallschritt, Hüftbrücke, Wadenheben, Copenhagen Plank und einbeinige Beinpresse; dazu Wadenheben mit beiden Beinen und an der Maschine |
| `3d/pilates3d.js` | die 31 Pilates-Übungen samt Redondo-Ball (`ball`), Ring (`ring`), Band und Manschette. `curl(unten, oben)` beschreibt den runden Rücken, `top` lässt den leeren Raum über liegenden Figuren weg |
| `3d/reformer3d.js` | der Reformer (`reformer`: Rahmen, Schlitten, Federn, Fußstange, Schulterstützen, Seile, Box) und die 16 Übungen dazu. `car` in einer Position ist der Ort des Schlittens; bei Übungen mit Schlaufen rechnet `tied` ihn so aus, dass die Seile gleich lang bleiben |
| `3d/lat3d.js` | die vier Latissimus-Übungen für zu Hause: zwei mit dem Band an der Tür, das Rudern unter dem Tisch und der Boden-Latzug auf dem Handtuch |
| `3d/loop3d.js` | 16 Übungen mit dem Loop-Band. Ein echtes Band ist flach 32 cm lang und lässt sich etwa auf das Doppelte dehnen, deshalb bleiben die beiden Enden hier unter 66 Einheiten auseinander |
| `3d/guide3d.js` | die große Figur im geführten Workout: zerlegt jede Haltung in Richtungen und bewegt sie von einer Übung zur nächsten, über Liegen, Sitzen, Seitlage, Bauchlage, Vierfüßler-, Knie-, Halbknie- und aufrechten Stand (`REST`) |
| `3d/machines3d.js` | die Trainingsgeräte: Positionen der Figur und die Teile der Geräte (Sitz, Lehne, Hebel, Gewichtsblock), auch die Rückenstrecker-Bank mit der Scheibe vor der Brust (`bodyKg`: geht auch ohne Gewicht) |
| `3d/player3d.js` | Abspielen in den Übungskarten: Positionsknöpfe, Blickwinkel, Ziehen zum Drehen |
| `3d/style3d.css` | Aussehen der Blickwinkel-Knöpfe und der 3D-Figur |
| `build3d.py` | setzt die Dateien aus `3d/` und die Tabelle der Sprachaufnahmen in `index.html` ein |
| `stimme/texte.py` | alles, was die vier Stimmen im geführten Workout sagen, dazu `LAUT`: Wörter, die das Sprachmodell sonst falsch ausspricht |
| `stimme/gehoer.py` | hört jede Aufnahme ab und schreibt Buchstabe für Buchstabe mit, wie sie klingt und wann; daran erkennt `sprechen.py` falsch ausgesprochene Wörter und Stellen, an denen die Stimme mitten im Satz stockt |
| `stimme/sprechen.py` | vertont die Texte mit vier Stimmen, behält von mehreren Fassungen die sauberste und flüssigste, schneidet kleine Stockungen heraus und schreibt `stimme/<Stimme>/*.mp3` und `stimme/tabelle.json`; welche Modelle du dafür brauchst, steht am Anfang der Datei |
| `poses.js` | zeigt ohne Browser Gelenkpositionen und -winkel jeder Position einer Übung |
| `check_joints.py` | Gelenkcheck aller 3D-Übungen, Bild für Bild |
| `check_clearance.py` | misst bei Langhantel, Landmine, Kabelturm, Kurzhantel, Butterfly und den kleinen Hanteln für Pilates den Abstand von Stangen, Kabeln, Scheiben und Hanteln zum Körper (Exit-Code 1, wenn etwas darin steckt) |
| `check_mat.py` | prüft die Pilates-Figuren: Nichts sinkt in die Matte, der Ball steckt nicht im Körper, der Ring liegt an Händen, Knien oder Knöcheln an |
| `check_reformer.py` | prüft die Figuren auf dem Reformer: Der Körper steckt nicht in Schlitten, Box oder Schulterstützen, Hände und Füße bleiben an der Stange, die Seile behalten ihre Länge |
| `check_smooth.py` | findet ruckelnde Stellen in einer Animation |
| `test_add_to_plan.py` | prüft den Knopf „Zum Plan“ auf den Übungskarten: aufnehmen, wieder herausnehmen, neues Workout, Aufwärmen, Beschriftung, Sprung aus der Suche, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_plan.py` | prüft den Reiter Plan: Workouts auf- und zuklappen, Wochenstreifen, Übungen suchen, filtern, hinzufügen und tauschen, auch im Kalender, fünf Bildschirmgrößen (Exit-Code 1 bei Fehlern) |
| `test_coach.py` | prüft „Plan erstellen lassen“: 4000 Pläne aus zufälligen Antworten gegen alle Regeln, die Fragen, die kleinen Figuren, Zirkel im Vorschlag, im Plan und beim Bearbeiten, Alternativen und Rückgängig, Übernehmen und Zurückholen, feste Kardiotage, Alternativen im benutzten Plan, drei Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_plans.py` | prüft mehrere Pläne nebeneinander und was im Kalender bleibt, wenn sich der Plan ändert: dazunehmen oder ersetzen, welche Woche gilt, wechseln, umbenennen, löschen und zurückholen, eigene Sätze je Plan, höchstens 23 Workouts, Teilen einzelner Workouts, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_share.py` | prüft das Teilen eines Trainings aus dem Kalender: an Freunde (Vorschau, übernehmen, ablehnen, offline, Freund mit älterer Version), in ein anderes Profil mit und ohne Abgleich, als Datei, belegte Tage, gleiches Workout im Plan, Kardio, beschädigte Dateien, fünf Bildschirmgrößen; braucht wie `test_friends.py` den lokalen Speicher (Exit-Code 1 bei Fehlern) |
| `test_weeks.py` | prüft das Planen einzelner Wochen: Auswahl je Tag, ganze Wochen übernehmen oder leeren, Wochenstreifen, Kalender mit Ziehen, Eintragen des Geplanten, Statistik und Erfolge, Sicherung, fünf Bildschirmgrößen (Exit-Code 1 bei Fehlern) |
| `test_lat.py` | prüft die Latissimus-Übungen für zu Hause: Angaben, Filter, Suche, Figuren (Hände bleiben am Platz, gerade Körperlinie), Plan, Kalender, Plan-Assistent mit dem Schwerpunkt „Latissimus“, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_loop.py` | prüft die Übungen mit Loop-Band: Angaben, Filter, Suche, das Band in der Figur (Länge, alle Blickwinkel), Plan, Kalender, Plan-Assistent mit und ohne Bänder, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_areas.py` | prüft die Ordnung der App: sechs Reiter, Bereiche und Suche im Reiter Übungen, Einstellungen, einzelne Workouts als Datei teilen und übernehmen, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_avatar.py` | prüft die Avatare: jede Auswahl zeichnet sauber, keine Frisur verdeckt Hals oder Brust, Baukasten, Speichern und Abbrechen, je Profil ein eigener, Porträt statt Buchstabe, Sicherung, vier Bildschirmgrößen (Exit-Code 1 bei Fehlern) |
| `test_awards.py` | prüft die Wochen-Serie mit Pausenwochen und Looks und die Erfolge: Zählung, große Strecken, Glückwunsch nur einmal, ältere Trainings, Sicherung, Profile, vier Bildschirmbreiten (Exit-Code 1 bei Fehlern) |
| `test_cardio.py` | prüft das Kardiotraining: Eingabe auf dem iPhone, freiwillige Werte, Symbole im Kalender, Verschieben, Sicherung, Statistik, Farbe und Schlag des Herzens, Serie und Erfolge, vier Bildschirmgrößen (Exit-Code 1 bei Fehlern) |
| `test_machines.py` | prüft den Bereich Studio: die fünf Abschnitte und den Filter, Gewichtseingabe in kg, Plan, Kalender, Statistik, Sicherung und die Breite der sechs Reiter (Exit-Code 1 bei Fehlern) |
| `test_pilates.py` | prüft den Bereich Pilates: Abschnitte und Filter, Hilfsmittel ab- und anwählen, Workout F in einem eigenen Plan, Gewichte in halben Kilogramm, Sicherung, Profile, Statistik |
| `test_finish.py` | prüft die letzte Seite des geführten Workouts: bis zum Ende, früh weitergetippt, vorzeitig beendet, Häkchen ändern, in den Kalender und dorthin springen, unterbrochene Workouts nachtragen, über Mitternacht, Zirkel, mehrere Profile, beschädigte Daten, acht Bildschirmgrößen (Exit-Code 1 bei Fehlern) |
| `test_guide.py` | prüft das geführte Workout: Sprachdateien und Zeitplan aller Übungen und des Kettlebell-Zirkels für jede der vier Stimmen, die Wege der Figur zwischen den Positionen, Auswahl nach Bereich und aus dem Plan, Stimmwahl mit Hörprobe, Pause, Vor, Zurück, Abbrechen, Kalendereintrag, offline und neun Bildschirmgrößen, dazu vier davon für Reformer, Mobility und Zirkel (Exit-Code 1 bei Fehlern) |
| `test_coaches.py` | prüft die vier Coaches: Namen und Bilder auf den Karten, bei der Auswahl und in den Einstellungen, Begrüßung mit Gesten und Mundbewegung zur Stimme, Wechsel zum kleinen Bild und zur Übungsfigur, Pausen zwischen den Runden, Seitenwechsel bei allen zweiseitigen Übungen, Abschied und letzte Seite, angehalten, stumm, ohne Stimme, reduzierte Bewegung und fünf Bildschirmgrößen; dauert etwa 5 Minuten (Exit-Code 1 bei Fehlern) |
| `test_figure_weight.py` | prüft, ob die Figuren das gewählte Gewicht zeigen: Glocken, Scheiben, Gewichtsstapel, andere Haltung mit Gewicht, Trainingsplan und Neuladen (Exit-Code 1 bei Fehlern) |
| `test_stats_log.py` | prüft Sätze × Wiederholungen, Trainingsdetails im Kalender, die Statistik und Sicherung mit Details (Exit-Code 1 bei Fehlern) |
| `check_perf.py` | misst in einem iPad-großen Fenster, wie oft und wie lange beim Scrollen Figuren gezeichnet werden |
| `check_3d_ui.py` | prüft die Bedienung der 3D-Figuren in der App |
| `sheet3d.py`, `closeup3d.py` | Kontaktbogen und Nahaufnahmen der 3D-Figuren als Bild |
| `sheet2d.py` | Kontaktbogen der flachen 2D-Figuren |
| `test_weights_share_backup.py` | App-Test: Gewichte, „Meine Glocken“, Teilen, Sichern, Importieren |
| `test_mobility_plan.py` | App-Test: Mobility, Filter, Workout D, Übernahme in eigene Pläne |
| `test_calendar_plyo.py` | App-Test: Bereich Sprung, Workout E, mehrere Workouts pro Tag im Kalender |
| `muscles/prepare_model.py` | erzeugt `muskelmodell.bin`, den 3D-Körper der Statistik, aus anatomischen Daten |
| `test_muscles3d.py` | prüft den 3D-Körper der Statistik: Sätze je Zeitraum, Farben, Drehen mit Maus, Finger und Tasten, Antippen aller 16 Muskelgruppen, offline und ohne WebGL (Exit-Code 1 bei Fehlern) |
| `test_profiles.py` | prüft die Profile: getrennte Daten, anlegen, kopieren, umbenennen, löschen, Sicherung als neues Profil, alte Daten unverändert (Exit-Code 1 bei Fehlern) |
| `test_sync.py` | prüft den Abgleich mit mehreren simulierten Geräten gegen einen lokal laufenden Speicher: beide Richtungen, offline, gleichzeitige Änderungen, verschiedene App-Versionen, Code zum Ansehen, Beenden. Wie du ihn startest, steht in [`cloudflare/README.md`](../cloudflare/README.md) |
| `test_friends.py` | prüft die Freunde mit mehreren simulierten Geräten: Einladung, gleiche Zahlen wie beim Freund, Freigaben, ganze Pläne und einzelne Workouts schicken, Tafel eines Freundes, zwei Geräte einer Person, eine alte App-Version dazwischen, fehlerhafte Daten von außen, Beenden. Braucht denselben Speicher wie `test_sync.py` |
| `test_tour.py` | prüft den Rundgang auf vier Bildschirmgrößen: Jede Stelle ist zu sehen, keine Daten ändern sich, Tastatur, Abbrechen, einzelne Bereiche (Exit-Code 1 bei Fehlern) |
| `test_calendar_move.py` | prüft das Verschieben eines Trainings mit Maus und Finger, Rückgängig und den Weg in einen anderen Monat (Exit-Code 1 bei Fehlern) |
| `icons/make_icons.py` | erzeugt das App-Symbol in allen Größen in `icons/` |
| `common.py` | gemeinsame Einstellungen: Adresse der App, Browser, Ausgabeordner |

Bilder, Downloads und andere Ergebnisse landen in `tools/out/`. Der Ordner wird nicht ins Repository übernommen.

## Einrichten

Du brauchst Python 3.10 oder neuer und für `poses.js` zusätzlich Node.js.

```
pip install -r tools/requirements.txt
python3 -m playwright install chromium
```

Die Prüfprogramme öffnen die App in einem Browser ohne Fenster. Dafür muss die App lokal laufen. Starte sie im Repository-Ordner in einem eigenen Terminal:

```
python3 -m http.server 8765
```

Eine andere Adresse gibst du über `MYTRAINING_URL` an, einen anderen Browser über `CHROME` (siehe `common.py`).

## So änderst du eine 3D-Figur

1. Die Positionen in `tools/3d/exercises3d.js` anpassen, bei Maschinen in `tools/3d/machines3d.js`, bei Langhantel und Landmine in `tools/3d/barbell3d.js`, beim Kabelturm in `tools/3d/cable3d.js`, bei Kurzhanteln in `tools/3d/dumbbell3d.js`, bei Pilates in `tools/3d/pilates3d.js` oder `tools/3d/reformer3d.js`, bei Loop-Bändern in `tools/3d/loop3d.js`, bei den Latissimus-Übungen für zu Hause in `tools/3d/lat3d.js`. Eine neue Übung bekommt einen Eintrag `A3.<id>` mit derselben `id` wie in der Übungsliste `EX` in `index.html`. Die App zeigt dann automatisch die 3D-Figur statt der 2D-Figur.
2. Mit `node tools/poses.js <id>` die Gelenkwinkel jeder Position ansehen.
3. Mit `python3 tools/build3d.py` die Quellen in `index.html` einsetzen.
4. Mit `python3 tools/check_joints.py` prüfen, ob alle Übungen innerhalb der Gelenkgrenzen bleiben. Bei einer Überschreitung endet das Programm mit einem Fehler. Mit `-v` zeigt es alle Messwerte.
5. Mit `python3 tools/sheet3d.py <id>` die Figur ansehen und mit `python3 tools/check_smooth.py <id>` auf Ruckler prüfen.
6. Vor dem Hochladen `python3 tools/build3d.py --release` ausführen. Das zählt den Cache-Namen in `sw.js` hoch, damit installierte Apps „Neu laden“ anzeigen.

## So änderst du, was die Stimmen sagen

1. Den Text in `tools/stimme/texte.py` ändern: `U` und `G` gehören zu Pilates und Mobility, `Z` und `ZG` zum Kettlebell-Zirkel, `GE` und `ZGE` enthalten die Fassungen der energiegeladenen Stimmen.
2. `python3 tools/stimme/sprechen.py ORDNER_MIT_DEN_MODELLEN ZWISCHENABLAGE sprechen rw` ausführen, danach dasselbe mit `rm`, `ew` und `em`. Neu gesprochen wird nur, was sich geändert hat, solange die Zwischenablage noch da ist.
3. Mit `liste` statt `sprechen` ansehen, welche Wörter nicht sauber klingen. Kommt eins immer wieder vor, hilft meist ein Eintrag in `LAUT` mit einem doppelten Selbstlaut, zum Beispiel „schrääg“ für „schräg“.
4. Mit `packen` die MP3-Dateien und die Tabelle schreiben.
5. `python3 tools/build3d.py` und danach `python3 tools/test_guide.py` ausführen.

`python3 tools/build3d.py --check` meldet, ob `index.html` noch zu den Dateien in `3d/` passt.

## So änderst du den 3D-Körper der Statistik

Farben, Licht und Bedienung stehen in `index.html` im Abschnitt `3D body of the statistics`, die Farbstufen und ihre Grenzen in `STEPS`. Danach mit `python3 tools/test_muscles3d.py` prüfen.

Das Modell selbst brauchst du dafür nicht neu zu erzeugen. Soll ein Muskel in eine andere Gruppe, ändere die Tabelle `MUSCLES` in `prepare_model.py` und starte es wie dort beschrieben. Wie weich der Körper aussieht, steuern `SOFT` (Glättung), `GROOVE` (Tiefe der Fugen) und `ROUNDS` (Glätte der Ränder) am Anfang der Datei. Es braucht die Rohdaten (rund 70 MB, nicht in diesem Repository) und die Pakete numpy, scipy, scikit-image, trimesh, embreex und fast-simplification. Die Daten stammen aus BodyParts3D 4.0; breiter Rückenmuskel und gerader Bauchmuskel fehlen dort und kommen aus Version 3.0 desselben Projekts.

## Was `build3d.py` nicht anfasst

`build3d.py` ersetzt in `index.html` nur zwei markierte Blöcke: die Styles ab `/* 3D figures */` und das Script ab `3D figures (drag to rotate)` bis zum `animation controller`. Wie die Übungskarten die 3D-Figur einbinden, steht direkt in `index.html`: Positionsknöpfe, Blickwinkel-Knöpfe, Hinweise unter der Übung und der Plan-Bereich. Suche dort nach `P3D.has`.

Die Gelenkgrenzen stammen aus Bewegungsumfang-Tabellen der AAOS, einer CDC-Studie und der US-Veteranenbehörde. Sie stehen als Kommentar über `ROM` in `3d/engine3d.js`.
