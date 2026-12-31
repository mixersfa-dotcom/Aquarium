[Deutsch](README.md) | **English**

# Housings and printed parts

Created with **SolidCraft**. All parts are single-colour and available as
separate STL files in `stl/`.

| File | Part |
|---|---|
| `gehaeuse.sc` | SolidCraft file with all parts (for viewing and editing) |
| `gehaeuse_erzeugen.py` | Generates the build script `gehaeuse.json`. All dimensions are at the top of the file. |
| `stl/display-rahmen.stl` | Touch display: frame with window and spacers |
| `stl/display-rueckdeckel.stl` | Touch display: back cover with supports |
| `stl/display-tischstaender.stl` | Desk stand, 65° tilt |
| `stl/display-wandhalter.stl` | Wall bracket (U-rail, slide the housing in from the side) |
| `stl/pumpe-distanzplatte.stl` | Spacer plate motor–pump head, 6.5 mm (only needed without pump housing) |
| `pumpengehaeuse.sc` | SolidCraft file pump housing, with placeholders for heads, motors, emergency stop, OLED and PCB |
| `pumpengehaeuse_erzeugen.py` | Generates `pumpengehaeuse.json`. All dimensions are at the top of the file. |
| `display43b.sc` | SolidCraft file housing for the Waveshare 4.3B (frame, housing, wall bracket, desk stand) |
| `display43b_erzeugen.py` | Generates `display43b.json`. All dimensions are at the top of the file. |
| `stl/display43b-rahmen.stl` | 4.3B: front frame, holds the glass |
| `stl/display43b-klemmrahmen.stl` | 4.3B variant A: clamping frame 4.3 mm, sits behind the glass around the LCD and clamps the glass against the lip |
| `stl/display43b-abdeckung.stl` | 4.3B variant B: cover instead of frame, glass glued in flush from the front (VHB 0.5 mm) |
| `stl/display43b-gehaeuse.stl` | 4.3B: rear housing with dovetail groove and USB-C opening in a recess (44 × 8 mm, open to the rear, `bilder/display43b-usb-aussparung.png`) |
| `stl/display43b-wandhalter.stl` | 4.3B: wall bracket (wall or cabinet), 5° tilt, quick mount |
| `stl/display43b-tischstaender.stl` | 4.3B: desk stand 65°, curved centre web, round foot plate, quick mount |
| `stl/display43b-rahmenhalter.stl` | 4.3B: holder that slips onto the rear aquarium frame (21 mm), quick mount like the desk stand |
| `stl/display43b-rahmenprobe.stl` | Test piece of the frame holder, print first |
| `display_e32.sc` | SolidCraft file housing for the E32R40T in the style of the 4.3B (frame, housing, wall bracket, desk stand) |
| `display_e32_erzeugen.py` | Generates `display_e32.json`. All dimensions are at the top of the file. |
| `stl/display-e32-rahmen.stl` | E32: front frame with pillars for the PCB |
| `stl/display-e32-gehaeuse.stl` | E32: rear housing with stylus holder, USB-C on the right, dovetail groove |
| `stl/display-e32-wandhalter.stl` | E32: wall bracket, 5° tilt, quick mount |
| `stl/display-e32-tischstaender.stl` | E32: desk stand 65°, quick mount |
| `schlauchhalter.sc` | SolidCraft file for the tube routing at the tank (glass holder, clamping screw, ring insert, rosette) |
| `schlauchhalter_erzeugen.py` | Generates `schlauchhalter.json`. All dimensions are at the top of the file. |
| `stl/schlauchhalter-glas.stl` | Glass holder for 4 tubes, 4 mm outer diameter |
| `stl/schlauchhalter-schraube.stl` | Printable clamping screw (custom thread, not M10) |
| `stl/schlauchhalter-ring-54mm.stl` | Ring insert with spring fingers, opening 54.36 mm |
| `stl/schlauch-rosette.stl` | Rosette: loose organiser for 4 tubes, 4 mm outer diameter |
| `flaschenhalter.sc`, `flaschenhalter_erzeugen.py` | Bottle holder for 4 fertiliser bottles below the pump (all dimensions at the top of the script) |
| `stl/flaschenhalter-*.stl` | Left and right half, clip (2 ×), insert ring, colour strip (4 ×), 2 test rings |
| `pumpengehaeuse-neu/` | **Alternative pump housing** with magnetic covers, own folder with [instructions](pumpengehaeuse-neu/README.en.md) |
| `bilder/` | Preview images |

