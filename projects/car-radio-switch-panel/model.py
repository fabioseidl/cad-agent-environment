"""Car Radio Switch Panel - build123d model.

A single-DIN blanking panel that replaces a car radio. It carries two LED
toggle switches with flip-up safety covers and two round nut-mount USB
sockets, and houses a LilyGO T-2CAN board plus a 22 x 17 mm regulator.

Four printed parts, each printable flat with no supports:
  sleeve      fixed in the dash; the car's radio brackets screw to its sides
  face_plate  the visible front: switches, USB, speed-line pattern
  tray        screws to the back of the face plate, carries the electronics
              and two snap latches that click into windows in the sleeve
  pcb_clips   4 small clamps holding the boards (M2 into heat-set inserts)
face_plate + tray (+ clips) form the removable module. To remove it, push a
2 mm hex key into each of the two small holes at the lower corners of the
face (~22 mm deep) and pull.

Coordinate convention (assembled position):
  * X across the dash (right = +X seen from the driver's seat), Z up
  * Y into the dash; the dash surface is y = 0
  * the sleeve flange sits in front of the dash, y in [-FLANGE_T, 0]
  * the face plate sits in front of the flange, back face at y = -FLANGE_T

Build with:  .agents/tools/cad build car-radio-switch-panel
"""

from math import radians, tan

from build123d import *  # noqa: F403

# --- opening: ISO 7736 single DIN -------------------------------------------
DIN_CUTOUT_W = 182.0      # ISO 7736 dash cutout
DIN_CUTOUT_H = 53.0
SLEEVE_W = DIN_CUTOUT_W - 1.0   # 0.5 mm per side in the cutout
SLEEVE_H = DIN_CUTOUT_H - 1.0
SLEEVE_WALL = 2.5
SLEEVE_DEPTH = 140.0      # front of flange to back of tube
FLANGE_T = 2.0            # lip in front of the dash, stops the sleeve
FLANGE_W = DIN_CUTOUT_W + 4.0
FLANGE_H = DIN_CUTOUT_H + 4.0
SLIDE_GAP = 0.3           # tray to sleeve bore, per side (design-rules: loose fit, long span)

# Car radio brackets screw into M4 heat-set inserts in rails inside the
# sleeve's side walls. Hole positions are car-specific: adjust BRACKET_HOLE_Y.
BRACKET_HOLE_Y = (60.0, 80.0, 100.0, 120.0)
BRACKET_HOLE_Z = 0.0
RAIL_W = 8.0              # how far the rail stands in from the side wall
RAIL_H = 10.0             # rail height (Z)
RAIL_Y0 = 40.0            # rails start behind the latch area

# --- heat-set inserts (rule of thumb, check your insert's datasheet) --------
M4_INSERT_HOLE_D = 5.6
M4_INSERT_L = 8.1
M4_CLEAR_D = 4.5          # ISO 273 medium
M2_INSERT_HOLE_D = 3.2
M2_INSERT_L = 4.0
M2_CLEAR_D = 2.4          # ISO 273 medium

# --- face plate ---------------------------------------------------------------
FACE_W = 190.0            # bezel covers the 182 x 53 cutout with 4 mm to spare
FACE_H = 60.0
FACE_T = 4.5
FACE_CORNER_R = 4.0
FACE_EDGE_CHAMFER = 1.2

# Toggle switch with safety cover (reference/toggle-switch-with-cover.png).
# All estimated from the photo - MEASURE before printing.
TOGGLE_HOLE_D = 12.5      # M12 bushing
TOGGLE_X = 62.0           # +/- from centre
TOGGLE_Z = 8.0
TOGGLE_MAX_PANEL_T = 4.0  # usable bushing thread with nut + cover plate on top
TOGGLE_BODY_DEPTH = 45.0  # body + terminals behind the panel
COVER_PLATE_W = 22.0      # safety-cover base plate, clamped under the nut
COVER_PLATE_L = 42.0      # hinge end points down, so the cover flips up
COVER_HOLE_FROM_TOP = 11.0
COVER_FIT = 0.3           # per side, in the anti-rotation recess
COVER_RECESS_D = 1.5

