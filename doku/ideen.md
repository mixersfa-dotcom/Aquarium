**Deutsch** | [English](ideen.en.md)

# Ideenliste

Stand: 2026-12-14. Zusammengeführt mit der Ideenliste aus den Chats im
Claude-Projekt (zuletzt Stand 14.12.2026), Doppelte gestrichen, gegen den Code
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
| Luft-im-Schlauch-Sensor | Pumpe | DFRobot SEN0370 zum Test, Plan B Kupferfolie an Touch-Pins. Offen: Test mit Wasser und Dünger, 4 freie Eingänge (evtl. I²C-Erweiterung). |
| Maximale Laufzeit pro Dosiervorgang je Kanal | Pumpe | Zusätzliche Sicherheitsgrenze. Muss für die volle Tagesmenge reichen (Carbo-Einzelgabe). |
| Zeitlicher Mindestabstand zwischen Kanälen | Pumpe | z. B. 15 min, die Pumpe staffelt gleichzeitig fällige Gaben selbst. Chat 10.12.: zusätzlich je Kanalpaar einstellbar (z. B. 30 min zwischen NPK und Eisen, gegen Ausfällen). |
| Anti-Tropf-Rücklauf, einstellbar und abschaltbar | Pumpe | Nach jeder Gabe kurz rückwärts, Menge je Kanal einstellbar und in der Mengenrechnung berücksichtigt. |
| Manuelle Sondergabe | Display, App, Pumpe | Menge wählen, zählt gegen eine eigene Tageshöchstmenge je Kanal, wird von der Restmenge abgezogen. |
| Dosierplan nach Wochentagen | Pumpe, Display, App | Je Kanal Tage ohne Gabe oder mit anderer Menge (z. B. Wasserwechseltag, Makro nur Mo/Mi/Fr), Anzeige der nächsten Gabe. **Abgrenzen:** wöchentliche Dosierungen sind zurückgestellt; der Chat-Vorschlag 14.12. „Wochenmenge statt Tagesmenge“ widerspricht dem, hier bleibt es eine Tagesdosierung mit Ausnahmen. |
| Neustart-Meldung per ntfy | alle | Grund (Stromausfall, Watchdog, Brownout, Update) mit Uhrzeit. |
| Funkqualität je Gerät, eigene Seite am Display | Display (beide) | RSSI und verlorene Pakete, ntfy bei dauerhaft schlechter Verbindung. Die Ausfallmeldung nach 5 min gibt es schon. |
| Verbrauchsübersicht je Kanal | App | ml pro Woche/Monat. Reichweite in Tagen gibt es schon (Restmenge). |
| Zeitraffer-Vorschau des Lichtprogramms | Licht, Display | Nur bei „Feste Zeiten“. Ganzer Tag aller 11 Kanäle in ca. 60 s am echten Licht, danach zurück. |
| CO2-Nachtabschaltung (**für später**) | Licht | Magnetventil über freien Ausgang (GPIO 4/33; 13/14 jetzt I²C der Strommessung), gekoppelt an Licht-an/-aus mit Vorlauf (z. B. 1 h vor an, 1 h vor aus). Folgt Lichtprofil, Urlaub und Wasserwechsel-Modus, Zustand am Display. |
| pH-Messung mit CO2-Sicherheitsabschaltung (übernommen 13.12.) | Licht (oder eigenes Gerät) | pH-Sonde mit Verstärker (PH-4502C oder DFRobot pH V2 über ADS1115), Zwei-Punkt-Kalibrierung (pH 4/7) als Assistent, Verlauf, Alarm über Alarmgrenzen. Unter Sicherheitsgrenze schließt das CO2-Ventil sofort. Setzt die CO2-Steuerung voraus. |
| Leckage-Melder (übernommen 13.12.) | Pumpe, Display | Unter dem Unterschrank und in einer Auffangwanne der Pumpe. Bei Nässe stoppt die Pumpe alle Kanäle, Vollbild-Warnung am Display, ntfy mit hoher Priorität. Offen: Sensor, Pin (Pumpe hat wenige frei). |

## Ideen: noch nicht entschieden