The newer dosing pump housing (`dosierpumpe_gehaeuse_erzeugen.py`, `stl/pumpe2-*.stl`, `step/pumpe2-*.step`) is described in `CLAUDE.md` (German).

## Rebuilding after changes

```
python cad/gehaeuse_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/gehaeuse.json --save cad/gehaeuse.sc
python cad/display43b_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/display43b.json --save cad/display43b.sc
python cad/pumpengehaeuse_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/pumpengehaeuse.json --save cad/pumpengehaeuse.sc
```

## Assembling the touch display (old variant, `gehaeuse_erzeugen.py`)

Replaced by the new E32 housing further below. The old files
`display-*.stl` remain as an alternative.

1. Place the display with the touch surface facing forward into the frame. The four
   PCB holes sit on the spacers.
2. Put on the back cover. The supports press on the PCB.
3. Screw from behind with 4 × M3 × 12 (plastic screws) through cover and
   PCB into the spacers. Do not overtighten.
4. The USB-C cable goes through the cut-out on the right.

0.3 mm of air remains between front plate and touch surface so that the
resistive touch is not permanently pressed.

## Basis

Dimensions from the manufacturer's 3D model (lcdwiki, `E32R40T_3D.zip`). The
file is not uploaded. Download it again from
https://www.lcdwiki.com/res/E32R40T/E32R40T_3D.zip to
`cad/hersteller/`. Fit test in SolidCraft: no overlap between
display and housing.

Not yet checked on the real part: the display's ribbon cable at the
PCB edge (not included in the 3D model) and the position of the BOOT and
RESET buttons (not accessible in the housing; USB is used for flashing).

## Pump housing (variant 1, front row)

![Front](bilder/pumpengehaeuse-vorn.png)

- Outer dimensions 293 × 85 × 143 mm (W × D × H). Two halves of 146.5 mm each, joined at the
  centre flange with 6 × M3 × 12 and nuts.
- Pump heads C90A (57 × 57 mm) spaced 68 mm apart. In between there are
  11 mm for lid and folding bracket. Bottom edge of the heads 38 mm above the
  table, with room for the tubes below.
- The front plate is 6.5 mm thick and replaces the spacer plate. The 4
  M3 screws go through head and front into the motor (hole pattern 31 mm,
  bore Ø 23 for the motor collar).
- Above each head a channel LED: the round WS2812 board (Ø 10 mm) sits
  from inside in a pocket (Ø 10.6, 3.5 mm deep), with a light hole
  Ø 5 mm to the front. Glue in place, e.g. with hot glue.
- Top left emergency stop 16 mm (hole 16.3 mm). The button only allows 1–5 mm
  panel thickness, so the front is recessed to 4 mm from the inside there
  (Ø 28 mm for the nut).
- Top right OLED 0.96" (QIQIAZI) in a pocket from inside
  (29.2 × 28.5 mm, 2 mm deep). Viewing window 25 × 14 mm, 2 mm above the
  module centre. The pins point upwards.
- Rear wall: DC socket (Ø 11, bottom left) and SMA antenna socket (Ø 6.5,
  top right). Perfboard 150 × 100 mm vertical on the rear wall on
  4 standoffs (8 mm, hole spacing 142 × 92 mm), across the joint.
  Screw the halves together first, then insert the board.
- Ventilation: slots in both side walls and in the lid above the board.
- Printing: housing halves standing on their base, lid flat. Without
  supports, except for the holes in the front (horizontal, small).

Fit test in SolidCraft: no overlap between housing and
placeholders (heads, grommets, motors, emergency stop, OLED, board with 30 mm
tall components).

Still to check on the real part: position of the motor axis in the pump head (assumed
central), size of the DC panel socket, position of the OLED viewing window (no dimension drawing
from the seller, estimated from photos), holes in the perfboard.

## Housing Waveshare 4.3B (draft 2026-12-06, not yet printed)

