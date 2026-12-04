# Car Radio Switch Panel

Status: first version built, all spec checks pass. **Measure the items marked
"estimate" before printing.**

## Brief
A panel that goes in the car's single-DIN radio opening instead of the radio.
User's words:

- "its a rectangle cover that holds 2 toggle switch and 2 USB ports (5.5mm x 13 - rounded)"
- "internally it will hold a esp32 board lilygo t2can, and a power regulator (22mm x 17mm)"
- "create a cool pattern in the front"
- "must be easily to remove, but must stay stable maybe some kind of lock"
- "you can use screws and hot inserts m2 or m4"
- "create separated parts, to be glued or fixed with screws, to be easier to print … use less supports"

Decisions confirmed with the user: single DIN; a fixed sleeve plus a module
that snaps in; diagonal speed-line pattern; round nut-mount USB sockets.

## Parts and how to print them

| Part (file in `output/`) | Qty | Print orientation | Supports |
| ------------------------ | --- | ----------------- | -------- |
| `sleeve` | 1 | standing on its front flange | none (bracket rails start with a 45° chamfer) |
| `face_plate` | 1 | **front face down** on the bed, bosses up | none (grooves and cover recesses only bridge short spans) |
| `tray` | 1 | floor down, as modelled | none (latch beams and hooks are vertical walls) |
| `pcb_clips` | 4 | flat, as modelled (one file holds all 4) | none |

Material: **PETG** (or ASA). PLA softens around 55-60 °C, and a parked car's
dash gets hotter than that.

### Assembly
1. Press M4 heat-set inserts into the 3 bosses on the back of the face plate,
   and into the sleeve's side holes that line up with your radio brackets.
2. Press M2 inserts into the 4 clip posts in the tray.
3. Mount the toggles (safety-cover plate sits in its front recess, which stops
   it turning) and the USB sockets in the face plate.
4. Screw the tray to the face plate: 3 × M4 × 10 from inside the tray.
5. Lay the T-2CAN and the regulator on their end rails, clamp each end with a
   clip and an M2 × 6 screw.
6. Screw the car's radio brackets to the sleeve (M4), fit the sleeve in the dash.
7. Push the module in until both latches click.

**Removing:** push a 2 mm hex key (or 2 mm drill shank) into each of the two
small holes in the lower corners of the face, about 22 mm deep, and pull the
module out. The keys ride up a 45° ramp on each latch beam and press the hooks
out of the sleeve windows.

## Source material

| File | What it shows | Measurements taken from it |
| ---- | ------------- | -------------------------- |
| `reference/toggle-switch-with-cover.png` | the toggle switch with safety cover, supplied by the user | toggle size and cover plate footprint, **estimated** (no scale in photo) |

## Dimensions