| Idee | Gerät | Hinweis |
|---|---|---|
| Temperatursensor DS18B20 mit Alarm, dazu 24-h-Verlauf | Licht | Alarmregel steht (1,5 °C). Pin frei (GPIO 4/33; 13/14 jetzt I²C der Strommessung, 4,7 kΩ). Offen: Sollwert, Sensor kaufen. |
| Füllstandssensor (Verdunstung) bzw. Nachfüllautomatik (ATO) | Licht | Alarmregel steht (10 %/15 %). Chat 14.12.: zwei Schwimmer (Arbeit und Sicherheit), Pumpe aus Osmose-Kanister, maximale Laufzeit je Nachfüllung und Tag als harte Grenze, sonst Sperre und ntfy; nachgefüllte Menge als Verdunstung am Display. |
| Übertemperaturschutz LED-Leuchte und MOSFETs | Licht | NTC oder DS18B20 am Kühlkörper bzw. an den MOSFETs, ab z. B. 60 °C dimmt die Lichtsteuerung stufenweise, Anzeige am Display, ntfy. |
| Fütterungspause und Wartungs-/Wasserwechsel-Modus | Display (beide), App | **Zusammengelegt** (pausieren die Dosierung): Fütterung kurz, Wasserwechsel mit Arbeitslicht und unterdrückten Temperatur-/Füllstandsalarmen (z. B. 90 min), beide enden automatisch. Datum des letzten Wasserwechsels merken. Bildschirm im Entwurf vorhanden. |
| Schlauchwechsel zusätzlich nach Laufzeit | Pumpe | Erinnerung nach Tagen gibt es schon; hier zusätzlich nach Umdrehungen/Betriebsstunden. |
| Bediensperre mit PIN | Display (beide) | Anzeige und Fütterungspause frei; Einstellungen, Kalibrierung, Wasserwechsel und manuelle Pumpenläufe nur mit PIN, sperrt nach z. B. 2 min wieder. Not-Aus bleibt immer frei. |
| Wassertest-Logbuch | App (oder Display) | NO3, PO4, K, Fe, KH, GH mit Datum, Verlauf als Diagramm neben den Dosiermengen, Erinnerung „Wasser testen“. |
| Wasserwechsel-Erinnerung | Display, App | Niedrige Priorität, abschaltbar, per ntfy. Passt zum Wasserwechsel-Modus. |
| Dosier-Log | Display oder App | SD-Karte vorerst ungenutzt. Offen: Flash oder App, wie lange. |
| Warnton | Display | Nur das E32 hat Lautsprecher. Offen: nur E32 oder externer Summer, Nachtruhe. |
| Nachholregel nach Stromausfall je Kanal | Pumpe | **Widerspricht der festgelegten Regel** (verpasste Gabe geht in die letzte Gabe des Tages). Nur bauen, wenn die Regel geändert werden soll. Chat 10.12.: Nachholfenster z. B. 2 h, ntfy-Meldung, Carbo nie nach Licht-an. |
| Uhrzeit-Rückfall vom Display | Display, Licht | Fällt NTP aus, verteilt das Display die Zeit per ESP-NOW; Geräte zeigen die Zeitquelle. Die Pumpe hat schon ihren DS3231, das 4.3B hat eine RTC PCF85063A an Bord, das E32 keine. Nötig vor allem für die Lichtsteuerung. |
| Datum der letzten Kalibrierung anzeigen | Pumpe, Display | Rest des Kalibrier-Assistenten (der Assistent selbst ist gebaut). |
| Status-Ampel über die RGB-LED erweitern | Display E32 | Gibt es schon (rot = Not-Aus, gelb = Pumpe fehlt oder meldet Problem). Offen: gelb auch bei Vorwarnung (Dünger bald leer), blau bei Pause, nachts dimmen. Das 4.3B hat keine RGB-LED. |
| Futterautomat als eigenes Modul | neues Gerät | Schrittmotor mit Schnecke oder Trommel (3D-Druck), per ESP-NOW vom Display, löst die Fütterungspause aus, im Urlaub weniger. |
| Strömungspumpen-Steuerung | Licht | 12-V-PWM-Pumpe an freiem Ausgang, Modi konstant/Puls/Zufall, nachts schwächer, bei Fütterung und Wasserwechsel aus. |
| Leitwert-Messung (EC/TDS) | Licht (oder eigenes Gerät) | z. B. DFRobot Gravity TDS mit Temperaturausgleich (braucht den Temperatursensor), Trend zeigt Anreicherung und fälligen Wasserwechsel. |
| Display-Entwurf „Testbildschirm“ | Display | `doku/entwurf-testbildschirm/`, Canvas https://claude.ai/artifact/3ZobhvufTMVD3rgDNEhaSv. Nur noch Referenz. |

## Erledigt (aus beiden Listen)