Dimensions from Waveshare's official dimension drawing. Outer dimensions 128 × 90 mm,
28.4 mm deep plus 6 mm base. Images: `bilder/display43b-*.png`
(`-wand`, `-tisch`, `-tisch-hinten`, `-tisch-seite`, `-schnitt`, `-tisch-schnitt`, `-innen`).

Power for now only via USB-C. The opening is **on the right seen
from the front** (the dimension drawing shows the rear, where it is on the left).

**Design:** front without visible screws, front edge of the frame
R 2, window with 45° chamfer, 1 mm shadow gap at the split, rear edge
R 3. Ventilation only as narrow slots at the bottom and rear top, USB-C opening
with rounded corners.

**Quick mount:** at the rear of the housing there is a base with a
dovetail groove (60°, open at the bottom, stop at the top). Wall bracket and
desk stand have the same rail and end 3 mm below the
top edge of the housing, so they are not visible from the front. Put the housing on from above
and slide it down until it clicks audibly into two flat
detent bumps at the stop. It holds by groove and weight. To remove: pull firmly
upwards. For fixed mounting
additionally screw an M3 × 10 from inside through the rear wall into the
heat-set insert of the rail.

**Printing** (first PLA, later PETG or ASA):
- Frame: front down on the print bed (nut holes facing up).
- Housing: base down on the print bed. Pressure rim (45° chamfer) and
  groove (60°) print without supports.
- Wall bracket: with the sloped rear side (towards the wall) on the print bed.
- Desk stand: foot plate on the print bed. Plate and web lean
  25° backwards and print without supports.
- Frame holder (2026-12-30, not printed yet): lying on its side, supports at the rail.
  Opening 21.2 mm, legs 18 mm at the front, 40 mm at the back. Picture:
  `bilder/display43b-rahmenhalter.png`.
- Rail (2026-12-07 tighter, applies to 4.3B and E32): lateral clearance per
  flank now 0.02 mm everywhere (`SCHIENE_SPIEL`), previously actually 0.07
  to 0.02 mm. Detent bump 0.3 mm instead of 0.4 mm (`RAST_H`). Only
  the rail on wall bracket and desk stand changed; the housing stays
  the same. **Tested 2026-12-07** (desk stand 4.3B, Anycubic Cobra 4,
  PLA): snug fit.
