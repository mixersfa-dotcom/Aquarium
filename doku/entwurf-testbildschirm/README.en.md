[Deutsch](README.md) | **English**

# Design "test screen" (display interface)

Status: 2026-12-01. **Design only – do not implement yet.** None of this is built into
`touch-display.yaml`, `touch-display-43b.yaml` or the packages.
Transfer only after approval by the user.

Live preview (design canvas): https://claude.ai/artifact/3ZobhvufTMVD3rgDNEhaSv

## Screens

All in 480 × 320 format (landscape), designed for the previous display E32R40T.

| File | Screen | Content |
|---|---|---|
| `Main.dc.html` | Overview | Status, time, tiles temperature / light / fertiliser stock / water level, buttons feeding pause and moonlight |
| `Licht.dc.html` | Light | Daily curve (sunrise, day, sunset, moonlight), channels switchable individually, mode automatic / manual / off |
| `Fuetterung.dc.html` | Feeding pause active | Ring countdown, what is paused, "+ 5 minutes" and "End pause" |
| `Nacht.dc.html` | Night mode · moonlight | Almost black, large clock, moonlight status, next events, "Tap to wake" |
| `Alarm.dc.html` | Alarm | Amber instead of red, main alarm large (e.g. temperature), further notes as a line, "Sound off" and "Acknowledge" |
| `Dosierung.dc.html` | Dosing | Next dose, 4 channels with their own stock bar and switch, "Stock refilled" and "Dose now" |

`canvas.json` is the arrangement of the screens on the canvas.

## Style

Dark and muted (background `#0E1418`, cards `#161E23`), font Inter,
one accent colour turquoise `#5FC4B8`, warnings in amber `#E0A458`.
Buttons at least 44 px high.

## To clarify before implementation

- Serve both displays (requirement in `CLAUDE.md`): adapt the design to 800 × 480 for the 4.3B.
- Channel colours for dosing: all turquoise in the design; defined are channel 1 light blue, 2 violet, 3 turquoise, 4 pink.
- Enter channel names (fertiliser per channel); values in the design are placeholders.
- Switch the fertiliser tile of the overview to 4 channels (e.g. "4 channels · 1 almost empty").
- Temperature, water level, feeding pause and warning sound are still open in `doku/ideen.md`.
