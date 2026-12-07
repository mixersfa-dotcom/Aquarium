# Ideenliste

Stand: 2026-12-07. Abgeglichen mit den offenen Punkten aus `CLAUDE.md`,
`doku/stueckliste.md` und `cad/README.md`. Ideen sind erst gebaut, wenn sie
hier abgehakt sind. Neue Funktionen werden vorher besprochen.

## Stand der Geräte

| Gerät | Stand |
|---|---|
| Dosierpumpe | Firmware fertig und geflasht, Platine (KiCad) fertig, Teile größtenteils bestellt, Hardware noch nicht aufgebaut |
| Lichtsteuerung | Firmware fertig und geflasht (11 Kanäle, Wetter, Mond, Tageslicht), Platine fertig, Leistungsteil noch nicht aufgebaut |
| Display E32R40T (günstige Variante) | läuft; neues Gehäuse mit Stiftköcher entworfen (2026-12-07), noch nicht gedruckt |
| Display 4.3B (teure Variante) | Firmware kompiliert, Gerät kommt diese Woche; Gehäuse entworfen, Tischständer wird gedruckt |
| App Lumidos | Android und Windows gebaut, Windows läuft; Android am Gerät noch nicht getestet |

## Ideen

| ✓ | Idee | Gerät | Stand / offene Fragen |
|---|---|---|---|
| ✓ | Sonnenaufgang-/Sonnenuntergang-Dimmung | Lichtsteuerung | **Gebaut 2026-12-06** (Tageslicht-Einstellungen): Sonnenzeiten wie am Wetterort oder feste Zeiten, Dauer Auf-/Untergang, Zeitverschiebung, Wolkendimmung. |
| ☐ | Temperatursensor DS18B20 mit Alarm | Lichtsteuerung | Alarmregel steht schon fest (1,5 °C Abweichung vom Sollwert, ntfy-Versand ist gebaut). Pin jetzt möglich: an der Lichtsteuerung sind GPIO 4, 13, 14, 33 frei (plus 4,7 kΩ Pull-up). Offen: Sollwert, Sensor kaufen. |
| ☐ | Füllstandssensor (Verdunstung, Nachfüllbedarf) | Lichtsteuerung | Alarmregel steht (Vorwarnung 10 %, Alarm 15 %). Offen: Sensorart (Schwimmer, kapazitiv, Ultraschall), nur warnen oder auch nachfüllen (eigenes Sicherheitsthema). |
| ☐ | Luft-im-Schlauch-Sensor | Dosierpumpe | **Geplant** (siehe CLAUDE.md): DFRobot SEN0370 pro Kanal, stoppt den Kanal und sendet ntfy. Offen: Test mit Wasser und Dünger, 4 freie Eingänge (evtl. I²C-Erweiterung). |
| ☐ | Fütterungspause | Display (beide) | Bildschirm im Entwurf „Testbildschirm“ vorhanden. Offen: was pausiert (Dosierung, Licht, später Strömungspumpe) und wie lange. |
| ☐ | Dosier-Log | Display | SD-Karte bleibt vorerst ungenutzt (Entscheidung 2026-12-03), beim 4.3B ist die SD-Karte über den IO-Expander unklar. Alternative: Log im Flash oder in der App. Offen: wo speichern, wie lange aufheben. |
| ☐ | Warnton | Display | Nur das E32 hat einen Lautsprecherausgang, das 4.3B nicht (Regel: beide Displays gleich). Push über ntfy ist schon gebaut. Offen: nur am E32 oder externer Summer, Nachtruhe. |
| ☐ | Display-Entwurf „Testbildschirm“ | Display (beide) | Sechs Bildschirme (Übersicht, Licht, Fütterung, Nacht, Alarm, Dosierung), `doku/entwurf-testbildschirm/`. **Noch nicht umsetzen**, Freigabe offen. |

## Zurückgestellt (nur auf Zuruf)

| Idee | Grund |
|---|---|
| Wöchentliche Dosierungen | Entscheidung 2026-11-29, erst wieder auf Wunsch |
| iPhone-App | braucht Mac/Xcode oder Cloud-Build und Apple-Konto |
| MQTT | optional, nur falls nötig |
| RS485 statt ESP-NOW | nur falls ESP-NOW unzuverlässig ist, Pins bleiben reserviert |
| Hardware-Not-Aus über EN | Platine vorbereitet (R13/JP10), vorerst nicht gebaut |

## Offene Aufgaben (To-do)

| ✓ | Aufgabe | Hinweis |
|---|---|---|
| ☐ | 4.3B flashen und testen | per USB-C, vorher Port nennen; E32 dabei ausschalten (gleicher Gerätename) |
| ☐ | 4.3B-Gehäuse am echten Gerät prüfen | USB-C-Lage, Abstand der Ecksäulen, Rastbuckel |
| ☐ | Schwalbenschwanz testen | Tischständer 4.3B mit Spiel 0,02 mm; klemmt es, auf 0,05 mm |
| ☐ | E32-Gehäuse drucken | 4 Teile, Stift im Köcher testen (`KLEMM_SPIEL`) |
| ☐ | Teile kaufen | Einschmelzmuttern M3x4x5, M3 × 8 Zylinderkopf, Dübel, Moosgummi (Stückliste) |
| ☐ | Android-App am Handy testen | |
| ☐ | Dosierpumpe aufbauen | Teile bestellt; vor echtem Betrieb Obergrenze Kanal 1/2 (testweise 50 ml) klären |
| ☐ | Leistungsteil Lichtsteuerung aufbauen | MOSFET-Platine, Sicherungen, Netzteil |
| ☐ | Home Assistant anbinden | für Claude noch nicht erreichbar |
