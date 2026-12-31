[Deutsch](seiten.md) | **English**

# Pages of the touch displays (block diagram)

Status: 2026-12-30. The German version is regenerated after every display change and is authoritative; this translation may lag behind. The displays themselves are labelled in German.

Blocks = pages, arrows = paths via buttons. The **navigation bar** at the bottom
(Start, Dosing, Light, Options) reaches the four main pages from everywhere
it is visible. Back/cancel paths are drawn as an arrow to the originating page
when they lead somewhere other than where you came from.

## Waveshare 4.3B (800 × 480)

```mermaid
flowchart LR
  NAV[["Navigation bar"]]
  NAV --> START & DOS & LICHT & OPT

  subgraph Haupt["Main pages"]
    START["Start"]
    DOS["Dosing"]
    LICHT["Light"]
    OPT["Options"]
  end

  START -- "Emergency stop" --> NOTAUS["Emergency-stop confirmation"]
  NOTAUS --> START
  START -- "Tap ring" --> KM
  START -- "Light tile" --> LICHT
  HILFEBTN(("? top right")) --> HILFE["Help (QR code)"]

  DOS -- "Tap channel" --> KM["Channel menu"]
  KM --> EINR["Set up dosing (wizard)"]
  KM --> FL["Bottle"]
  FL -- "Empty tube" --> RF
  RF -- "Empty tube" --> FL
  KM --> KAL["Calibrate (speed, direction)"]
  KAL -- "Direction" --> RF
  RF -- "Direction" --> KAL
  KM -- "Activate channel" --> RF["Confirmation"]
  KM -- "Solution name" --> TAST["Keyboard"]
  KM --> SS["Standstill protection"]:::neu
  SS -- "Switch on" --> RF
  SS --> KM
  DOS -- "Dosing times" --> DZ["Dosing times and time offset"]:::neu
  DZ --> DOS
  DOS -- "Ramp-in" --> EIN["Ramp-in (Einschleichen)"]:::neu
  DOS -- "Tube change" --> SW["Tube change (Schlauchwechsel)"]:::neu
  SW -- "Changed" --> RF
  SW --> DOS
  START -- "Reminder window: Show" --> SW
  EIN -- "Restart" --> RF
  EIN --> DOS
  EINR --> DUE["Fertiliser database"]
  DUE --> EINR
  EINR -- "Raise upper limit?" --> RF
  RF -- "Cancel standstill protection" --> SS
  RF --> DOS
  EINR --> DOS
  FL --> KM
  KAL --> KM

  LICHT -- "Tap channel" --> LK["Light channel"]
  LK -- "Name" --> TAST
  LK -- "Copy to" --> KOP["Copy channel"]:::neu
  KOP --> LICHT & LK
  LK --> LICHT
  LICHT --> TL["Daylight"] & MOND["Moonlight"] & GW["Thunderstorm"] & EW["Acclimatisation"]
  LICHT --> PR["Light profile"]:::neu & FT["Colour temperature"]:::neu & V24["History 24 h"]:::neu & GRP["Groups"]:::neu
  GRP -- "Rename" --> TAST
  TL & MOND & GW & EW & PR & FT & V24 & GRP --> LICHT

  OPT --> WAS["Net water volume"]
  OPT --> UR["Holiday"]:::neu
  OPT --> GER["Devices and radio, signal strength, path (radio/Wi-Fi)"]
  OPT -- "Weather location" --> TAST
  WAS & UR & GER --> OPT
  TAST --> DOS & LK & GRP & OPT

  SYS(("first start")) --> ERST["Initial setup (7 steps)"]:::neu
  GER -- "Initial setup" --> ERST
  ERST --> WAS & TL & KAL & TAST
  WAS & TL & KAL & TAST -. "while setup is open" .-> ERST
  ERST -- "Later / Done" --> START

  classDef neu fill:#13706A,color:#fff,stroke:#22C3B0
```

## LCDWIKI E32R40T (480 × 320)

