# Ideenliste

Stand: 2026-12-07. Zusammengeführt mit der Ideenliste aus den Chats im
Claude-Projekt (Stand 07.12.2026), Doppelte gestrichen, gegen den Code
geprüft. Diese Datei ist ab jetzt die einzige Ideenliste. Neue Funktionen
werden vorher besprochen (Plan, Okay, dann bauen).

## Stand der Geräte

| Gerät | Stand |
|---|---|
| Dosierpumpe | Firmware fertig und geflasht, Platine (KiCad) fertig, Teile größtenteils bestellt, Hardware noch nicht aufgebaut |
| Lichtsteuerung | Firmware fertig und geflasht (11 Kanäle, Wetter, Mond, Tageslicht), Platine fertig, Leistungsteil noch nicht aufgebaut |
| Display E32R40T (günstige Variante) | läuft; neues Gehäuse mit Stiftköcher entworfen (2026-12-07), noch nicht gedruckt |
| Display 4.3B (teure Variante) | Firmware kompiliert, Gerät kommt diese Woche; Gehäuse entworfen, Tischständer gedruckt, Schwalbenschwanz passt (2026-12-07) |
| App Lumidos | Android und Windows gebaut und getestet, beide laufen (Android laut Nutzer 2026-12-07) |

## Ideen: übernommen, noch nicht gebaut

Vom Nutzer freigegeben („übernehmen“), Umsetzung jeweils erst nach Plan und Okay.

| Idee | Gerät | Hinweis |
|---|---|---|
| Anbruchdatum je Dünger-Flasche (**dringend**) | Pumpe, Display, App | Beim Flaschenwechsel mitspeichern, Erinnerung nach einstellbarer Zeit offen (z. B. 6 Monate). Ergänzt „Neue Flasche eingesetzt“. |
| Luft-im-Schlauch-Sensor | Pumpe | DFRobot SEN0370 zum Test, Plan B Kupferfolie an Touch-Pins. Offen: Test mit Wasser und Dünger, 4 freie Eingänge (evtl. I²C-Erweiterung). |
| Maximale Laufzeit pro Dosiervorgang je Kanal | Pumpe | Zusätzliche Sicherheitsgrenze. Muss für die volle Tagesmenge reichen (Carbo-Einzelgabe). |
| Zeitlicher Mindestabstand zwischen Kanälen | Pumpe | z. B. 15 min, die Pumpe staffelt gleichzeitig fällige Gaben selbst. |
| Anti-Tropf-Rücklauf, einstellbar und abschaltbar | Pumpe | Nach jeder Gabe kurz rückwärts, Menge je Kanal einstellbar und in der Mengenrechnung berücksichtigt. |
| Manuelle Sondergabe | Display, App, Pumpe | Menge wählen, zählt gegen eine eigene Tageshöchstmenge je Kanal, wird von der Restmenge abgezogen. |
| Dosierplan nach Wochentagen | Pumpe, Display, App | Je Kanal Tage ohne Gabe oder mit anderer Menge (z. B. Wasserwechseltag). **Abgrenzen:** wöchentliche Dosierungen sind zurückgestellt; das hier bleibt eine Tagesdosierung mit Ausnahmen. |
| Neustart-Meldung per ntfy | alle | Grund (Stromausfall, Watchdog, Brownout, Update) mit Uhrzeit. |
| Funkqualität je Gerät, eigene Seite am Display | Display (beide) | RSSI und verlorene Pakete, ntfy bei dauerhaft schlechter Verbindung. Die Ausfallmeldung nach 5 min gibt es schon. |
| Verbrauchsübersicht je Kanal | App | ml pro Woche/Monat. Reichweite in Tagen gibt es schon (Restmenge). |
| Zeitraffer-Vorschau des Lichtprogramms | Licht, Display | Nur bei „Feste Zeiten“. Ganzer Tag in ca. 60 s, danach zurück. |
| CO2-Nachtabschaltung (**für später**) | Licht | Magnetventil über freien Ausgang (GPIO 4/13/14/33), gekoppelt an Licht-an/-aus mit Vorlauf. |

## Ideen: noch nicht entschieden

