[Deutsch](README.md) | **English**

# Alternative pump housing "Pumpengehäuse neu"

Smooth housing for the dosing pump with removable magnetic covers, approved on
2026-12-29. It is an **alternative** to the `pumpe2` housing (see the
[parts list](../../doku/stueckliste.en.md)). PCB, pumps and electronics are the
same. **Not printed yet**, make a test print first.

![Colour variants](bilder/farbvarianten.png)
![Assembly](bilder/aufbau.png)
![Left cover removed](bilder/haube-abgenommen.png)
![Desk stand](bilder/tischstaender.png)
![Underside](bilder/unterseite.png)

- Outer dimensions 352 × 110 × 158 mm (W × D × H), split in the middle; every
  part fits a 256 × 256 × 256 mm printer.
- Two covers (2 pumps each) are held by magnets and pull off to the front for
  changing tubes. Round windows show the pump rotors.
- One light strip per channel, the LED shines through 0.4 mm of plastic.
  **Print the covers in a light colour for this reason.**
- OLED on the left in a light frame, emergency stop on the right.
- DC socket and fuse holder at the bottom left, with a drip groove. Antenna inside.
- Wall bracket and height-adjustable desk stand with a looser dovetail mount
  (0.3 instead of 0.1 mm play per flank). Both also fit the `pumpe2` housing.

## Colours

| Variant | light: covers, middle part, rear part, bases, OLED frame, holders | dark: control strip, front plate |
|---|---|---|
| 1 | light grey | anthracite |
| 2 | white | petrol |
| 3 | cream | olive green |

Material: PETG or ASA.

## Printed parts (`stl/`)

| File | Print orientation |
|---|---|
| `pumpe-neu-haube-links.stl`, `-rechts.stl` (covers) | front on the bed |
| `pumpe-neu-bedienleiste-links.stl`, `-rechts.stl` (control strip) | front on the bed |
| `pumpe-neu-frontplatte-links.stl`, `-rechts.stl` (front plate) | front on the bed |
| `pumpe-neu-oled-rahmen.stl` (OLED frame) | front on the bed |
| `pumpe-neu-mittelteil-links.stl`, `-rechts.stl` (middle part) | front edge on the bed |
| `pumpe-neu-rueckteil-links.stl`, `-rechts.stl` (rear part) | rear wall on the bed |
| `pumpe-neu-sockel-links.stl`, `-rechts.stl` (bases) | groove facing up |
| `pumpe-neu-wandhalter.stl` (wall bracket) | rear on the bed |
| `pumpe-neu-tischstaender-unterteil.stl` (desk stand, lower part) | foot on the bed |
| `pumpe-neu-tischstaender-schiebeteil.stl` (desk stand, slider) | rear on the bed |

## Screws and magnets

| Qty | Part | Purpose |
|---|---|---|
| 16 | magnet Ø 8 × 3 mm | 8 in the covers, 8 in the front plate, glued in |
| 32 | heat-set insert M3 × 4 × 5 | 8 corner columns, 8 front plate, 8 control strip, 8 bases |
| 24 | screw M3 × 10 | 8 rear part from behind, 16 front plate and control strip from inside |
| 8 | screw M3 × 8 | bases from inside onto the rear wall |
| 7 | screw M3 × 12 with nut | join the halves in the middle |
| 4 | screw M3 × 6, self-tapping | pump PCB (hole pattern 142 × 92) |
| 2 | knurled screw M4 × 16, heat-set insert M4 × 8 | clamp the desk stand |

Before gluing, hold the magnets together in pairs and mark their polarity,
otherwise the cover and front plate repel each other.

## Rebuilding

All dimensions are at the top of the scripts. The commands are in the
[German version](README.md#neu-bauen).
