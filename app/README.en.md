[Deutsch](README.md) | **English**

# Lumidos – aquarium app (Android and Windows)

Flutter app for the aquarium controller. It talks **only to the display** on the
home network (ESPHome web server, digest authentication, live values via `/events`).

- Overview: emergency stop, connection to pump and light, dosing today, warnings
- Dosing: set up a channel (freshwater/saltwater as on the display), upper limit, channel on/off
- Light: search weather location, maximum per channel

The interface on the display is defined in `../packages/app_schnittstelle.yaml`.
User and password: `web_benutzer` / `web_passwort` in `../secrets.yaml`.

## Building (Android, on Windows)

```powershell
$env:Path = "$HOME\dev\flutter\bin;$env:Path"
flutter build apk --release
```

The APK is then in `build\app\outputs\flutter-apk\app-release.apk`.
It is signed with the debug key (for installing yourself only).

## Windows app

Same interface as on the phone, portrait window (420 × 820, resizable).
Requirements: Visual Studio 2022 with "Desktop development with C++" and
Windows developer mode (Settings > For developers).

```powershell
$env:Path = "$HOME\dev\flutter\bin;$env:Path"
flutter build windows --release
Copy-Item build\windows\x64\runner\Release\* "$env:USERPROFILE\Apps\Lumidos" -Recurse -Force
```

Start `Lumidos.exe` from `%USERPROFILE%\Apps\Lumidos` (shortcut on the
desktop). The program needs the files next to it (`data`, DLLs); the EXE
alone does not run. The password is stored encrypted in the Windows Credential Manager.

**Language:** the app interface is currently German only.
