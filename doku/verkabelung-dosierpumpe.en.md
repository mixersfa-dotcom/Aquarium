[Deutsch](verkabelung-dosierpumpe.md) | **English**

# Wiring dosing pump

Status: 2026-12-01 (electrical review incorporated). Pin assignment **confirmed by the user** on 2026-11-29. The pin assignment is also in CLAUDE.md.

## Components (proposal)

| Component | Proposal | Note |
|---|---|---|
| Controller | ESP32-WROOM-32U with external 2.4 GHz antenna | available; same pins as WROOM-32, connect the antenna before switching on |
| Motor drivers | 4 × BIGTREETECH TMC2209 V1.3 | available; UART, sense resistor 0.11 Ω. The supplied "protector" boards are not needed here. |
| Motors | 4 × NEMA 17 flat, 42 × 23 mm, 1.8°, 1.0 A, 3.6 Ω | confirmed |
| Pumps | 4 × peristaltic pump on the stepper motor | confirmed |
| Status display | OLED 0.96" SSD1306, 128×64, I2C | text: ml today, next dose, errors |
| Status LEDs | 4 × WS2812B (one per channel) | optional, state at a glance |
| Emergency-stop button | Mushroom button with **NC contact** | a broken wire also triggers the emergency stop |
| Clock module | RTC DS3231 with coin cell (I2C) | defined; time without Wi-Fi |
| Power supply | 12 V, min. 3 A | motor supply |
| Voltage converter | Step-down 12 V → 5 V, min. 1 A (e.g. LM2596/MP1584) | supplies the ESP32; set to **5.3 V**, then secure the trimmer with lacquer |
| Capacitors | 4 × 100 µF / 35 V electrolytic | one each directly at VM/GND of every driver |
| Capacitors | 1 × 470 µF / 25 V, 1 × 220 µF / 10 V, 1 × 100 nF | bulk capacitor at X1, electrolytic at J4 (LEDs), filter at the emergency-stop input |
| Diodes | SB560 (reverse polarity), 1N5822 (5 V to the ESP32), P6KE15A (overvoltage at X1) | see "Power supply" |
| Resistors | 2 × 1 kΩ, 2 × 10 kΩ, 1 × 330 Ω | see below |

## ESP32 pin assignment

Avoided: strapping pins (GPIO 0, 2, 5, 12, 15), flash pins (GPIO 6–11),
serial console (GPIO 1, 3). GPIO 34–39 are inputs only.

| Function | GPIO | Target |
|---|---|---|
| EN (all 4 drivers together) | 13 | EN on all TMC2209, + 10 kΩ pull-up to 3.3 V |
| Channel 1 STEP / DIR | 25 / 26 | TMC2209 #1 |
| Channel 2 STEP / DIR | 27 / 33 | TMC2209 #2 |
| Channel 3 STEP / DIR | 32 / 4 | TMC2209 #3 |
| Channel 4 STEP / DIR | 18 / 19 | TMC2209 #4 |
| TMC UART TX | 17 | via **1 kΩ** to the shared PDN_UART line |
| TMC UART RX | 16 | directly to the shared PDN_UART line |
| I2C SDA / SCL | 21 / 22 | OLED SSD1306 (address 0x3C) and RTC DS3231 (0x68) on the same bus |
| WS2812 data | 23 | via 330 Ω to DIN of the first LED |
| Emergency-stop button | 34 | NC to GND, + 10 kΩ pull-up to 3.3 V, 1 kΩ in series and 100 nF to GND (noise suppression) |
| Reserved for RS485 TX / RX | 14 / 35 | only if ESP-NOW is not reliable |
| Spare | 36, 39 | free (input only) |

Communication with display and light controller: ESP-NOW (radio, no cable).

Connection of clock module (J3) and OLED (J2) on the PCB:

![Connection clock module and OLED](bilder/anschluss-uhr-oled.png)

Note DS3231: many DS3231 modules have a charging circuit for a rechargeable cell
(LIR2032). With a normal CR2032 battery remove this charging circuit
(diode or resistor next to the battery holder), otherwise the battery can be
damaged. Supply the module with 3.3 V.

