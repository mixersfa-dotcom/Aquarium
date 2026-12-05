# Lumidos – Aquarium-App (Android)

Flutter-App für die Aquarium-Steuerung. Sie spricht **nur mit dem Display** im
Heimnetz (ESPHome-Web-Server, Anmeldung digest, Live-Werte über `/events`).

- Übersicht: Not-Aus, Verbindung zu Pumpe und Licht, Dosierung heute, Warnungen
- Dosierung: Kanal einrichten (Süßwasser/Seewasser wie am Display), Obergrenze, Kanal an/aus
- Licht: Wetterort suchen, Maximum je Kanal

Die Schnittstelle am Display steht in `../packages/app_schnittstelle.yaml`.
Benutzer und Passwort: `web_benutzer` / `web_passwort` in `../secrets.yaml`.

## Bauen (Windows)

```powershell
$env:Path = "$HOME\dev\flutter\bin;$env:Path"
flutter build apk --release
```

Die APK liegt danach in `build\app\outputs\flutter-apk\app-release.apk`.
Sie ist mit dem Debug-Schlüssel signiert (nur zum Selbst-Installieren).
