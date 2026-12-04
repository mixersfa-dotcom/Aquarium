# Ideenliste

Stand: 2026-11-30. Vom Nutzer übernommen, mit Einordnung. Noch nichts davon
ist beschlossen oder gebaut. Offene Punkte stehen jeweils dabei.

## Stand der Geräte

| Gerät | Stand |
|---|---|
| Dosierpumpe | Firmware fertig, Board geflasht, Hardware noch nicht angeschlossen |
| Touch-Display | fertig: Bedienung, Not-Aus, Einrichtungs-Assistent, Gehäuse |
| Lichtsteuerung | noch nicht begonnen (Board, PWM-Pins und LED-Treiber offen) |

## Geplante Erweiterungen

| ✓ | Idee | Passendes Gerät | Einordnung / offene Fragen |
|---|---|---|---|
| ☐ | Temperatursensor DS18B20 mit Alarm bei Über-/Untertemperatur | Lichtsteuerung (noch frei planbar) | Braucht einen Pin, der Ein- **und** Ausgang kann, plus 4,7 kΩ Pull-up. An der Pumpe sind nur noch reine Eingänge frei (GPIO 36/39), GPIO 14 ist für RS485 reserviert. Am Display ist der I2C-Stecker (IO25/32) ebenfalls für RS485 reserviert. Offen: Grenzwerte, was beim Alarm passiert. |
| ☐ | Sonnenaufgang-/Sonnenuntergang-Dimmung | Lichtsteuerung | Passt zur geplanten Lichtlogik. Sonnenzeiten lassen sich lokal aus dem Wetterort berechnen (ESPHome `sun`) oder bei Open-Meteo mit abrufen. Offen: Dauer der Dämmerung, echte Ortszeit oder auf die eigene Zeitzone verschoben. |
| ☐ | Füllstandssensor (Verdunstung, Nachfüllbedarf) | Lichtsteuerung | Offen: Sensorart (Schwimmerschalter, kapazitiv, Ultraschall) und ob nur gewarnt oder auch nachgefüllt werden soll. Automatisches Nachfüllen wäre ein eigenes Sicherheitsthema. |
| ☐ | Fütterungspause-Button am Touch-Display | Display | Offen: Was pausiert? Dosierung, Licht oder eine Strömungs-/Filterpumpe (die es im Projekt noch nicht gibt), und wie lange. |
| ☐ | Dosier-Log auf der microSD-Karte | Display (hat den SD-Slot) | Die Pumpe meldet jede Gabe per ESP-NOW, das Display schreibt sie mit Zeit auf die Karte. `packet_transport` kann keine Texte, also eigene kleine Meldung nötig. Pins vorhanden (CS IO5, SPI 18/19/23). |
| ☐ | Warnton über den Lautsprecherausgang | Display (FM8002E, DAC IO26) | Lautsprecher (8 Ω, bis 1,5 W) muss angeschlossen werden. Sinnvoll für Not-Aus, Temperatur- und Füllstandsalarm. Offen: Nachtruhe (stumm zu bestimmten Zeiten?). |

## Display-Entwurf „Testbildschirm“ (2026-12-01)

Neuer Oberflächen-Entwurf mit sechs Bildschirmen (Übersicht, Licht,
Fütterungspause, Nachtmodus, Alarm, Dosierung mit 4 Kanälen). **Nur Entwurf,
noch nicht umsetzen.** Dateien und offene Punkte: `doku/entwurf-testbildschirm/`.
