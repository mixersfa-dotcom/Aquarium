**Deutsch** | [English](README.en.md)

# Lumidos – Aquarium-App (Android und Windows)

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

## Windows-App

Gleiche Oberfläche wie am Handy, Fenster hochkant (420 × 820, größer ziehbar).
Voraussetzung: Visual Studio 2022 mit „Desktopentwicklung mit C++“ und der
Windows-Entwicklermodus (Einstellungen > Für Entwickler).

```powershell
$env:Path = "$HOME\dev\flutter\bin;$env:Path"
flutter build windows --release
Copy-Item build\windows\x64\runner\Release\* "$env:USERPROFILE\Apps\Lumidos" -Recurse -Force
```

Gestartet wird `Lumidos.exe` aus `%USERPROFILE%\Apps\Lumidos` (Verknüpfung auf dem
Desktop). Das Programm braucht die Dateien daneben (`data`, DLLs), nur die EXE
allein läuft nicht. Das Passwort liegt verschlüsselt in der Windows-Anmeldeverwaltung.