# Round nut-mount USB socket (5.5 x 13 mm USB-A opening in a round body).
USB_HOLE_D = 29.0         # common size - CONFIRM against your socket
USB_NUT_D = 35.0          # flange/nut, kept free of pattern
USB_X = 22.0
USB_Z = 5.0

# Speed lines: chevron of diagonal grooves, widening towards the edges.
GROOVE_DEPTH = 0.8
GROOVE_PITCH = 4.5
GROOVE_W_MIN = 0.8        # at the centre; >= 0.8 mm prints reliably
GROOVE_W_MAX = 2.4        # at the outer edges
GROOVE_ANGLE = 60.0       # from horizontal
PATTERN_MARGIN = 4.0      # plain border around the face
KEEPOUT_MARGIN = 2.5      # plain land around every hole and recess
CENTER_SPINE = 10.0       # plain strip where the chevron halves meet
MIN_GROOVE_AREA = 6.0     # mm^2; smaller groove fragments are dropped

# Face-to-tray joint: M4 inserts in bosses on the back of the face plate.
FACE_BOSS_D = 9.5
FACE_BOSS_DEPTH = 9.0
FACE_BOSS_X = (-45.0, 0.0, 45.0)
FACE_BOSS_Z = -17.0

# --- tray ---------------------------------------------------------------------
TRAY_FLOOR_T = 2.5
TRAY_END_Y = 110.0
MOUNT_WALL_T = 4.0
MOUNT_WALL_TOP_Z = -12.0  # stays below the switch and USB bodies
MOUNT_WALL_HW = 83.0      # half width, leaves the latch beams free

# Snap latch: cantilever beam on each side of the tray, rooted at the back,
# free end at the front. A hook on the free end clicks into a sleeve window.
BEAM_T = 2.0              # flex direction (X)
BEAM_H = 8.0              # Z
BEAM_FREE_Y = 12.0
BEAM_LEN = 30.0
BEAM_GAP = 1.0            # slot between beam and floor
HOOK_DEPTH = 1.2          # how far the hook stands out from the beam
HOOK_FRONT_Y = 20.0       # square locking face
HOOK_FLAT = 2.0
KEY_D = 2.0               # release key: 2 mm hex key or drill shank
KEY_HOLE_D = 2.4
PETG_MAX_STRAIN = 0.02    # conservative allowable strain for a printed PETG snap

# --- electronics ----------------------------------------------------------------
BOARD_L = 91.0            # LilyGO T-2CAN, LilyGO wiki: 91 x 39 x 18
BOARD_W = 39.0
BOARD_H = 18.0
BOARD_X = -20.0           # centre
BOARD_Y0 = 55.0           # front edge, behind the switch bodies
REG_L = 22.0              # power regulator, user: 22 x 17
REG_W = 17.0
REG_X = 60.0
REG_Y0 = 55.0
PCB_T = 1.6               # assumed standard PCB thickness
PCB_FIT = 0.4             # per side around each board
LEDGE_H = 3.0             # board rests on end rails this high (solder-side clearance)
RAIL_UNDER = 4.0          # how far the end rails reach under the board
STOP_T = 2.0              # y-stops at each end of the rails
POST = 7.0                # square clip post with an M2 insert
CLIP_T = 2.5
CLIP_OVERLAP = 2.0        # how far a clip reaches over the PCB edge

# --- derived ------------------------------------------------------------------
Y_FACE_BACK = -FLANGE_T
Y_FACE_FRONT = Y_FACE_BACK - FACE_T
BORE_HW = SLEEVE_W / 2 - SLEEVE_WALL
BORE_HH = SLEEVE_H / 2 - SLEEVE_WALL
TRAY_HW = BORE_HW - SLIDE_GAP
TRAY_Z0 = -BORE_HH + SLIDE_GAP
FLOOR_TOP = TRAY_Z0 + TRAY_FLOOR_T
TRAY_Y0 = Y_FACE_BACK + FACE_BOSS_DEPTH
BEAM_ROOT_Y = BEAM_FREE_Y + BEAM_LEN
COVER_ZC = TOGGLE_Z + COVER_HOLE_FROM_TOP - COVER_PLATE_L / 2
KEY_X = BORE_HW - KEY_HOLE_D / 2
KEY_Z = TRAY_Z0 + BEAM_H / 2
CLIP_Z0 = FLOOR_TOP + LEDGE_H + PCB_T
# The key pushes the beam's outer face in to the key's inner edge.
KEY_DEFLECTION = TRAY_HW - (BORE_HW - KEY_D)