- Rail (2026-12-07 afternoon, user's wish): a little looser,
  clearance per flank now 0.1 mm (4.3B, E32 and pump). Again only reprint the rail
  on wall bracket and desk stand.

**Assembly:**
1. 4 heat-set inserts M3x4x5 from behind into the corners of the frame, 1 each into
   the rail of wall bracket and desk stand (hole 4.2 mm).
2. Place the display with the glass facing forward into the frame, foam rubber strip
   (0.5 mm) on the pressure rim of the housing, put the housing on and screw it with
   4 × M3 × 8 socket head (ISO 4762) from behind through the corner pillars.
   In each counterbore there is a 0.2 mm thin print bridge,
   which the screw pushes through when first screwed in (or open it briefly with
   a 3 mm drill).
3. Screw the wall bracket to the wall or cabinet with 2 countersunk screws Ø 4 mm.
   The thick end goes up; the display tilts 5° downwards.
   Do not rotate by 180° (the groove would then be closed at the bottom and the housing would fall
   out). For an upward tilt set `NEIGUNG_WAND = -5.0` and
   regenerate.
4. Hang in the housing, plug in the USB-C cable.

**Checking on the model** (SolidCraft 0.56 or later): `solidcraft-cli run
display43b_pruefen.json --in display43b.sc --results` reports wall thicknesses
(limit 1.2 mm), collisions of the parts and all holes. Only
the print bridges and the sharp edge at the pressure rim are thin, both intended.

**Photo (ray tracing):** `display43b_foto.json` sets up the desk stand,
applies white PLA, a dark display glass, three area lights and a
floor. Then `solidcraft-cli run display43b_foto.json --in display43b.sc
--save foto.sc` and `solidcraft-cli render foto.sc --setup foto --out
foto.png` (about 5 minutes). Result: `bilder/display43b-foto-tisch.png`.

**Check on the real device before the first print:** position of USB-C and
rear side of the PCB (only approximately known), distance of the corner pillars to the
PCB, room for the USB-C plug, BOOT/RESET buttons (no opening, only with the housing open).

## Housing E32R40T (draft 2026-12-07, not yet printed)

Same design as the 4.3B. Outer dimensions 118 × 70 mm, 21 mm deep plus
6 mm base, landscape. Dimensions from the manufacturer's dimension drawing
(`E32R40T_Size.pdf`) and the 3D model (`hersteller/`). Fit test in
SolidCraft with the 3D model: no overlap with frame and housing.
Images: `bilder/display-e32-*.png`.

- **USB-C** on the right seen from the front (confirmed by the user), opening with
  rounded corners in frame and housing.
- **Front without screws:** 4 screws M3 × 12 (plastic screw,
  pan head) go from behind through the housing pillars and the
  PCB holes into the pillars of the frame. There is no room for heat-set inserts
  next to the LCD (pillars only Ø 6 mm).
- **Touch free:** 0.3 mm of air remains between front plate and touch; the
  resistive touch is never pressed. No foam rubber.
- **Stylus holder** for the touch stylus (80 mm, Ø 5 mm): horizontal bore
  behind the PCB, entry **on the right** seen from the front, above the
  USB socket. The stylus protrudes 6 mm for gripping. A narrow point
  6 mm behind the entry (Ø 5.15 mm, otherwise Ø 5.6 mm) holds it. If it sits
  too tight or too loose: change `KLEMM_SPIEL` and regenerate.
- **Quick mount** as on the 4.3B (same groove, rail and detent bumps,
  tighter since 2026-12-07, see above),
  wall bracket and desk stand with a shorter plate. No securing screw,
  because the PCB covers the spot inside.

**Printing:** as on the 4.3B. Frame front down on the print bed, housing
on its base, wall bracket on its rear side, desk stand on its
foot plate. All without supports.

**Assembly:**
1. Place the display with the touch surface facing forward into the frame; the holes
   of the PCB sit on the pillars.
2. Put on the housing and screw it from behind with 4 × M3 × 12. The
   screw pushes through the print bridge in each counterbore. Do not
   overtighten.
3. Screw on the wall bracket or set up the desk stand, slide the housing on from above
   until it clicks in. Plug in the USB-C cable on the right.

**Checking:** `solidcraft-cli run display43b_pruefen.json --in display_e32.sc
--results` (wall thicknesses, collisions, holes). Photo: `display_e32_foto.json`
as for the 4.3B.

## Bottle holder (approved 2026-12-30, test rings fit)

![Colour variants](bilder/flaschenhalter-farbvarianten.png)
![Bottle holder](bilder/flaschenhalter.png)

- 352 × 141 × 60 mm, as wide as the dosing pump. The 4 places are aligned with the pump
  heads (spacing 85 mm), alternately at the front and 44 mm further back.
- Places Ø 90.5 mm for Masterline (Ø 88). For Aqua Rebell (Ø 80) put in the insert ring.
- Lower edge of the pump about 350 mm above the surface, which leaves about 75 mm for the
  tube above the 270 mm tall bottle.
- **Printing:** halves with the floor on the bed, insert ring with the collar on the bed.
  Join the halves from below with 2 clips, glue in 8 rubber feet Ø 10 mm.

## Tube holder at the tank (4 mm tube, approved 2026-12-31, not printed yet)

![Tube holder](bilder/schlauchhalter.png)
![Ring insert](bilder/schlauchhalter-ring.png)
![Rosette](bilder/schlauch-rosette.png)

- **Glass holder:** clamps onto 12 mm glass (6 to 13 mm possible) and guides
  the 4 tubes straight down. Let the ends protrude 6 mm, which puts them 17 mm
  above the water (with 25 mm from the top of the glass to the water).
- **Printing:** glass holder on its side face, screw with the head down, both
  without supports.
- **Ring insert:** reaches 20 mm into the ring, so that much space must be free
  behind it. Print with the flange down, without supports.
- **Rosette:** keeps the 4 tubes loosely together along the way, the dots show
  the channel. Print flat, and print one first as a test: the tubes should be
  gripped but not flattened. The ring insert grips even tighter (hole 3.7
  instead of 4.0 mm).
- **Other ring size:** run `python cad/schlauchhalter_erzeugen.py 54.36` with
  the measured inner diameter, then rebuild with SolidCraft.