## TMC2209 in detail

Each driver:

| TMC2209 pin | Connection |
|---|---|
| VM | +12 V (100 µF electrolytic right next to it) |
| GND (motor side) | GND power supply |
| VIO | 3.3 V from the ESP32 |
| GND (logic side) | GND ESP32 |
| EN | GPIO 13 (shared) |
| STEP / DIR | see table above |
| PDN_UART | shared UART line of all 4 drivers |
| MS1 / MS2 | UART address, see below |
| A1/A2/B1/B2 | motor coils (check coil pairs with a multimeter) |

UART addresses via MS1/MS2 (VIO = 3.3 V):

| Driver | MS1 | MS2 | Address |
|---|---|---|---|
| Channel 1 | GND | GND | 0 |
| Channel 2 | VIO | GND | 1 |
| Channel 3 | GND | VIO | 2 |
| Channel 4 | VIO | VIO | 3 |

Via UART the firmware sets motor current, microsteps and the quiet
StealthChop mode and can read faults (over-temperature, short circuit).
The trimmer (Vref) on the module is then not decisive.

**Check:** some TMC2209 modules already have their own pull-down on EN.
The 10 kΩ pull-up would then only give half the voltage. With all four
modules plugged in, measure EN against GND: at least 3.0 V. If the value is
lower, replace the pull-up with **4.7 kΩ**.

**Vref fallback:** set the trimmer on each module to approx. 0.6 A. If
a driver resets during a run (e.g. voltage dip), the trimmer applies again until
the next UART configuration.

## Power supply

```
12 V power supply ──[F1 3 A slow]──[D1 SB560]──► X1 (470 µF + TVS P6KE15A)
   X1 ──┬──► VM of all 4 TMC2209 (100 µF electrolytic each)   wire 0.5 mm²
        └──► Step-down 12 V → 5.3 V ──[D2 1N5822]──► ESP32 "5V" and J4 (LEDs, 220 µF)
ESP32 3.3 V ──────► VIO of all TMC2209, OLED VCC, pull-ups
GND: power supply, step-down, ESP32, all drivers, OLED, LEDs common
```

- **D1 (reverse polarity protection):** if a power supply with wrong polarity is plugged in, the
  diode blocks. Otherwise all four drivers and the step-down would be destroyed immediately.
  Loss approx. 0.35 W at 0.7 A, approx. 11.5 V remain at VM.
- **F1:** panel fuse holder in the left housing wall; its two wires
  are soldered into the holes of F1 (as of 2026-12-22).
- **D2 (back-feed protection):** while flashing, USB is plugged in while the step-down
  runs. Without D2 both sources work against each other. Behind D2 there are approx.
  4.9 V, which is enough for ESP32 and LEDs.
- **12 V only as insulated wire:** no bare 12 V rail next to the
  logic pins. A solder bridge from 12 V to EN or 3.3 V would destroy the ESP32 and all
  drivers.
- **5 V and GND of the ESP32** as 0.5 mm² wire, not as thin wire
  (up to 0.75 A).
- **WS2812 data level:** the ESP32 delivers 3.3 V, the LEDs expect about
  3.4 V at 4.9 V. This usually works. If the LEDs flicker or the cable to the first
  LED is longer than approx. 30 cm, insert the level shifter 74AHCT125 (5 V supplied,
  between GPIO 23 and the 330 Ω resistor).

## Safety considerations in the wiring

- **EN with pull-up:** at start-up, on reset or crash all drivers are
  off. Only the firmware switches them on deliberately.
- **Emergency stop as NC:** pressed button *or* broken wire → input
  goes high → firmware immediately stops all channels and pulls EN high.
  In addition there is the emergency-stop switch as an entity in Home Assistant.
  **Open:** so far the button only acts via the firmware. An emergency stop that
  switches off the drivers even with hanging firmware needs a small
  change (NC in series with the EN line). The user's decision is pending.
- **Only one channel at a time:** the firmware doses the channels one after
  another. This keeps the current demand low and avoids mix-ups.
- **Never plug or unplug motors under power.** That destroys the
  TMC2209.

## Touch display