```mermaid
flowchart LR
  NAV[["Navigation bar"]]
  NAV --> START & DOS & LICHT & OPT

  subgraph Haupt["Main pages"]
    START["Start"]
    DOS["Dosing"]
    LICHT["Light"]
    OPT["Options"]
  end

  START -- "Emergency stop" --> NOTAUS["Emergency-stop confirmation"]
  NOTAUS --> START
  START -- "Dosing pump tile" --> DOS
  START -- "Light tile" --> LICHT

  DOS -- "Tap channel" --> KM["Channel menu"]
  KM --> EINR["Set up dosing (wizard, with fertiliser selection)"]
  KM --> FL["Bottle"]
  FL -- "Empty tube" --> RF
  RF -- "Empty tube" --> FL
  KM --> KAL["Calibrate (speed, direction)"]
  KAL -- "Direction" --> RF
  RF -- "Direction" --> KAL
  KM -- "Activate channel" --> RF["Confirmation"]
  KM -- "Solution name" --> TAST["Keyboard"]
  KM --> SS["Standstill protection"]:::neu
  SS -- "Switch on" --> RF
  SS --> KM
  DOS -- "Dosing times" --> DZ["Dosing times and time offset"]:::neu
  DZ --> DOS
  KM -- "Ramp-in" --> EIN["Ramp-in (Einschleichen)"]:::neu
  KM -- "Tube change" --> SW["Tube change (Schlauchwechsel)"]:::neu
  SW -- "Changed" --> RF
  SW --> DOS
  START -- "Reminder window: Show" --> SW
  EIN -- "Restart" --> RF
  EIN --> KM
  EINR -- "Raise upper limit?" --> RF
  EINR --> DOS & KM
  RF -- "Cancel standstill protection" --> SS
  RF --> DOS
  FL & KAL --> KM

  LICHT -- "Tap channel" --> LK["Light channel"]
  LK -- "Name" --> TAST
  LK -- "Copy to" --> KOP["Copy channel"]:::neu
  KOP --> LICHT & LK
  LK --> LICHT
  LICHT -- "Sun" --> TL["Daylight"]
  LICHT --> MOND["Moonlight"]
  LICHT -- "More" --> MEHR["Further programmes (7 tiles)"]
  TL & MOND --> LICHT
  MEHR --> GW["Thunderstorm"] & EW["Acclimatisation"]
  MEHR --> PR["Light profile"]:::neu & FT["Colour temperature"]:::neu & V24["History 24 h"]:::neu & UR["Holiday"]:::neu & GRP["Groups"]:::neu
  GRP -- "Rename" --> TAST
  GW & EW & PR & FT & V24 & UR & GRP --> MEHR
  MEHR -- "Back" --> LICHT

  OPT --> AQ["Aquarium"]
  AQ -- "Water volume" --> WF["Water volume confirmation"]
  WF --> AQ
  OPT --> GER["Devices and radio, signal strength, path (radio/Wi-Fi)"]
  OPT --> HILFE["Help (QR code)"]
  OPT -- "Weather location" --> TAST
  HILFE --> OPT
  TAST --> DOS & LK & GRP & OPT

  SYS(("first start")) --> ERST["Initial setup (7 steps)"]:::neu
  HILFE -- "Initial setup" --> ERST
  ERST --> AQ & TL & KAL & TAST
  AQ & TL & KAL & TAST -. "while setup is open" .-> ERST
  ERST -- "Later / Done" --> START

  classDef neu fill:#13706A,color:#fff,stroke:#22C3B0
```

Green = added on 2026-12-14, initial setup on 2026-12-22,
copy, groups and standstill protection on 2026-12-24, dosing times on 2026-12-30,
ramp-in on 2026-12-31.

## Differences

| | 4.3B | E32R40T |
|---|---|---|
| Help | "?" top right on every page | button under Options |
| Further light programmes | buttons directly on the light page | Light > "More" (7 tiles) |
| Ramp-in | Button on the dosing page | Channel menu |
| Holiday | Options > Holiday | Light > More > Holiday |
| Fertiliser database | own page in the wizard | selection in the wizard |
| Net water volume | own page | Options > Aquarium with confirmation |
| Start initial setup | Options > Devices and radio | Options > Help |
