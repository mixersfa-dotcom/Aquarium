[Deutsch](anleitung.md) | **English**

# User guide aquarium controller

This guide opens via the QR code on the display's help page
(question mark at the top right). It describes how to operate the touch display
Waveshare 4.3B and what the three devices do. The display itself is labelled in German;
the German button names are given in quotation marks where it helps.

> **Previous display (E32R40T, 4"):** same functions, different location:
> help under **Options → Help**, water type under **Options → Aquarium**, daylight and moonlight as tabs
> **"Sonne"** (sun) and **"Mond"** (moon) on the light page, thunderstorm and acclimatisation under the tab **"Mehr"** (more),
> settings with plus/minus instead of sliders.

## The devices

| Device | Task |
|---|---|
| Touch display | display and operation, emergency-stop button, weather location |
| Dosing pump | 4 fertiliser channels, daily amount distributed over several doses |
| Light controller | 11 channels of LED strips, daily curve, weather, moonlight |

The devices communicate directly by radio (ESP-NOW), without a router. If the radio is
too weak, for example from the living room to the shed, the data also goes over
Wi-Fi. All devices must be on the same network for this (not the guest network). Each device
keeps working on its own if Wi-Fi, Home Assistant or another device
fails.

## Initial setup

A new display starts with the initial setup when switched on for the first time.
Seven steps, each can be skipped with "Weiter" (next):

1. **Wi-Fi**: "WLAN suchen" (search Wi-Fi), tap the network, enter the password (special characters on the
   4.3B with "1#", on the E32R40T with "#+="). The display then restarts and
   continues here. If it does not work, the previous Wi-Fi applies again. This
   applies **only to the display**: pump and light controller have their own
   credentials and must be on the same Wi-Fi, otherwise the radio link drops.
   After uploading a changed firmware the credentials from
   `secrets.yaml` apply again.
2. **Weather location**
3. **Aquarium**: freshwater or saltwater, net water volume
4. Name the **dosing channels** (leave unused ones empty)
5. Name the **light channels**
6. **Light-on** and light-off
7. **Calibrate** the dosing channels in use

The setup does not activate any channel and does not set a daily amount. A
channel only doses once it is calibrated, set up and activated.

"Später" (later) leaves the setup; it then no longer starts by itself.
To start it again: on the 4.3B **Options → Devices and radio → Initial setup**, on the
E32R40T **Options → Help → Initial setup**. On an already
set-up display (name or weather location set) it does not start by
itself.

## General operation

- At the bottom four buttons switch between Start, Dosing, Light and Options.
- On every sub-page the button for leaving is **at the bottom left**
  ("Zurück"/back or "Abbrechen"/cancel), the button for confirming **at the bottom right**
  ("Weiter"/next, "Übernehmen"/apply). In the setup wizard "Schritt
  zurück" (step back, centre) goes back one step without cancelling.
- Only the emergency stop is red.

## Start page

- **Time and date**, below them the configured weather location.
- **Emergency stop** (large red button).
- **Dosing today**: one ring per channel. Green with tick = daily amount
  reached, orange with warning sign and "über Grenze" (over limit) = calculated amount is
  above the upper limit. Switched-off channels appear grey with "aus" (off).
  Tapping a ring opens the channel menu of this channel directly.
- **Light**: current brightness, weather and the daily curve with the
  current time. Tapping opens the light page.
- On the E32R40T the tile "Dosierpumpe" opens the dosing page and
  the tile "Licht" the light page.
- In the app (phone and Windows) rings and light card work as on the
  4.3B.
- **Moon phase**: moon symbol with phase and illuminated fraction (e.g.
  "waning moon, 56 %"). The display calculates it itself from the date,
  so it also appears without a connection to the light controller. On the
  E32R40T it is below the date.
- **Header**: dots for pump, light and Wi-Fi. Green = connected,
  grey = no connection, red = emergency stop active.

## Emergency stop

- **Trigger**: tap the button. It turns **orange** ("gesendet"/sent) until the
  pump confirms, then **yellow** ("Not-Aus aktiv"/emergency stop active). All pumps stop.
- **Release**: tap the yellow button and confirm "Freigeben" (release). The
  release button is deliberately located elsewhere than the emergency-stop button.
- The emergency-stop button on the pump itself always remains effective. As long as it
  is pressed, the emergency stop cannot be released.
- Doses that were due during the emergency stop are added to the last dose of the
  day, provided the emergency stop has been released by then.

## Dosing

Each channel card has its fixed colour: channel 1 light blue, 2 violet,
3 turquoise, 4 pink. Deactivated channels appear faded.

**Dosing times of all channels** ("Dosierzeiten aller Kanäle"; 4.3B: button below the
cards, E32: "Zeiten" in the header, app: below the cards): shows today's doses of each
channel with their time. Filled dot = past (done or missed), empty dot = still to come.
On the right it says whether the channel doses at the same time as another one or by how
many minutes it is offset.

- **Time offset** ("Zeitversatz", off or 1 to 30 minutes): if a dose coincides with one
  of a channel before it, the later channel moves back by that many minutes, a third
  identical channel by twice as much. The display shows the new times first, they are only
  sent with "Übernehmen" (apply). Amounts and upper limits stay the same.
- Channels "before lights-on" are never moved. If the last dose would be after 23:45, the
  times of the channel stay as they are.
- "Set up dosing" still shows the times you set, without the offset.

Tapping a channel card opens the menu:

1. **Set up dosing**, depending on the water type (see Options):
   - **Freshwater**: net water volume (pre-filled, applies to all channels),
     recommendation from the fertiliser bottle
     (ml per **1 l**, per **own volume** like 33 l or per **100 l**),
     number of doses per day, time window. At the end the display shows
     the daily amount. If it is above the upper limit, it asks explicitly
     ("Ja, anheben"/yes, raise).
   - **Fertiliser from list** (freshwater, first step): for known fertilisers
     (e.g. Aqua Rebell Makro Basic NPK, Mikro Basic Eisen, MasterLine
     Carbo) the display enters the manufacturer's recommendation, plus
     reference volume, name of the solution and for Carbo "10 min before light-on".
     These are only suggestions: compare the values with the label, confirm every number
     in the wizard. The upper limit always applies.
   - **Saltwater**: daily amount directly in ml, doses per day, time window.
     The upper limit is automatically set to the daily amount. Therefore
     the summary asks: "Ist die Menge richtig?" (is the amount correct?)
   - **Time window**: first and last dose in 30-minute steps; the
     doses are distributed evenly in between. With one dose there is
     only one time.
   - **Before light-on** (only with 1 dose per day): instead of the time select the
     button "vor Licht-an" and set the minutes (5 to 240,
     default 10). The whole daily amount then comes every day that many minutes
     before the start of sunrise, e.g. for MasterLine Carbo. The
     time automatically follows the light controller. If the pump does not yet know the
     light-on time, it does not dose this channel and shows
     "Licht-an unbekannt" (light-on unknown).
   - **Change bottle, prime** (channel menu): set the fill volume of the new
     bottle with −100/−10/+10/+100 and tap "Neue Flasche eingesetzt" (new bottle inserted).
     Then "Ansaugen" (prime): the pump runs fast until you
     tap "Stopp" as soon as fertiliser arrives at the outlet, at the latest after the
     set time (default 60 s, in Home Assistant "Ansaugen höchstens").
     The pumped amount does not count towards the daily amount but is deducted from the
     remaining amount. At the top it shows how long the bottle will last. If it is
     less than 10 days, the text appears orange. At the top right it shows on
     which day the bottle was inserted ("Angebrochen am …", for
     display only).
   - **Empty the tube** (same page, button "Entleeren"): the pump runs fast
     backwards and pushes the fertiliser from the tube back into the bottle
     until you tap "Stopp", at the latest after the same time as for priming.
     Before that the display asks whether the **tube end hangs above the
     water**: in the water, aquarium water would be drawn into the bottle.
     The channel is **switched off**, because the empty tube only contains
     air. Before dosing again, prime and activate the channel again.
     Daily amount and remaining amount do not change. The emergency stop also
     stops the emptying. Home Assistant has two buttons per channel for this,
     without the question.
   - **Calibrate** (channel menu > "Geschwindigkeit, kalibrieren"):
     place a measuring cup under the outlet, tap "Kalibrierlauf starten (10 ml)"
     (start calibration run). After the run read the amount in the cup, set it with −1/−0.1/+0.1/+1
     and tap "Übernehmen" (apply). The value applies to the currently
     selected speed. The very first time often noticeably
     less than 10 ml comes out; then simply calibrate a second time.
   - **Speed** (on the same page): each tap switches
     between slow (7.5 rpm), medium (18.75 rpm) and fast
     (37.5 rpm). Applies to doses, filling and calibration run. Each
     speed has its own calibration. If you switch to an
     already calibrated speed, its stored value applies.
     If it is not yet calibrated, "(nicht kalibriert)" is shown and
     the channel doses no doses until you have calibrated it at this
     speed.
   - **Direction of rotation** ("Drehrichtung", on the same page, in the app in
     the channel menu): "normal" or "umgekehrt" (reversed), changed only after a
     confirmation and only while no pump is running. Applies to doses, filling,
     priming, calibration and emptying. Amounts, times and calibration stay.
     **In the wrong direction the pump draws aquarium water into the bottle**,
     and the dose still counts as dosed. So prime briefly afterwards and check
     the direction. In Home Assistant: "Kanal … Richtung umkehren" (without
     confirmation).
2. **Change upper limit**: highest daily amount of the channel. Every change must
   be confirmed.
3. **Deactivate / activate channel**: deactivating takes effect immediately,
   activating only after a confirmation.
4. **Rename solution**: name of the fertiliser (e.g. "Eisen"/iron).
5. **Standstill protection**: for channels that run rarely. Off by default. If the
   channel stands still for as many days as set (default 7, 1 to 60), the
   rollers slowly turn back a little and then forward by the same amount
   (1/12 revolution, about 0.3 ml). This helps against the tube sticking,
   but not against permanent deformation: for long pauses open the
   pump head.
   - Before switching on, the display asks whether the **tube end hangs above the
     water**. In the water, turning back would suck in aquarium water.
   - Also works on deactivated channels. Daily amount and remaining amount
     do not change. Every dose, every filling, priming and emptying restarts the
     standstill time.
   - It only runs with a valid time, not during an emergency stop, not in the
     first 10 minutes after switching on and not shortly before a dose.
   - "Unterbrochen" (interrupted, emergency stop or power failure in the middle): nothing is
     made up. The next dose may be about 0.3 ml too small, never too
     large. The notice disappears as soon as the channel pumps again.

The pump only doses with a valid time (NTP or clock module). The
daily amount is never exceeded.

## Light

- The list shows all 11 channels: name and bar in the channel colour,
  on the right "now / maximum". "= K7" means: coupled to channel 7.
  "· Mond" marks the moon channel.
- **Tap a channel**: set maximum (brightness on a full day without clouds),
  colour and name. "Übernehmen" sends the maximum to the
  light controller.
- **Colour "automatisch"** (automatic): the colour is recognised from the name, e.g. "Blau" (blue).
- **Weather**: clouds at the weather location dim all channels equally; the
  colour ratio stays. How strongly is set under "Tageslicht" (daylight). Without
  weather data the fixed daily curve runs.
- **Different time zone**: if the weather location is in a different time zone, the
  same clock time applies: at 10:00 here the weather from 10:00 there is used;
  with a time shift of +3:00 h the weather from 07:00 there.
  Dosing "before light-on" follows the shifted light-on time.
  The light controller fetches the values every 15 minutes.

### Daylight

On the display: tap **"Tageslicht"** at the top of the light page, set the values
and send them to the light controller with "Übernehmen". The same
settings exist in the app (Light → card "Tageslicht") and in Home
Assistant. At the top it shows what currently applies, e.g. "Jetzt: Sonne am Wetterort,
08:42 bis 21:00" (now: sun at the weather location, 08:42 to 21:00).

| Setting | Meaning |
|---|---|
| Daily curve | **Fixed times** or **as at the weather location**: sunrise and sunset of the weather location, at the same clock time here plus time shift |
| Time shift | only with "as at the weather location": the whole day of the weather location (sun and weather) comes this much later (+) or earlier (−); day length and weather course stay. Default +3:00 h: sunrise 05:42 in Manaus = light-on 08:42 here, sunset 18:00 = light-off 21:00. 15-minute steps, −12 to +12 h |
| Light-on / light-off (fixed) | start of sunrise and end of sunset, in 30-minute steps. Greyed out with "as at the weather location": they then only apply when there is no weather data |
| Duration sunrise and sunset | this is how long brightening and darkening take |
| Clouds dim by up to | this much darker at full cloud cover (default 60 %: 40 % remain, 70 % at half cloud cover) |

### Moonlight

On the display: tap **"Mondlicht"** at the top of the light page, set the values
and send them to the light controller with "Übernehmen". The same
settings exist in Home Assistant (light controller):

| Setting | Meaning |
|---|---|
| Moon channel | which channel lights as the moon at night |
| Moonlight | off, by moon phase or fixed intensity |
| Moonlight at full moon | brightness at full moon (mode "by moon phase"), dark at new moon |
| Moonlight fixed intensity | equally bright every night (mode "fixed intensity") |
| Moon channel also in the daily curve | on: the channel runs normally during the day; off: only at night as the moon |

The moon phase is calculated from the date and is the same everywhere on Earth.
In the mode "by moon phase" clouds at the weather location also dim the
moonlight.

### Thunderstorm

On the display: tap **"Gewitter"** at the top of the light page. Off by default.
If the simulation is on and there is a thunderstorm at the weather location (at the same clock time,
time shift included), the light becomes additionally darker and the
selected channels flash briefly at random intervals (1 to 3 pulses).
Lightning only occurs during full day, not at night and not during sunrise and
sunset. **"Vorführen (60 s)"** (demonstrate) applies the values and shows lightning for one minute,
independent of the weather. Bright flashes can startle fish:
better set them carefully.

| Setting | Meaning |
|---|---|
| Thunderstorm simulation | on/off (default: off) |
| Additionally darker | is added to the cloud dimming (default 20 %) |
| Lightning intensity | brightness of a flash, relative to the channel maximum (default 60 %) |
| Flashes per hour | at most this many (default 20) |
| Lightning channels | which channels flash (default: all; coupled channels flash along) |

### Acclimatisation

For a new tank, new plants or a new fixture. On the display: tap
**"Eingewöhnung"** at the top of the light page, set the values and
**"Starten"**. The light starts at the start brightness and gets
evenly brighter every day until 100 % is reached again after the duration. Then
the programme ends by itself (push notification "Eingewöhnung abgeschlossen").
Channel ratios, clouds and moonlight are kept. At the top it shows e.g.
"Läuft: Tag 9 von 28, heute 64 % Helligkeit" (running: day 9 of 28, today 64 % brightness). "Programm beenden" cancels.

| Setting | Meaning |
|---|---|
| Start brightness | brightness on the first day (default 50 %) |
| Duration | days until 100 % (default 28) |
| Initial lighting | "normal" = light-on and light-off stay; otherwise the day is this long at the beginning and gets longer every day. It is shortened around midday: light-on comes later, the dose "before light-on" follows automatically. |

A restart or power failure does not reset the programme; it continues counting in
calendar days.

### Light profile

Three profiles, each stores the maxima of all 11 channels (e.g. "Normal",
"Algen"/algae, "Fotos"/photos). On the 4.3B on the light page **"Profil"**, on the 4.0" display
under **Licht > Mehr > Lichtprofil**, in the app the card "Lichtprofil".
Tapping loads the profile immediately. Changing a maximum afterwards changes the
active profile. The light controller stores the active profile in flash.

### Copy channel

Tap a channel, then **"Kopieren auf"** (copy to). Tap the target channels and set the factor
(5 to 200 %, default 100 %): new maximum = maximum of the source ×
factor. Each tile shows "old > new". More than 100 % is not possible; then
"auf 100 % begrenzt" (limited to 100 %) is shown. All channels follow the same daily curve, therefore
light-on and all times stay the same. Coupled channels ("folgt K3") are
locked. Only "Übernehmen" sends, and all channels together: if something is lost
over the radio, everything stays as it was until the values are complete.

### Groups

Up to four groups to make several channels brighter or darker together.
On the 4.3B on the light page **"Gruppen"**, on the 4.0" display under
**Licht > Mehr > Gruppen** (bottom right in the tiles: next group).
Tap channels, set brightness, "Übernehmen". The brightness applies to
the brightest channel; the others follow in the same ratio, even after
0 %. A channel belongs to at most one group. Groups and names are stored in the
display; the values go into the active light profile.

### Colour temperature

One slider for the colour temperature (4000–10000 K) and one for the
brightness. From these the maxima of the white and blue channels are calculated:
lower = more warm white, higher = more blue. Which channel is what comes
from the **channel colour** (warm white approx. 3000 K, white 6500 K, cyan 10000 K,
blue 15000 K, royal blue 20000 K, violet 25000 K, amber 2200 K). Red, green,
pink and channels without colour stay as they are. Before applying the
page shows the new values. The values go into the active light profile.

### History 24 h

Curve of the last 24 hours, one point every 5 minutes. Switch
(tap or buttons) between **daylight** (daily curve × weather) and
**light power** in watts with the consumption in kWh. Power is only available
with the current measurement (INA226 per channel). The water temperature will be added
once a sensor is installed. The history is kept in the display's memory
and starts from the beginning after a restart.

### LED fault

With the current measurement the light controller reports **"LED-Kanal 3 defekt"**
(LED channel 3 defective: should be lit but draws hardly any current) or **"Kanal 3 geht nicht aus"**
(channel 3 does not switch off: should be off, current flows: check the MOSFET). The message appears at the top of
the light page (orange, with warning sign), comes as push and in Home
Assistant. After replacing a strip press "Ströme neu
einlernen" (re-learn currents) in Home Assistant.

## Holiday

On the 4.3B under **Options > Holiday ("Urlaub")**, on the 4.0" display under **Licht > Mehr >
Urlaub**, in the app under Options. Settings:

| Setting | Meaning |
|---|---|
| Duration | days from today; the last holiday day is shown below |
| Dosing | share of the daily amount (default 50 %). 0 % = no doses |
| Light | brightness (default 70 %). Only darker, the times stay |

The page checks whether the remaining amounts of the bottles last until the end
("Reicht nicht: K2 …" (not enough) in orange). **"Starten"** sends to pump and light.
After the last holiday day everything returns by itself (push notification).
"Beenden" stops immediately. The **upper limit stays**; it is never
raised. On the dosing page each channel shows "Urlaub 50 %".

## Options

- **Aquarium**: water type **freshwater** ("Süßwasser") or **saltwater** ("Seewasser"). It determines
  how "set up dosing" asks (see above).
- **Net water volume** (freshwater only, applies to **all channels**): on the
  4.3B the button "Wasser … l", on the 4.0" display −10/−1/+1/+10 and
  "Übernehmen", in the app "Wassermenge ändern". Beforehand a
  confirmation shows what changes per channel ("K1 Eisen: 2,00 auf 2,40 ml").
  Only channels set up by water volume are affected; their
  daily amount changes in the same ratio. The **upper limit is never
  raised**: if the new daily amount would be above it, the old one stays ("über
  Grenze, bleibt …"). The pump stores the value; display, app and
  Home Assistant show the same.
- **Weather location**: tap "Ändern" (change), enter a place (e.g. "Recife"). The
  display searches for the place and shows "gefunden" (found) with country. Then the
  light controller fetches the weather there.
- **Screen off after**: time without touch until the screen turns off
  ("nie"/never possible). "Jetzt aus" switches off immediately.
- **Devices and radio**: MAC addresses and connection of pump and
  light controller, for rebuilding and troubleshooting. Plus the signal strength.

### Signal strength

Two values, shown separately (app: Options → Signalstärke):

- **Wi-Fi** (on the 4.3B and in the app a fan): connection of the device to the router.
- **Radio** (bars): direct connection between the devices. Dosing commands
  and the emergency stop from the display run over it as long as the radio is good.

If the radio to a device is weak or gone, the same encrypted packets also go over
Wi-Fi. It only switches back once the radio has been good for one minute.
Emergency stop and release always go over both paths at once. "Geräte und Funk"
shows the path after the name: "(Funk)" (radio) or "(WLAN)" (Wi-Fi).

| Display | Value | Colour |
|---|---|---|
| very good | −60 dBm or better | green |
| good | −61 to −75 dBm | yellow |
| weak | below −75 dBm | orange |
| no data | nothing received for 60 s | grey |

"Pumpe" and "Licht" on the start page show the path the data currently takes:
bars = radio as received by the display, fan = Wi-Fi of the device (always bars on
the E32R40T). With "schwach" (weak) check the antenna first; for Wi-Fi a repeater helps.

## Ramp-in (dosing)

If the daily amount is increased significantly (from +20 %), it does not rise immediately
but over 7 days in equal steps. Example: from 1 to 2 ml →
day 1 1.14 ml, day 2 1.29 ml … day 7 2.00 ml. On the display the channel shows
"Einschleichen 3/7"; the amount valid today is the amount shown.
Reductions and small increases apply immediately.

Page "Einschleichen" (4.3B: dosing page > "Einschleichen", E32: tap a channel >
"Einschleichen", app: below the dosing cards):

- The state of each channel, e.g. "Tag 3 von 7: 6,4 von 15,0 ml" or "fertig, volle Menge"
  (done, full amount).
- **Neu starten** (restart, asks first): the channel begins with day 1 again today, i.e. with
  one seventh of the daily amount at 7 days. What was already dosed today counts: if it is
  more than the amount of day 1, nothing more comes today. The daily amount is never
  exceeded. Needs a valid time.
- **Dauer** (duration, 0 to 30 days) and **threshold** (5 to 100 %) apply to all channels, also
  to a ramp that is running. **Duration 0 = off: the full amount applies everywhere at once.**

The same is possible in Home Assistant ("Einschleichen über", "Einschleichen ab Erhöhung um",
"Kanal … Einschleichen neu starten", there without a question).

## Tube change

Page "Schlauchwechsel" (4.3B: dosing page > "Schlauchwechsel", E32: tap a channel >
"Schlauchwechsel", app: below the dosing cards):

- Each channel shows e.g. "vor 76 Tagen, noch 14 Tage" (76 days ago, 14 days left). After
  changing the tube tap **"Gewechselt"** (changed) and confirm, then the time starts again
  today. Best recalibrate afterwards. **"Datum unbekannt" (date unknown): no reminder for
  this channel** until you have tapped "Gewechselt" once.
- **Wechseln nach** (change after, 30 to 365 days, default 90) and **Vorher hinweisen**
  (remind before, 10 to 20 days, default 14) apply to all channels.

When it is time, the pump sends a push message and a reminder window opens on the start page
of the display. The emergency stop button stays free. "Später" (later) closes it until the
next day, "Anzeigen" (show) opens the page. It does not wake the screen. The app shows the
reminder at the top of its start page. A second message comes on the due day. Dosing
continues unchanged.

## Blockage detection (pump)

The driver measures the motor load (StallGuard). If a tube is
kinked or the pump head is blocked, the pump stops the channel,
switches it off and reports "Kanal 2 blockiert" (channel 2 blocked). After fixing the cause,
activate the channel again. **Off by default.** To set it up, read "Last (StallGuard)" in Home Assistant during a
normal run and set "Blockade-Schwelle" well
below it. At the slow speed no check is made.

## Backup (app)

In the app under Options > Sicherung (backup): **"Kopieren"** (copy) places the settings
as text on the clipboard (paste into a note or mail).
**"Einspielen"** (restore) writes back light, daylight, thunderstorm, names and weather location.
**No calibration values.** The dosing amounts are only included for reference
and are shown afterwards so that they can be re-entered in the wizard.
This way an old backup can never raise the upper limit.

## Push notifications (ntfy and Telegram)

Each device sends its notifications to the phone itself, even if the display
fails. For this install the app **ntfy** and subscribe to the topic that
is in `secrets.yaml` under `ntfy_thema` (anyone who knows the name can read along).
In addition the same notifications go to **Telegram** if `telegram_token` and
`telegram_chat` are entered (instructions in `secrets.example.yaml`). If
one service fails, the notification comes via the other. The bot only sends; it
cannot control anything.
There are notifications e.g. for emergency stop, driver fault, no valid time,
bottle almost empty, tube change due, no weather data, acclimatisation finished and when pump
or light controller can no longer be reached. Without Wi-Fi up to
10 notifications are queued. In Home Assistant: "Push-Meldungen" (on/off) and "Test-Push
senden". The pump only sends when no motor is running, the display
only when it has not been touched for 30 s.

## App (Android)

The app only talks to the display on the home network. On the first start
"Display einrichten" (set up display): "Suchen" (search) finds the display; otherwise enter the
address from the router. User and password are in
`secrets.yaml` (`web_benutzer`, `web_passwort`).

If the display later gets a different address or is replaced, the app
searches for it itself ("Display wird gesucht …") and remembers the new address.

- **Overview**: emergency stop (immediately), release emergency stop (with confirmation),
  connection of pump and light, dosing today, warnings.
- **Dosing**: set up a channel as on the display (freshwater or saltwater,
  depending on the water type on the display), upper limit, channel on/off. A higher
  upper limit is only possible after "Obergrenze anheben? … Ist die Menge
  richtig?" (raise upper limit? … is the amount correct?).
- **Light**: search weather location, maximum per channel, daylight (daily curve,
  fixed times, duration, cloud dimming), thunderstorm and acclimatisation. The curve
  on the start page shows the planned curve pale and the real
  curve in turquoise.
- **Back to start** (Options): without operation the app jumps to the start page after the
  set time (off, 10 s to 5 min, default 20 s).
  Sub-pages, confirmations and text fields stay open for at least 2 minutes.
  The setting only applies to the respective device (phone or PC).

The app cannot bypass any safety limit; the pump checks everything itself.

## Screen off

The first touch only wakes the screen and triggers nothing.
**Exception emergency stop**: a tap on the spot of the emergency-stop button triggers it
immediately, even in the dark.

The small display on the pump (OLED) turns on together with the screen and off 10 minutes
later to prevent burn-in. While the pump is running, and during an emergency stop, a driver
fault or a missing time, it stays on.

## Problems

| Display | Meaning, what to do |
|---|---|
| Pump "nicht verbunden" (not connected) | pump off or reachable neither by radio nor over Wi-Fi |
| Pump "keine Uhrzeit" (no time) | no Wi-Fi and no valid time in the clock module, no dosing |
| Pump "Treiberfehler" (driver fault) | motor driver does not respond, check the wiring |
| "Befehl nicht angekommen" (command did not arrive) | The pump has not confirmed the command after 10 s. Settings keep being sent, priming, emptying and calibration runs are not: please start them again. If the pump can hear the display, it restarts itself after about 2 minutes |
| Emergency-stop button "Taster an der Pumpe drücken!" (press the button on the pump) | The emergency stop from the display did not arrive: press the button on the pump immediately |
| Light "Standardverlauf" (default curve) | no weather data or no weather location |
| Weather location "nicht gefunden" (not found) | write it differently, e.g. without addition or in English |