| Idee | Gerät | Hinweis |
|---|---|---|
| Temperatursensor DS18B20 mit Alarm, dazu 24-h-Verlauf | Licht | Alarmregel steht (1,5 °C). Pin frei (GPIO 4/13/14/33, 4,7 kΩ). Offen: Sollwert, Sensor kaufen. |
| Füllstandssensor (Verdunstung) | Licht | Alarmregel steht (10 %/15 %). Offen: Sensorart, nur warnen oder nachfüllen. |
| Leckagesensor mit ntfy-Alarm | Pumpe oder Licht | Pin und Sensor offen. |
| Übertemperaturschutz LED-Leuchte | Licht | Braucht Temperatursensor an der Leuchte. |
| Fütterungspause und Wartungsmodus | Display (beide) | **Zusammengelegt** (beide pausieren die Dosierung): Fütterung kurz, Wartung mit Arbeitshelligkeit, beide enden automatisch. Bildschirm im Entwurf vorhanden. |
| Licht-Mittagspause (Siesta) | Licht | Absenkung mittags mit weichen Übergängen. |
| Gewitter-Effekt | Licht | Wolkendimmung nach echtem Wetter ist gebaut, offen ist nur der Blitz-Effekt bei Gewitter am Wetterort. |
| Eingewöhnungsprogramm Licht | Licht | Helligkeit über Wochen langsam steigern. |
| Schlauchwechsel zusätzlich nach Laufzeit | Pumpe | Erinnerung nach Tagen gibt es schon; hier zusätzlich nach Umdrehungen/Betriebsstunden. |
| Display-Nachtmodus | Display (beide) | Abschalten nach Zeit gibt es schon; offen: automatisch ab Licht-aus. |
| Bediensperre mit PIN | Display (beide) | Anzeige frei, Einstellungen nur mit PIN. |
| Sicherung/Wiederherstellung aller Einstellungen | App | |
| Firmware-Stand aller Geräte anzeigen | Display | Warnung, wenn ESP-NOW-Versionen nicht zusammenpassen. |
| Wassertest-Werte (NO3, PO4, Fe) eintragen | Display oder App | Letzte Messungen anzeigen. |
| Wasserwechsel-Erinnerung | Display, App | Niedrige Priorität, abschaltbar. |
| Dosier-Log | Display oder App | SD-Karte vorerst ungenutzt. Offen: Flash oder App, wie lange. |
| Warnton | Display | Nur das E32 hat Lautsprecher. Offen: nur E32 oder externer Summer, Nachtruhe. |
| Nachholregel nach Stromausfall je Kanal | Pumpe | **Widerspricht der festgelegten Regel** (verpasste Gabe geht in die letzte Gabe des Tages). Nur bauen, wenn die Regel geändert werden soll. |
| Display-Entwurf „Testbildschirm“ | Display | `doku/entwurf-testbildschirm/`, Canvas https://claude.ai/artifact/3ZobhvufTMVD3rgDNEhaSv. Nur noch Referenz. |

## Erledigt (aus beiden Listen)

| Idee | gebaut |
|---|---|
| Sonnenaufgang-/-untergang-Dimmung | 2026-12-06 (Tageslicht-Einstellungen) |
| Jahreszeitliche Lichtdauer | abgedeckt durch „Wie am Wetterort“ (echte Sonnenzeiten, Zeitverschiebung) |
| Wolkendimmung nach Wetter | 2026-12-04 |
| Mondlicht | 2026-12-01 |
| Restmengen-Zähler mit 10-Tage-Vorwarnung | 2026-12-04 |
| Ansaugen nach Flaschenwechsel | 2026-12-04 |
| Dünger-Datenbank | 2026-12-05 |
| Kalibrierung je Geschwindigkeitsstufe | 2026-12-04 |
| RTC DS3231 an der Pumpe | in der Firmware |
| Einzelgabe vor Licht-an (Carbo) | 2026-12-04 |
| Geräte-Ausfallüberwachung | ntfy nach 5 min ohne Funk |
| Speicher-Diagnose | 2026-12-03 |
| App mit Web-Server (`digest`), ntfy-Push | 2026-12-05 |

## Zurückgestellt (nur auf Zuruf)

| Idee | Grund |
|---|---|
| Wöchentliche Dosierungen | Entscheidung 2026-11-29 (Wochentags-Plan siehe oben) |
| iPhone-App | braucht Mac/Xcode oder Cloud-Build und Apple-Konto |
| MQTT | optional, nur falls nötig |
| RS485 statt ESP-NOW | nur falls ESP-NOW unzuverlässig ist, Pins bleiben reserviert |
| Hardware-Not-Aus über EN | Platine vorbereitet (R13/JP10), vorerst nicht gebaut |

## Verworfen

| Idee | Datum |
|---|---|
| Heizer-/Lüftersteuerung per Relais | 2026-12-02 |
| HTTP zwischen Display und Geräten | 2026-12-03, ESP-NOW bleibt |
| Package `zentrale.yaml` als Ganzes | 2026-12-03, nur Speicher-Diagnose übernommen |

## Offene Aufgaben (To-do)

| ✓ | Aufgabe | Hinweis |
|---|---|---|
| ☐ | 4.3B flashen und testen | per USB-C, vorher Port nennen; E32 dabei ausschalten (gleicher Gerätename) |
| ☐ | 4.3B-Gehäuse am echten Gerät prüfen | USB-C-Lage, Abstand der Ecksäulen, Rastbuckel |
| ☐ | E32-Gehäuse drucken | 4 Teile, Stift im Köcher testen (`KLEMM_SPIEL`) |
| ☐ | Teile kaufen | Einschmelzmuttern M3x4x5, M3 × 8 Zylinderkopf, Dübel, Moosgummi (Stückliste) |
| ☐ | Dosierpumpe aufbauen | Teile bestellt; vor echtem Betrieb Obergrenze Kanal 1/2 (testweise 50 ml) klären |
| ☐ | Leistungsteil Lichtsteuerung aufbauen | MOSFET-Platine, Sicherungen, Netzteil |
| ☐ | Home Assistant anbinden | für Claude noch nicht erreichbar |
