[Deutsch](ideen.md) | **English**

# Ideas list

Status: 2026-12-14. Merged with the ideas list from the chats in the
Claude project (last as of 14 Dec 2026), duplicates removed, checked against the code.
From now on this file is the only ideas list. New features
are discussed first (plan, okay, then build). The German version is authoritative.

## Status of the devices

| Device | Status |
|---|---|
| Dosing pump | Firmware finished and flashed, PCB (KiCad) finished, parts mostly ordered, hardware not yet assembled |
| Light controller | Firmware finished and flashed (11 channels, weather, moon, daylight), PCB finished, power stage not yet assembled |
| Display E32R40T (budget variant) | running; new housing with stylus holder designed (2026-12-07), not yet printed |
| Display 4.3B (premium variant) | Firmware compiled, device arrives this week; housing designed, desk stand printed, dovetail fits (2026-12-07) |
| App Lumidos | Android and Windows built and tested, both running (Android according to the user 2026-12-07) |

## Ideas: adopted, not yet built

Approved by the user ("adopt"); each is only implemented after plan and okay.

| Idea | Device | Note |
|---|---|---|
| Air-in-tube sensor | Pump | DFRobot SEN0370 for testing, plan B copper foil on touch pins. Open: test with water and fertiliser, 4 free inputs (possibly I²C expander). |
| Maximum run time per dosing operation per channel | Pump | Additional safety limit. Must be enough for the full daily amount (Carbo single dose). |
| Minimum time gap between channels | Pump | e.g. 15 min; the pump staggers doses due at the same time itself. Chat 10 Dec: additionally adjustable per channel pair (e.g. 30 min between NPK and iron, against precipitation). |
| Anti-drip reverse, adjustable and switchable | Pump | Briefly reverse after each dose, amount adjustable per channel and accounted for in the quantity calculation. |
| Manual extra dose | Display, app, pump | Choose an amount, counts against its own daily maximum per channel, deducted from the remaining amount. |
| Dosing plan by weekday | Pump, display, app | Per channel days without dose or with a different amount (e.g. water-change day, macro only Mon/Wed/Fri), display of the next dose. **Distinction:** weekly dosing is postponed; the chat suggestion of 14 Dec "weekly amount instead of daily amount" contradicts this; here it remains a daily dosing with exceptions. |
| Restart notification via ntfy | all | Reason (power failure, watchdog, brownout, update) with time. |
| Radio quality per device, own page on the display | Display (both) | RSSI and lost packets, ntfy on permanently poor connection. The failure notification after 5 min already exists. |
| Consumption overview per channel | App | ml per week/month. Range in days already exists (remaining amount). |
| Time-lapse preview of the light programme | Light, display | Only with "fixed times". Whole day of all 11 channels in approx. 60 s on the real light, then back. |
| CO2 night shut-off (**for later**) | Light | Solenoid valve via free output (GPIO 4/33; 13/14 now I²C of the current measurement), coupled to light on/off with lead time (e.g. 1 h before on, 1 h before off). Follows light profile, holiday and water-change mode, state on the display. |
| pH measurement with CO2 safety shut-off (adopted 13 Dec) | Light (or own device) | pH probe with amplifier (PH-4502C or DFRobot pH V2 via ADS1115), two-point calibration (pH 4/7) as a wizard, history, alarm via alarm limits. Below the safety limit the CO2 valve closes immediately. Requires the CO2 control. |
| Leak detector (adopted 13 Dec) | Pump, display | Under the cabinet and in a drip tray of the pump. When wet the pump stops all channels, full-screen warning on the display, ntfy with high priority. Open: sensor, pin (pump has few free). |

## Ideas: not yet decided