# --- requirement checks -----------------------------------------------------------
assert FACE_T - COVER_RECESS_D <= TOGGLE_MAX_PANEL_T, (
    "panel too thick at the toggles: the nut would not reach the thread (R2)"
)
assert BOARD_Y0 >= Y_FACE_BACK + TOGGLE_BODY_DEPTH + 5, (
    "T-2CAN collides with the toggle switch bodies (R4)"
)
assert TRAY_HW + HOOK_DEPTH - BORE_HW >= 0.5, "hook engages the window by < 0.5 mm"
assert TRAY_HW - KEY_DEFLECTION + HOOK_DEPTH <= BORE_HW - 0.3, (
    "release key does not deflect the hook clear of the window (R6)"
)
_strain = 1.5 * BEAM_T * KEY_DEFLECTION / BEAM_LEN**2
assert _strain <= PETG_MAX_STRAIN, f"latch beam strain {_strain:.3f} too high for PETG"
assert MOUNT_WALL_HW < TRAY_HW - BEAM_T - BEAM_GAP, "mount wall touches the latch beam"


# --- helpers ----------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box between two corners."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    )


def cyl_y(x, z, y0, y1, d):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def cyl_x(y, z, x0, x1, d):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, abs(x1 - x0))


def cyl_z(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, abs(z1 - z0))


def prism_xy(pts, z0, h):
    """Polygon in the XY plane (absolute coordinates) extruded up from z0."""
    return Pos(0, 0, z0) * extrude(Polygon(*pts, align=None), amount=h)


def both_sides(shape):
    return shape + mirror(shape, about=Plane.YZ)


# --- parts --------------------------------------------------------------------------
def sleeve():
    y0, y1 = -FLANGE_T, -FLANGE_T + SLEEVE_DEPTH
    s = box(-SLEEVE_W / 2, SLEEVE_W / 2, y0, y1, -SLEEVE_H / 2, SLEEVE_H / 2)
    s += box(-FLANGE_W / 2, FLANGE_W / 2, y0, 0, -FLANGE_H / 2, FLANGE_H / 2)
    s -= box(-BORE_HW, BORE_HW, y0 - 1, y1 + 1, -BORE_HH, BORE_HH)

    # Bracket rail on the inside of the right wall. Printed standing on the
    # flange, so its front end is chamfered 45 deg instead of overhanging.
    rail = prism_xy(
        [
            (BORE_HW + 0.5, RAIL_Y0),
            (BORE_HW - RAIL_W, RAIL_Y0 + RAIL_W),
            (BORE_HW - RAIL_W, y1),
            (BORE_HW + 0.5, y1),
        ],
        BRACKET_HOLE_Z - RAIL_H / 2,
        RAIL_H,
    )
    s += both_sides(rail)

    outer = BORE_HW + SLEEVE_WALL
    cuts = []
    for y in BRACKET_HOLE_Y:
        # insert pressed in from outside, screw tip runs on through the rail
        cuts.append(cyl_x(y, BRACKET_HOLE_Z, outer - M4_INSERT_L, outer + 1, M4_INSERT_HOLE_D))
        cuts.append(cyl_x(y, BRACKET_HOLE_Z, BORE_HW - RAIL_W - 1, outer, M4_CLEAR_D))
    # latch window: front edge is the locking face for the hook
    cuts.append(
        box(
            BORE_HW - 1, outer + 1,
            HOOK_FRONT_Y - 0.1, HOOK_FRONT_Y + HOOK_FLAT + HOOK_DEPTH + 1.0,
            -BORE_HH, TRAY_Z0 + BEAM_H + 0.5,
        )
    )
    right = Part() + cuts
    s -= both_sides(right)
    return s


