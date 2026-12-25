**Deutsch** | [English](README.en.md)

# Entwurf „Testbildschirm“ (Display-Oberfläche)

Stand: 2026-12-01. **Nur Entwurf – noch nicht umsetzen.** Nichts davon ist in
`touch-display.yaml`, `touch-display-43b.yaml` oder den Packages eingebaut.
Erst nach Freigabe durch den Nutzer übertragen.

Live-Vorschau (Design-Canvas): https://claude.ai/artifact/3ZobhvufTMVD3rgDNEhaSv

## Bildschirme

Alle im Format 480 × 320 (quer), entworfen für das bisherige Display E32R40T.

| Datei | Bildschirm | Inhalt |
|---|---|---|
| `Main.dc.html` | Übersicht | Status, Uhrzeit, Kacheln Temperatur / Licht / Dünger-Vorrat / Füllstand, Tasten Fütterungspause und Mondlicht |
| `Licht.dc.html` | Licht | Tageskurve (Sonnenaufgang, Tag, Sonnenuntergang, Mondlicht), Kanäle einzeln schaltbar, Modus Automatik / Manuell / Aus |
| `Fuetterung.dc.html` | Fütterungspause aktiv | Ring-Countdown, was pausiert ist, „+ 5 Minuten“ und „Pause beenden“ |
| `Nacht.dc.html` | Nachtmodus · Mondlicht | Fast schwarz, große Uhr, Mondlicht-Status, nächste Ereignisse, „Zum Aufwecken antippen“ |
| `Alarm.dc.html` | Alarm | Bernstein statt Rot, Hauptalarm groß (z. B. Temperatur), weitere Hinweise als Zeile, „Ton aus“ und „Quittieren“ |
| `Dosierung.dc.html` | Dosierung | Nächste Dosis, 4 Kanäle mit eigenem Vorratsbalken und Schalter, „Vorrat aufgefüllt“ und „Jetzt dosieren“ |

`canvas.json` ist die Anordnung der Bildschirme im Canvas.

## Stil

Dunkel und gedämpft (Grund `#0E1418`, Karten `#161E23`), Schrift Inter,
eine Akzentfarbe Türkis `#5FC4B8`, Warnungen in Bernstein `#E0A458`.
Tasten mindestens 44 px hoch.

## Vor einer Umsetzung zu klären

- Beide Displays bedienen (Vorgabe in `CLAUDE.md`): Entwurf auf 800 × 480 für das 4.3B anpassen.
- Kanalfarben der Dosierung: im Entwurf alle Türkis, festgelegt sind Kanal 1 Hellblau, 2 Violett, 3 Türkis, 4 Pink.
- Kanalnamen (Dünger je Kanal) eintragen, Werte im Entwurf sind Platzhalter.
- Dünger-Kachel der Übersicht auf 4 Kanäle umstellen (z. B. „4 Kanäle · 1 fast leer“).
- Temperatur, Füllstand, Fütterungspause und Warnton sind in `doku/ideen.md` noch offen.