| Idea | Device | Note |
|---|---|---|
| Temperature sensor DS18B20 with alarm, plus 24 h history | Light | Alarm rule defined (1.5 °C). Pin free (GPIO 4/33; 13/14 now I²C of the current measurement, 4.7 kΩ). Open: setpoint, buy the sensor. |
| Water level sensor (evaporation) or auto top-off (ATO) | Light | Alarm rule defined (10 %/15 %). Chat 14 Dec: two floats (working and safety), pump from RO canister, maximum run time per top-off and day as hard limit, otherwise lock and ntfy; topped-up amount shown as evaporation on the display. |
| Over-temperature protection LED fixture and MOSFETs | Light | NTC or DS18B20 on the heatsink or MOSFETs; from e.g. 60 °C the light controller dims in steps, display indication, ntfy. |
| Feeding pause and maintenance/water-change mode | Display (both), app | **Merged** (pause dosing): feeding short, water change with work light and suppressed temperature/level alarms (e.g. 90 min), both end automatically. Remember date of last water change. Screen exists in the design. |
| Tube change additionally by run time | Pump | Reminder by days already exists; here additionally by revolutions/operating hours. |
| Operating lock with PIN | Display (both) | Display and feeding pause free; settings, calibration, water change and manual pump runs only with PIN, locks again after e.g. 2 min. Emergency stop always remains free. |
| Water test log | App (or display) | NO3, PO4, K, Fe, KH, GH with date, history as a chart next to the dosing amounts, reminder "test water". |
| Water change reminder | Display, app | Low priority, switchable, via ntfy. Fits the water-change mode. |
| Dosing log | Display or app | SD card unused for now. Open: flash or app, how long. |
| Warning sound | Display | Only the E32 has a speaker. Open: only E32 or external buzzer, night quiet time. |
| Catch-up rule after power failure per channel | Pump | **Contradicts the defined rule** (a missed dose goes into the last dose of the day). Only build if the rule is to be changed. Chat 10 Dec: catch-up window e.g. 2 h, ntfy message, Carbo never after light-on. |
| Time fallback from the display | Display, light | If NTP fails, the display distributes the time via ESP-NOW; devices show the time source. The pump already has its DS3231, the 4.3B has an on-board RTC PCF85063A, the E32 none. Mainly needed for the light controller. |
| Show date of last calibration | Pump, display | Remainder of the calibration wizard (the wizard itself is built). |
| Extend status traffic light via the RGB LED | Display E32 | Already exists (red = emergency stop, yellow = pump missing or reports a problem). Open: yellow also on pre-warning (fertiliser almost empty), blue on pause, dim at night. The 4.3B has no RGB LED. |
| Automatic feeder as its own module | new device | Stepper motor with screw or drum (3D print), via ESP-NOW from the display, triggers the feeding pause, less during holiday. |
| Flow pump control | Light | 12 V PWM pump on a free output, modes constant/pulse/random, weaker at night, off during feeding and water change. |
| Conductivity measurement (EC/TDS) | Light (or own device) | e.g. DFRobot Gravity TDS with temperature compensation (needs the temperature sensor); trend shows accumulation and due water change. |
| Display design "test screen" | Display | `doku/entwurf-testbildschirm/`, canvas https://claude.ai/artifact/3ZobhvufTMVD3rgDNEhaSv. Only a reference now. |

## Done (from both lists)