def speed_lines():
    """2D chevron of diagonal grooves on the face, in face (X, Z) coordinates."""
    hw, hh = FACE_W / 2 - PATTERN_MARGIN, FACE_H / 2 - PATTERN_MARGIN
    km = KEEPOUT_MARGIN
    region = Pos((CENTER_SPINE / 2 + hw) / 2, 0) * Rectangle(hw - CENTER_SPINE / 2, 2 * hh)
    for x in (-USB_X, USB_X):
        region -= Pos(x, USB_Z) * Circle(USB_NUT_D / 2 + km)
    for x in (-TOGGLE_X, TOGGLE_X):
        region -= Pos(x, COVER_ZC) * RectangleRounded(
            COVER_PLATE_W + 2 * (COVER_FIT + km), COVER_PLATE_L + 2 * (COVER_FIT + km), km
        )
    region -= Pos(KEY_X, KEY_Z) * Circle(KEY_HOLE_D / 2 + km)

    lean = FACE_H / tan(radians(GROOVE_ANGLE))
    stripes = []
    xc = -lean
    while xc < FACE_W / 2 + lean:
        t = min(max(xc, 0.0) / (FACE_W / 2), 1.0)
        w = GROOVE_W_MIN + (GROOVE_W_MAX - GROOVE_W_MIN) * t
        b, top = -FACE_H / 2, FACE_H / 2
        stripes.append(
            Polygon(
                (xc - lean / 2 - w / 2, b),
                (xc - lean / 2 + w / 2, b),
                (xc + lean / 2 + w / 2, top),
                (xc + lean / 2 - w / 2, top),
                align=None,
            )
        )
        xc += GROOVE_PITCH
    clipped = (Sketch() + stripes) & region
    # drop slivers left where a stripe just grazes a keep-out: too small to print cleanly
    right = Sketch() + [f for f in clipped.faces() if f.area >= MIN_GROOVE_AREA]
    return right + mirror(right, about=Plane.YZ)


def face_plate():
    front = Plane.XZ.offset(-Y_FACE_FRONT)  # normal -Y, local axes (X, Z)
    plate = extrude(
        Plane.XZ.offset(-Y_FACE_BACK) * RectangleRounded(FACE_W, FACE_H, FACE_CORNER_R),
        amount=FACE_T,
    )
    plate = chamfer(plate.edges().group_by(Axis.Y)[0], FACE_EDGE_CHAMFER)

    for x in FACE_BOSS_X:
        plate += cyl_y(x, FACE_BOSS_Z, Y_FACE_BACK - 0.5, TRAY_Y0, FACE_BOSS_D)
        plate -= cyl_y(x, FACE_BOSS_Z, TRAY_Y0 - M4_INSERT_L - 0.5, TRAY_Y0 + 1, M4_INSERT_HOLE_D)

    through = (Y_FACE_FRONT - 1, Y_FACE_BACK + 1)
    for sx in (-1, 1):
        plate -= cyl_y(sx * TOGGLE_X, TOGGLE_Z, *through, TOGGLE_HOLE_D)
        plate -= cyl_y(sx * USB_X, USB_Z, *through, USB_HOLE_D)
        plate -= cyl_y(sx * KEY_X, KEY_Z, *through, KEY_HOLE_D)
        # anti-rotation recess for the safety-cover base plate
        rw, rl = COVER_PLATE_W / 2 + COVER_FIT, COVER_PLATE_L / 2 + COVER_FIT
        plate -= box(
            sx * TOGGLE_X - rw, sx * TOGGLE_X + rw,
            Y_FACE_FRONT - 1, Y_FACE_FRONT + COVER_RECESS_D,
            COVER_ZC - rl, COVER_ZC + rl,
        )

    plate -= extrude(front * speed_lines(), amount=-GROOVE_DEPTH)
    return plate