| Parameter | Value (mm) | Source | Confidence |
| --------- | ---------- | ------ | ---------- |
| `DIN_CUTOUT_W` × `_H` | 182 × 53 | ISO 7736 single-DIN cutout | standard |
| `SLEEVE_W` × `_H` | 181 × 52 | cutout − 0.5 per side | derived |
| `SLEEVE_DEPTH` | 140 | typical single-DIN depth is ≥ 150 | assumption, **check your car** |
| `FACE_W` × `_H` × `_T` | 190 × 60 × 4.5 | covers the cutout with 4 mm to spare | design |
| `TOGGLE_HOLE_D` | 12.5 | M12 bushing, typical for this switch style | **estimate** |
| `TOGGLE_MAX_PANEL_T` | 4.0 | thread left for nut + cover plate | **estimate** |
| `COVER_PLATE_W` × `_L` | 22 × 42 | photo | **estimate** |
| `COVER_HOLE_FROM_TOP` | 11 | photo | **estimate** |
| `TOGGLE_BODY_DEPTH` | 45 | photo (body + terminals) | **estimate** |
| USB opening | 5.5 × 13 | user | given |
| `USB_HOLE_D` | 29 | common nut-mount car USB socket | **estimate, confirm** |
| `USB_NUT_D` | 35 | as above | **estimate** |
| `BOARD_L` × `_W` × `_H` | 91 × 39 × 18 | LilyGO T-2CAN wiki | published |
| `REG_L` × `_W` | 22 × 17 | user | given |
| `PCB_T` | 1.6 | standard PCB | assumption |
| `M4_INSERT_HOLE_D` × `_L` | 5.6 × 8.1 | common M4 heat-set insert | rule of thumb, check your inserts |
| `M2_INSERT_HOLE_D` × `_L` | 3.2 × 4.0 | common M2 heat-set insert | rule of thumb, check your inserts |
| `M4_CLEAR_D`, `M2_CLEAR_D` | 4.5, 2.4 | ISO 273 medium, design-rules.md | standard |
| `SLIDE_GAP` | 0.3 | tray in sleeve, per side, design-rules.md | rule of thumb |
| `BEAM_T` × `BEAM_LEN` | 2 × 30 | latch strain 0.6 % at full release, PETG ok to ~2 % | derived |
| `HOOK_DEPTH` | 1.2 | engages 0.9 mm into the sleeve window | design |
| `BRACKET_HOLE_Y` | 60, 80, 100, 120 | **car-specific**, set to your bracket holes | assumption |
| Groove pattern | 0.8 deep, 0.8-2.4 wide, 4.5 pitch, 60° | design-rules.md minimum stroke 0.8 | design |

## Assumptions and open questions
- **USB socket panel hole Ø** - 29 mm assumed. If your socket is a bare
  5.5 × 13 USB-A, change the hole to a slot.
- **Toggle switch** - all numbers estimated from the photo. Measure the bushing
  Ø, the thread length and the cover base plate before printing.
- **Radio brackets** - the sleeve has 4 M4 holes per side at z = 0; move
  `BRACKET_HOLE_Y` / `BRACKET_HOLE_Z` to match your car's bracket holes.
- **T-2CAN mounting holes** are not published, so the board is held by its
  ends (rails + clips), not by its holes. It assumes the ~4 mm at each short end
  of the PCB has no tall components.
- The sleeve has an open back for cables. No ventilation openings were added:
  the ESP32 and regulator are assumed low-power.

## Design decisions
- Coordinates: dash surface `y = 0`, Y into the dash, Z up, X across. The
  sleeve flange is `y ∈ [-2, 0]`; the face plate's back sits on it at `y = -2`.
- The sleeve replaces the metal DIN cage; the car's original radio brackets
  screw into its sides, so it never has to come out.
- The latch beams are rooted at the back and free at the front, so a key pushed
  in from the face can deflect them. Their outer front corner is a 45° ramp
  for the key. The square front face of each hook locks against the window's
  front edge; the 45° back face is the lead-in when sliding the module in.
- The safety-cover base plate sits in a 1.5 mm front recess. That stops the
  cover rotating, and it brings the panel down to 3 mm at the switch.
- Speed lines: two mirrored sets of diagonal grooves forming a chevron, getting
  wider towards the edges, with plain land around every hole and a plain
  centre spine. Groove fragments under 6 mm² are dropped.
- The 4 PCB clips are one part with 4 solids, so `cad build` warns about
  disjoint solids. That is intentional.

## Results
Built by `cad build`: all spec checks pass. All parts are single watertight
solids except `pcb_clips`, which is 4 solids by design. Mass estimates in PETG:

| Part | Size (mm) | Mass |
| ---- | --------- | ---- |
| sleeve | 186 × 140 × 57 | 224 g |
| face_plate | 190 × 13.5 × 60 | 53 g |
| tray | 177.8 × 103 × 11.2 | 69 g |
| pcb_clips (×4) | - | 1 g |

## Changelog
- Initial version: sleeve, face plate, tray, PCB clips.
