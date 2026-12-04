# Voltage Regulator Case

Status: first version built, all spec checks pass. **Caliper the items marked
"estimate" before printing** - every board dimension below comes from photos.

## Brief
A printed case for an LM2596 adjustable buck module with a 3-digit LED
voltmeter (board silkscreen "ZX-052"). User's words: "create a model for the
'voltage-regulator-case'. the reference photos are in the 'reference' folder.
each square in the background has 5mmX5mm".

Decisions confirmed with the user:
- base + screw-on lid, **M2 screws and heat-set inserts**;
- lid openings for the display, the trimpot, the push button and the 4
  terminal-block screws;
- no mounting features on the case;
- PETG, FDM.

## Parts and how to print them

| Part (file in `output/`) | Qty | Print orientation | Supports |
| ------------------------ | --- | ----------------- | -------- |
| `base` | 1 | floor down, as modelled | none |
| `lid` | 1 | **top face down** (flip it in the slicer), pillars up | none |

Hardware: 4 × M2 heat-set inserts (3.2 mm hole, 4 mm long), 4 × M2 × 16
socket-head cap screws (ISO 4762).

### Assembly
1. Press the 4 M2 inserts into the standoffs in the base.
2. Lay the board in the base, terminal blocks towards the notched short walls.
   The lid fits either way round on the screws; turn it so the display window
   sits over the display.
3. Put the lid on, 4 × M2 × 16 through the lid pillars, the board's corner
   holes and into the inserts. The pillars clamp the board onto the standoffs.
4. Wires enter through the notches in the short walls; tighten the terminal
   screws through the lid holes. Adjust voltage through the trimpot hole.
   The button is 13 mm below the lid top: press it with a pen tip.

## Source material

| File | What it shows | Used for |
| ---- | ------------- | -------- |
| `reference/IMG_9123.JPEG` | top, straight down, portrait | board size, hole and component positions |
| `reference/IMG_9128.JPEG` | top, straight down, landscape | cross-check of all positions (overlay) |
| `reference/IMG_9129.JPEG` | underside | solder joints below the board; hole-spacing ratio |
| `reference/IMG_9124-9127.JPEG` | oblique views | component heights |

Scale: grid paper, 5 mm squares. Local grid pitch measured next to the board:
74.1 px / 5 mm (IMG_9123), 73.6-76.7 px / 5 mm (IMG_9128). The board top sits
~3 mm above the paper, so raw board readings run ~1-3 % large; tall parts
(caps, trimpot, terminal screws) were corrected towards the image centre.

## Dimensions

Coordinates: board centre = origin, X along the long side (IN at -X, OUT at +X),
display at -Y.

| Parameter | Value (mm) | Source | Confidence |
| --------- | ---------- | ------ | ---------- |
| `PCB_L` × `PCB_W` | 66 × 38.5 | 9123: 990 × 579 px ≈ 66.8 × 39.1 at paper, ~38 at the board; 9128 blue edge 37.7 wide; listings say 66 long | **estimate** (±1) |
| `PCB_T` | 1.6 | standard PCB | assumption |
| `HOLE_DX` × `HOLE_DY` | 60.0 × 32.5 | 9123 crop 60.0 × 32.2, 9128 overlay 60.0 × 32.7 | **estimate, mating - caliper it** |
| board hole Ø | ~3.2 | photo; M2 screw passes with ±0.4 mm slack | estimate |
| `UNDER_CLEAR` | 4 | solder joints ≤ 2 mm (9129) | estimate + margin |
| `COMPONENT_H` | 13 | tallest parts: 8 × 10.5 electrolytics on ~1.5 mm bases ≈ 12 | **estimate** |
| `DISPLAY_XY` / `_SIZE` | (0.2, -10.2) / 23.3 × 15.4 | 9123, perspective-corrected; overlay on 9128 | ±1, window +0.6/side |
| `TRIMPOT_XY` | (5.0, 17.0) | brass screw, 9123 + 9128 | ±1, hole Ø4 |
| `BUTTON_XY` | (19.1, -15.2) | 9123, confirmed on 9128 | ±1, hole Ø5 |
| `TERMINAL_X`, `_Y` | ±29.3, ±2.5 | terminal screws, 9123 + 9128 | ±1, holes Ø4.5 |
| `CLEARANCE` | 0.5 | board edge to wall, per side | design (absorbs size error) |
| `WALL`, `FLOOR`, `LID_T` | 2.0 | design-rules.md, 1.6-2.4 structural | rule of thumb |
| `M2_CLEAR_D` | 2.4 | ISO 273 medium | standard |
| `M2_HEAD_D` × `_H` | 3.8 × 2.0 | ISO 4762 | standard |
| `CBORE_D` × `CBORE_DEPTH` | 4.5 × 4.0 | head + 0.7; depth set so M2 × 16 engages 3.4 mm (asserted in model.py) | derived |
| `INSERT_HOLE_D` × `_DEPTH` | 3.2 × 4.5 | common M2 heat-set insert 3.2 × 4.0 (as car-radio-switch-panel) | rule of thumb, check your inserts |
| `WIRE_NOTCH_W` | 12 | terminal block ~10 wide | design |

Resulting case: 71 × 43.5 × 22.6 mm assembled. Base 17.6 g, lid 7.8 g (PETG).

## Assumptions still to confirm
- Hole spacing 60.0 × 32.5 mm and board 66 × 38.5 mm - caliper these first;
  a wrong hole spacing puts the inserts off the board holes.
- Tallest component ≤ 13 mm above the board top.

## Not done (add if needed)
- Vent slots: add if the LM2596 runs hot under load.
- Printed plunger for the push button.
- Clear insert for the display window.

## Changelog
- 2026-11-09: first version.