The touch display (E32R40T) needs no cable to the dosing pump. It is
only supplied with 5 V via USB-C (power supply min. 1 A) and talks to the
other devices via Wi-Fi.

## Motor current (proposal)

Motor: 1.0 A rated current, 3.6 Ω, 200 steps/revolution.

| Setting | Value | Reason |
|---|---|---|
| Run current (TMC2209 RMS) | 0.6 A | approx. 60 % of rated current. For a peristaltic pump at low speed the torque is sufficient, motor and driver stay cool. Increase if steps are lost, **never above 1.0 A**. Set via UART through the entity "Motorstrom" (0.2–0.9 A). With vsense=1 and 0.11 Ω the driver cannot exceed approx. 0.98 A anyway. The trimmer (Vref) has no effect in UART mode. |
| Hold current | 0 A (driver off) | EN is switched off between doses. The rollers clamp the tube anyway, the motor does not need to hold anything. |
| Microsteps | 16 (3200 steps/revolution), interpolated internally to 256 | quiet and smooth |
| Mode | StealthChop | quiet |

Current demand: since only one motor runs at a time, the motor side needs
well below 1 A from the 12 V power supply. A 12 V power supply with 2 A is enough, 3 A is reserve.
At 0.6 A the TMC2209 needs no large heatsink; a small stick-on one
does no harm.

> **Routed PCB:** there is now a finished PCB for the pump
> (KiCad, THT and SMD) in [`pcb/`](../pcb/README.en.md). The perfboard layout
> below remains as an alternative for self-build. On the PCB the ESP32 plugs in
> directly, the step-down is a module (THT) or a TPS54202 (SMD).
> Deviation: motor connector pin 1–4 = OB2, OB1, OA1, OA2 (coil pairs 1–2 and 3–4).

## Schematic

Generated by `schaltplan_pumpe_erzeugen.py`. Identical net names (flags) are
connected to each other.

![Schematic dosing pump](schaltplan-dosierpumpe.svg)

## Perfboard layout

Euro board 160 × 100 mm (63 × 39 holes), view from above. Generated by
`lochraster_pumpe_erzeugen.py`.

![Perfboard layout dosing pump](lochraster-dosierpumpe.svg)

**Construction principle:**
- Bare bridges on the bottom side only for: +12 V at the input (columns 0–4),
  GND rail (row 11), motor coils, electrolytics. **From the input, +12 V runs as
  insulated 0.5 mm² wire** to VM of each driver and to the step-down.
- Three bare bus bars for the logic: **EN** (row 12), **UART**
  (row 13), **3.3 V** (row 14), each columns 22–60.
- All signals as **insulated wires** (e.g. enamelled or
  wire-wrap wire). They may cross. STEP/DIR run in their own
  lanes (rows 15–19 and 36–38).
- ESP32 DevKitC V4 sits bottom left in two socket strips 1 × 19
  (10 holes apart), **USB towards the board edge**, so that you can flash
  without removing anything. Wires may run underneath the ESP32.

| Part | Position (column, row) |
|---|---|
| X1 supply 12 V | left edge, (0,1) +12 V, (0,3) GND |
| Input | bulk capacitor 470 µF (2/1 plus, 2/3 minus), TVS P6KE15A (4/1 cathode, 4/3 anode) |
| Step-down 12 → 5 V | columns 2–6, rows 5–9 (IN+ 2/5, IN− 2/9, OUT+ 6/5, OUT− 6/9), module on wire legs, position schematic |
| D2 1N5822 | row 5, column 6 (anode, OUT+) to 10 (cathode, ring) |
| Electrolytic 220 µF at J4 | plus 41/26, minus 43/26 |
| 1 kΩ + 100 nF emergency stop | 1 kΩ row 24, columns 55–59; 100 nF column 55, rows 24–26 |
| TMC 1–4 | left strip columns 24/34/44/54, right strip +5, rows 2–9 |
| Electrolytic per driver | column +6, row 2 (plus) and 3 (minus) |
| Motor connectors M1–M4 | JST-XH 4-pin, column +7, rows 4–7 |
| ESP32 | top strip row 23, bottom row 33, columns 2–20 |
| J2 OLED, J3 RTC | row 27, columns 30–33 and 35–38 (GND, VCC, SCL, SDA) |
| J4 LEDs | row 27, columns 41–43 (5 V, DIN, GND) |
| J5 emergency stop | column 62, row 24 (SIG) and 25 (GND) |
| J6 RS485 (spare) | column 62, rows 27–29 (TX 14, RX 35, GND) |
| 10 kΩ EN pull-up | standing between EN and 3.3 V rail (column 60) |
| 10 kΩ emergency-stop pull-up | column 60, rows 16–20 |
| 1 kΩ UART TX | row 35, columns 22–26 |
| 330 Ω WS2812 | row 31, columns 22–26 |