| Idee | gebaut |
|---|---|
| Ersteinrichtungs-Assistent am Display (WLAN, Ort, Aquarium, Namen, Licht-an, Kalibrieren; Chat 22.12.) | 2026-12-22, beide Displays, noch nicht geflasht; WLAN-Wechsel am Gerät ungetestet |
| Lichtkanal kopieren (mit Faktor) und Lichtgruppen | 2026-12-24, 4.3B und Licht geflasht, E32 noch nicht, am Gerät ungetestet |
| Standschutz für selten genutzte Pumpenkanäle, Prüfsumme für alle Befehle an die Pumpe | 2026-12-24, geflasht, an der Pumpe ungetestet |
| Sicherung/Wiederherstellung (App, Zwischenablage, ohne Kalibrierwerte; Dosiermengen nur zum Nachlesen) | 2026-12-14 |
| Lichtprofile (3 Sätze Kanal-Maxima, aktives Profil im Flash) | 2026-12-14 |
| Blockade-Erkennung per StallGuard (ab Werk aus, Schwelle an der echten Pumpe einstellen) | 2026-12-14, ungetestet |
| LED-Ausfallerkennung per INA226 (eigene Platine mit 11 × INA226, Stecker J5, Leistung in W) | 2026-12-14, ungetestet |
| 24-h-Verlaufsdiagramm (Tageslicht und Leistung; Temperatur folgt mit dem Sensor) | 2026-12-14 |
| Einschleich-Rampe (ab +20 % über 7 Tage) | 2026-12-14 |
| Einschleichen am Display und in der App: Stand, neu starten, Dauer, Schwelle | 2026-12-31 |
| Farbtemperatur-Regler (aus den Kanalfarben, Rot/Grün/Pink bleiben) | 2026-12-14 |
| Urlaubsmodus (Licht 70 %, Dosierung 50 %, nur dunkler, Restmengen-Prüfung) | 2026-12-14 |
| Sonnenaufgang-/-untergang-Dimmung | 2026-12-06 (Tageslicht-Einstellungen) |
| Gewitter-Simulation (nur bei Gewitter am Wetterort, Start aus) | 2026-12-07; Chat-Vorschlag 12.12. „zufällige Abende“ dadurch abgedeckt |
| Eingewöhnungsprogramm Licht (Helligkeit, optional Dauer) | 2026-12-07 |
| Anbruchdatum je Flasche (nur Anzeige, ohne Grenze und Hinweis) | 2026-12-07 |
| Jahreszeitliche Lichtdauer (auch Chat 12.12.) | abgedeckt durch „Wie am Wetterort“ (echte Sonnenzeiten, Zeitverschiebung, Carbo folgt) |
| Wolkendimmung nach Wetter (auch Chat 08.12.) | 2026-12-04, holt die Lichtsteuerung selbst, Untergrenze einstellbar |
| Mondlicht nach Mondphase (auch Chat 08.12.) | 2026-12-01 |
| Restmengen-Zähler mit 10-Tage-Vorwarnung | 2026-12-04 |
| Ansaugen nach Flaschenwechsel | 2026-12-04 |
| Schlauch entleeren (rückwärts in die Flasche) | 2026-12-30, an der Pumpe ungetestet |
| Dünger-Datenbank | 2026-12-05 |
| Kalibrier-Assistent, je Geschwindigkeitsstufe (Chat 08.12.) | 2026-12-04 (ohne Datum der letzten Kalibrierung) |
| Schlauchwechsel-Erinnerung nach Tagen (Chat 11.12.) | in der Firmware; nach Laufzeit/Litern siehe oben |
| RTC DS3231 an der Pumpe | in der Firmware |
| Einzelgabe vor Licht-an (Carbo) | 2026-12-04 |
| Geräte-Watchdog (Chat 08./09.12.) | ntfy nach 5 min ohne Funk, Status am Display |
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
| Licht-Mittagspause (Siesta) | 2026-12-09 |
| Display-Schlaf-/Nachtmodus ab Licht-aus | 2026-12-09 |
| Täglicher Statusbericht per ntfy | 2026-12-09 |
| Firmware-/Protokoll-Versionsabgleich | 2026-12-09 |

## Offene Aufgaben (To-do)

| ✓ | Aufgabe | Hinweis |
|---|---|---|
| ☐ | 4.3B Bedienung durchprüfen | geflasht (zuletzt 14.12. per WLAN), Bedienung und neue Seiten noch nicht am Gerät durchgetestet |
| ☐ | DS3231 an der Pumpe prüfen | meldet „Communication failed“ (14.12.), Verkabelung/Adresse 0x68 prüfen |
| ☐ | StallGuard-Schwelle einstellen | an der aufgebauten Pumpe „Last (StallGuard)“ ablesen, „Blockade-Schwelle“ darunter |
| ☐ | Strommess-Platine bestellen und anschließen | `pcb/strom/`, SMD bestückt, Teile in `doku/stueckliste-lichtplatine.md`, J1 1:1 an J5 |
| ☑ | Vorschaubilder neu erzeugen | erledigt 2026-12-22 (alle Seiten beider Displays) |
| ☐ | Ersteinrichtung am Gerät testen | vor allem WLAN-Suche und -Wechsel, danach Funk zu Pumpe und Licht prüfen (Not-Aus!) |
| ☐ | 4.3B-Gehäuse am echten Gerät prüfen | USB-C-Lage, Abstand der Ecksäulen, Rastbuckel |
| ☐ | E32-Gehäuse drucken | 4 Teile, Stift im Köcher testen (`KLEMM_SPIEL`) |
| ☐ | Teile kaufen | Einschmelzmuttern M3x4x5, M3 × 8 Zylinderkopf, Dübel, Moosgummi (Stückliste) |
| ☐ | Dosierpumpe aufbauen | Teile bestellt; vor echtem Betrieb Obergrenze Kanal 1/2 (testweise 50 ml) klären |
| ☐ | Leistungsteil Lichtsteuerung aufbauen | MOSFET-Platine, Sicherungen, Netzteil |
| ☐ | Home Assistant anbinden | für Claude noch nicht erreichbar |