| Idea | built |
|---|---|
| Initial setup wizard on the display (Wi-Fi, location, aquarium, names, light-on, calibration; chat 22 Dec) | 2026-12-22, both displays, not yet flashed; Wi-Fi change on the device untested |
| Copy light channel (with factor) and light groups | 2026-12-24, 4.3B and light flashed, E32 not yet, untested on the device |
| Standstill protection for rarely used pump channels, checksum for all commands to the pump | 2026-12-24, flashed, untested on the pump |
| Backup/restore (app, clipboard, without calibration values; dosing amounts for reference only) | 2026-12-14 |
| Light profiles (3 sets of channel maxima, active profile in flash) | 2026-12-14 |
| Blockage detection via StallGuard (off by default, set the threshold on the real pump) | 2026-12-14, untested |
| LED failure detection via INA226 (own PCB with 11 × INA226, connector J5, power in W) | 2026-12-14, untested |
| 24 h history chart (daylight and power; temperature follows with the sensor) | 2026-12-14 |
| Ramp-in (from +20 % over 7 days, setting in Home Assistant) | 2026-12-14 |
| Colour temperature control (from the channel colours, red/green/pink stay) | 2026-12-14 |
| Holiday mode (light 70 %, dosing 50 %, only darker, remaining-amount check) | 2026-12-14 |
| Sunrise/sunset dimming | 2026-12-06 (daylight settings) |
| Thunderstorm simulation (only during a thunderstorm at the weather location, off by default) | 2026-12-07; chat suggestion 12 Dec "random evenings" covered by this |
| Light acclimatisation programme (brightness, optionally duration) | 2026-12-07 |
| Opening date per bottle (display only, without limit and notice) | 2026-12-07 |
| Seasonal light duration (also chat 12 Dec) | covered by "as at the weather location" (real sun times, time shift, Carbo follows) |
| Cloud dimming by weather (also chat 08 Dec) | 2026-12-04, fetched by the light controller itself, lower limit adjustable |
| Moonlight by moon phase (also chat 08 Dec) | 2026-12-01 |
| Remaining-amount counter with 10-day pre-warning | 2026-12-04 |
| Priming after bottle change | 2026-12-04 |
| Emptying the tube (backwards into the bottle) | 2026-12-30, untested on the pump |
| Fertiliser database | 2026-12-05 |
| Calibration wizard, per speed level (chat 08 Dec) | 2026-12-04 (without date of last calibration) |
| Tube change reminder by days (chat 11 Dec) | in the firmware; by run time/litres see above |
| RTC DS3231 on the pump | in the firmware |
| Single dose before light-on (Carbo) | 2026-12-04 |
| Device watchdog (chat 08/09 Dec) | ntfy after 5 min without radio, status on the display |
| Memory diagnostics | 2026-12-03 |
| App with web server (`digest`), ntfy push | 2026-12-05 |

## Postponed (only on request)

| Idea | Reason |
|---|---|
| Weekly dosing | Decision 2026-11-29 (weekday plan see above) |
| iPhone app | needs Mac/Xcode or cloud build and Apple account |
| MQTT | optional, only if needed |
| RS485 instead of ESP-NOW | only if ESP-NOW is unreliable, pins remain reserved |
| Hardware emergency stop via EN | PCB prepared (R13/JP10), not built for now |

## Rejected

| Idea | Date |
|---|---|
| Heater/fan control via relay | 2026-12-02 |
| HTTP between display and devices | 2026-12-03, ESP-NOW stays |
| Package `zentrale.yaml` as a whole | 2026-12-03, only memory diagnostics adopted |
| Light midday pause (siesta) | 2026-12-09 |
| Display sleep/night mode from light-off | 2026-12-09 |
| Daily status report via ntfy | 2026-12-09 |
| Firmware/protocol version matching | 2026-12-09 |

## Open tasks (to-do)

| ✓ | Task | Note |
|---|---|---|
| ☐ | Test 4.3B operation | flashed (last on 14 Dec via Wi-Fi), operation and new pages not yet tested on the device |
| ☐ | Check DS3231 on the pump | reports "Communication failed" (14 Dec), check wiring/address 0x68 |
| ☐ | Set StallGuard threshold | read "Load (StallGuard)" on the assembled pump, set "blockage threshold" below it |
| ☐ | Order and connect the current-measurement PCB | `pcb/strom/`, SMD assembled, parts in `doku/stueckliste-lichtplatine.md`, J1 1:1 to J5 |
| ☑ | Regenerate preview images | done 2026-12-22 (all pages of both displays) |
| ☐ | Test initial setup on the device | especially Wi-Fi search and change, then check radio to pump and light (emergency stop!) |
| ☐ | Check 4.3B housing on the real device | USB-C position, distance of the corner pillars, detent bumps |
| ☐ | Print E32 housing | 4 parts, test stylus in the holder (`KLEMM_SPIEL`) |
| ☐ | Buy parts | heat-set inserts M3x4x5, M3 × 8 socket head, wall plugs, foam rubber (BOM) |
| ☐ | Assemble the dosing pump | parts ordered; clarify upper limit channel 1/2 (50 ml for testing) before real operation |
| ☐ | Assemble the light controller power stage | MOSFET PCB, fuses, power supply |
| ☐ | Connect Home Assistant | not yet reachable for Claude |
