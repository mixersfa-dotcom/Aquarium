**Deutsch** | [English](seiten.en.md)

# Seiten der Touch-Displays (Blockdiagramm)

Stand: 2026-12-30. Nach jeder Änderung am Display neu erstellen.

Blöcke = Seiten, Pfeile = Wege per Taste. Die **Navigationsleiste** unten
(Start, Dosierung, Licht, Optionen) erreicht die vier Hauptseiten von überall,
wo sie sichtbar ist. Zurück-/Abbrechen-Wege sind als Pfeil zur Ausgangsseite
eingezeichnet, wenn sie woanders hinführen als dorthin, woher man kam.

## Waveshare 4.3B (800 × 480)

```mermaid
flowchart LR
  NAV[["Navigationsleiste"]]
  NAV --> START & DOS & LICHT & OPT

  subgraph Haupt["Hauptseiten"]
    START["Start"]
    DOS["Dosierung"]
    LICHT["Licht"]
    OPT["Optionen"]
  end

  START -- "Not-Aus" --> NOTAUS["Not-Aus-Rückfrage"]
  NOTAUS --> START
  START -- "Ring antippen" --> KM
  START -- "Licht-Kachel" --> LICHT
  HILFEBTN(("? oben rechts")) --> HILFE["Hilfe (QR-Code)"]

  DOS -- "Kanal antippen" --> KM["Kanal-Menü"]
  KM --> EINR["Dosierung einrichten (Assistent)"]
  KM --> FL["Flasche"]
  FL -- "Entleeren" --> RF
  RF -- "Entleeren" --> FL
  KM --> KAL["Kalibrieren (Geschwindigkeit, Drehrichtung)"]
  KAL -- "Drehrichtung" --> RF
  RF -- "Drehrichtung" --> KAL
  KM -- "Kanal aktivieren" --> RF["Rückfrage"]
  KM -- "Lösungsname" --> TAST["Tastatur"]
  KM --> SS["Standschutz"]:::neu
  SS -- "Einschalten" --> RF
  SS --> KM
  DOS -- "Dosierzeiten" --> DZ["Dosierzeiten und Zeitversatz"]:::neu
  DZ --> DOS
  DOS -- "Einschleichen" --> EIN["Einschleichen"]:::neu
  DOS -- "Schlauchwechsel" --> SW["Schlauchwechsel"]:::neu
  SW -- "Gewechselt" --> RF
  SW --> DOS
  START -- "Hinweisfenster: Anzeigen" --> SW
  EIN -- "Neu starten" --> RF
  EIN --> DOS
  EINR --> DUE["Dünger-Datenbank"]
  DUE --> EINR
  EINR -- "Obergrenze anheben?" --> RF
  RF -- "Standschutz abbrechen" --> SS
  RF --> DOS
  EINR --> DOS
  FL --> KM
  KAL --> KM

  LICHT -- "Kanal antippen" --> LK["Lichtkanal"]
  LK -- "Name" --> TAST
  LK -- "Kopieren auf" --> KOP["Kanal kopieren"]:::neu
  KOP --> LICHT & LK
  LK --> LICHT
  LICHT --> TL["Tageslicht"] & MOND["Mondlicht"] & GW["Gewitter"] & EW["Eingewöhnung"]
  LICHT --> PR["Lichtprofil"]:::neu & FT["Farbtemperatur"]:::neu & V24["Verlauf 24 h"]:::neu & GRP["Gruppen"]:::neu
  GRP -- "Umbenennen" --> TAST
  TL & MOND & GW & EW & PR & FT & V24 & GRP --> LICHT

  OPT --> WAS["Netto-Wassermenge"]
  OPT --> UR["Urlaub"]:::neu
  OPT --> GER["Geräte und Funk, Signalstärke, Weg (Funk/WLAN)"]
  OPT -- "Wetterort" --> TAST
  WAS & UR & GER --> OPT
  TAST --> DOS & LK & GRP & OPT

  SYS(("erster Start")) --> ERST["Ersteinrichtung (7 Schritte)"]:::neu
  GER -- "Ersteinrichtung" --> ERST
  ERST --> WAS & TL & KAL & TAST
  WAS & TL & KAL & TAST -. "wenn Einrichtung offen" .-> ERST
  ERST -- "Später / Fertig" --> START

  classDef neu fill:#13706A,color:#fff,stroke:#22C3B0
```

## LCDWIKI E32R40T (480 × 320)