def pcb_mount(cx, y0, length, width):
    """End rails, y-stops and clip posts for a board spanning cx +/- length/2."""
    add, cut, clips = [], [], []
    ya, yb = y0 - PCB_FIT, y0 + width + PCB_FIT
    yc = y0 + width / 2
    for s in (-1, 1):
        xe = cx + s * length / 2
        xr0, xr1 = xe - s * RAIL_UNDER, xe + s * PCB_FIT
        add.append(box(xr0, xr1, ya - STOP_T, yb + STOP_T, FLOOR_TOP - 0.5, FLOOR_TOP + LEDGE_H))
        for y_a, y_b in ((ya - STOP_T, ya), (yb, yb + STOP_T)):
            add.append(box(xr0, xr1, y_a, y_b, FLOOR_TOP - 0.5, CLIP_Z0))
        pc = xe + s * (PCB_FIT + POST / 2)
        add.append(box(pc - POST / 2, pc + POST / 2, yc - POST / 2, yc + POST / 2,
                       FLOOR_TOP - 0.5, CLIP_Z0))
        cut.append(cyl_z(pc, yc, CLIP_Z0 - M2_INSERT_L - 0.5, CLIP_Z0 + 1, M2_INSERT_HOLE_D))
        clip = box(pc + s * POST / 2, xe - s * CLIP_OVERLAP,
                   yc - POST / 2, yc + POST / 2, CLIP_Z0, CLIP_Z0 + CLIP_T)
        clip -= cyl_z(pc, yc, CLIP_Z0 - 1, CLIP_Z0 + CLIP_T + 1, M2_CLEAR_D)
        clips.append(clip)
    return add, cut, clips


def tray():
    hw = TRAY_HW
    t = box(-hw, hw, TRAY_Y0, TRAY_END_Y, TRAY_Z0, FLOOR_TOP)
    t += box(-MOUNT_WALL_HW, MOUNT_WALL_HW, TRAY_Y0, TRAY_Y0 + MOUNT_WALL_T,
             TRAY_Z0, MOUNT_WALL_TOP_Z)
    for x in FACE_BOSS_X:
        t -= cyl_y(x, FACE_BOSS_Z, TRAY_Y0 - 1, TRAY_Y0 + MOUNT_WALL_T + 1, M4_CLEAR_D)

    # Latch (right side, mirrored). Free the beam from the floor first.
    t -= both_sides(box(hw - BEAM_T - BEAM_GAP, hw + 1, TRAY_Y0 - 1, BEAM_ROOT_Y,
                        TRAY_Z0 - 1, FLOOR_TOP + 1))
    beam = prism_xy(
        [
            (hw - BEAM_T, BEAM_FREE_Y),
            (hw, BEAM_FREE_Y + BEAM_T),       # 45 deg: the release key rides up this
            (hw, BEAM_ROOT_Y + 4),
            (hw - BEAM_T, BEAM_ROOT_Y + 4),
        ],
        TRAY_Z0, BEAM_H,
    )
    hook = prism_xy(
        [
            (hw - 0.5, HOOK_FRONT_Y),
            (hw + HOOK_DEPTH, HOOK_FRONT_Y),
            (hw + HOOK_DEPTH, HOOK_FRONT_Y + HOOK_FLAT),
            (hw - 0.5, HOOK_FRONT_Y + HOOK_FLAT + HOOK_DEPTH + 0.5),  # 45 deg lead-in
        ],
        TRAY_Z0, BEAM_H,
    )
    root = box(hw - BEAM_T - BEAM_GAP - 3, hw, BEAM_ROOT_Y, BEAM_ROOT_Y + 4,
               TRAY_Z0, TRAY_Z0 + BEAM_H)
    t += both_sides(beam + hook + root)

    clips = []
    for args in ((BOARD_X, BOARD_Y0, BOARD_L, BOARD_W), (REG_X, REG_Y0, REG_L, REG_W)):
        add, cut, c = pcb_mount(*args)
        t += add
        t -= cut
        clips += c
    return t, clips


def build():
    tray_part, clips = tray()
    parts = {
        "sleeve": sleeve(),
        "face_plate": face_plate(),
        "tray": tray_part,
        "pcb_clips": Compound(clips),
    }
    for name, p in parts.items():
        p.label = name
    return parts


if __name__ == "__main__":
    for name, p in build().items():
        print(name, p.bounding_box().size, p.volume)