**Wire list (insulated wires):**

| From | To | Purpose |
|---|---|---|
| ESP32 GPIO 25 / 26 | TMC 1 STEP / DIR | channel 1 |
| ESP32 GPIO 27 / 33 | TMC 2 STEP / DIR | channel 2 |
| ESP32 GPIO 32 / 4 | TMC 3 STEP / DIR | channel 3 |
| ESP32 GPIO 18 / 19 | TMC 4 STEP / DIR | channel 4 |
| ESP32 GPIO 13 | EN rail | drivers on/off |
| ESP32 GPIO 17 (TX) | 1 kΩ → UART rail | UART transmit |
| ESP32 GPIO 16 (RX) | UART side of the 1 kΩ | UART receive |
| ESP32 3V3 | 3.3 V rail | logic supply |
| X1 +12 V (3/1) | VM of TMC 1–4 (wire 0.5 mm², chain along the top edge) | motor supply |
| X1 +12 V (1/1) | step-down IN+ (wire 0.5 mm²) | 5 V supply |
| ESP32 5V | cathode D2 and J4 5 V (wire 0.5 mm²) | 5 V supply |
| ESP32 GND | connector GND (row 28), wire 0.5 mm² | ground |
| Connector GND | main GND (row 11), wire 0.5 mm² | ground |
| each driver EN / UART / VIO | EN / UART / 3.3 V rail | driver logic |
| each driver MS1 / MS2 | GND or 3.3 V according to the address table | UART address |
| ESP32 GPIO 21 / 22 | J2 and J3 SDA / SCL | I2C |
| J2 / J3 VCC | 3.3 V rail | OLED, RTC |
| ESP32 GPIO 23 | 330 Ω → J4 DIN | WS2812 |
| ESP32 GPIO 34 | 1 kΩ → J5 SIG (with 10 kΩ to 3.3 V, 100 nF to GND) | emergency stop |
| ESP32 GPIO 14 / 35 | J6 TX / RX | RS485 spare, only if needed |

**Soldering order:**
1. Lay the bare rails (+12 V, GND, EN, UART, 3.3 V) and the motor bridges.
2. Solder in socket strips (drivers 2 × 1×8, ESP32 2 × 1×19), electrolytics, connectors,
   resistors. **Observe electrolytic polarity.**
3. Run the insulated wires according to the wire list.
4. Without modules plugged in: check continuity. **No** continuity between any
   two of +12 V, GND, EN, UART and 3.3 V (measure all pairs). Then apply 12 V,
   set the step-down to 5.3 V (approx. 4.9 V behind D2) and secure the trimmer
   with lacquer.
5. Only then plug in the ESP32 and drivers. Measure EN (at least 3.0 V, otherwise
   4.7 kΩ as pull-up). Never plug in motors under power.

## Open points

- Hardware emergency stop (NC in series with the EN line): **not built for now** (user, 2026-12-01).
  The emergency stop acts via the firmware. The PCB is prepared (J7, R13). Retrofit with a
  button with 2 NC contacts, then no firmware change is needed.
- Whether the DevKitC from the 3-pack already has a diode between USB and 5V
  is unknown. D2 is therefore always fitted.

- On the BTT TMC2209 V1.3 check before soldering whether the EN pin has its own
  pull-down (see note above) and whether the UART pin (PDN_UART) is directly
  on the pin header or must be enabled via a solder bridge
  (BTT schematic/product page).