```mermaid
flowchart LR
  NAV[["Navigationsleiste"]]
  NAV --> START & DOS & LICHT & OPT

  subgraph Haupt["Hauptseiten"]
    START["Start"]
    DOS["Dosierung"]
    LICHT["Licht"]
    OPT["Optionen"]
  end

  START -- "Not-Aus" --> NOTAUS["Not-Aus-Rückfrage"]
  NOTAUS --> START
  START -- "Kachel Dosierpumpe" --> DOS
  START -- "Kachel Licht" --> LICHT

  DOS -- "Kanal antippen" --> KM["Kanal-Menü"]
  KM --> EINR["Dosierung einrichten (Assistent, mit Dünger-Auswahl)"]
  KM --> FL["Flasche"]
  FL -- "Entleeren" --> RF
  RF -- "Entleeren" --> FL
  KM --> KAL["Kalibrieren (Geschwindigkeit, Drehrichtung)"]
  KAL -- "Drehrichtung" --> RF
  RF -- "Drehrichtung" --> KAL
  KM -- "Kanal aktivieren" --> RF["Rückfrage"]
  KM -- "Lösungsname" --> TAST["Tastatur"]
  KM --> SS["Standschutz"]:::neu
  SS -- "Einschalten" --> RF
  SS --> KM
  DOS -- "Dosierzeiten" --> DZ["Dosierzeiten und Zeitversatz"]:::neu
  DZ --> DOS
  KM -- "Einschleichen" --> EIN["Einschleichen"]:::neu
  KM -- "Schlauchwechsel" --> SW["Schlauchwechsel"]:::neu
  SW -- "Gewechselt" --> RF
  SW --> DOS
  START -- "Hinweisfenster: Anzeigen" --> SW
  EIN -- "Neu starten" --> RF
  EIN --> KM
  EINR -- "Obergrenze anheben?" --> RF
  EINR --> DOS & KM
  RF -- "Standschutz abbrechen" --> SS
  RF --> DOS
  FL & KAL --> KM

  LICHT -- "Kanal antippen" --> LK["Lichtkanal"]
  LK -- "Name" --> TAST
  LK -- "Kopieren auf" --> KOP["Kanal kopieren"]:::neu
  KOP --> LICHT & LK
  LK --> LICHT
  LICHT -- "Sonne" --> TL["Tageslicht"]
  LICHT --> MOND["Mondlicht"]
  LICHT -- "Mehr" --> MEHR["Weitere Programme (7 Kacheln)"]
  TL & MOND --> LICHT
  MEHR --> GW["Gewitter"] & EW["Eingewöhnung"]
  MEHR --> PR["Lichtprofil"]:::neu & FT["Farbtemperatur"]:::neu & V24["Verlauf 24 h"]:::neu & UR["Urlaub"]:::neu & GRP["Gruppen"]:::neu
  GRP -- "Umbenennen" --> TAST
  GW & EW & PR & FT & V24 & UR & GRP --> MEHR
  MEHR -- "Zurück" --> LICHT

  OPT --> AQ["Aquarium"]
  AQ -- "Wassermenge" --> WF["Wassermenge-Rückfrage"]
  WF --> AQ
  OPT --> GER["Geräte und Funk, Signalstärke, Weg (Funk/WLAN)"]
  OPT --> HILFE["Hilfe (QR-Code)"]
  OPT -- "Wetterort" --> TAST
  HILFE --> OPT
  TAST --> DOS & LK & GRP & OPT

  SYS(("erster Start")) --> ERST["Ersteinrichtung (7 Schritte)"]:::neu
  HILFE -- "Ersteinrichtung" --> ERST
  ERST --> AQ & TL & KAL & TAST
  AQ & TL & KAL & TAST -. "wenn Einrichtung offen" .-> ERST
  ERST -- "Später / Fertig" --> START

  classDef neu fill:#13706A,color:#fff,stroke:#22C3B0
```

Grün = am 2026-12-14 neu dazugekommen, Ersteinrichtung am 2026-12-22,
Kopieren, Gruppen und Standschutz am 2026-12-24, Dosierzeiten am 2026-12-30,
Einschleichen, Drehrichtung und Schlauchwechsel am 2026-12-31.

## Unterschiede

| | 4.3B | E32R40T |
|---|---|---|
| Hilfe | „?“ oben rechts auf jeder Seite | Taste unter Optionen |
| Weitere Lichtprogramme | Tasten direkt auf der Licht-Seite | Licht > „Mehr“ (7 Kacheln) |
| Einschleichen | Taste auf der Dosierung-Seite | Kanal-Menü |
| Schlauchwechsel | Taste auf der Dosierung-Seite | Kanal-Menü |
| Urlaub | Optionen > Urlaub | Licht > Mehr > Urlaub |
| Dünger-Datenbank | eigene Seite im Assistenten | Auswahl im Assistenten |
| Netto-Wassermenge | eigene Seite | Optionen > Aquarium mit Rückfrage |
| Ersteinrichtung starten | Optionen > Geräte und Funk | Optionen > Hilfe |
