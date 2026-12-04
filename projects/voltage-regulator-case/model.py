"""Voltage Regulator Case - build123d model.

Two-part PETG case for an LM2596 buck module with a 3-digit LED voltmeter
(board marked "ZX-052"). The board sits on four standoffs in the base; four
M2 screws go down through pillars in the lid, through the board's corner
holes and into M2 heat-set inserts in the standoffs, so one set of screws
clamps the board and closes the case.

Coordinates (assembled position, as rendered):
  * board centre on the Z axis, board long axis along X
  * IN terminal block at -X, OUT terminal block at +X
  * display along the -Y long edge, trimpot at +Y
  * z = 0 is the underside of the base floor

Print the base floor-down and the lid top-down (turn it over in the slicer).

Build with:  .agents/tools/cad build voltage-regulator-case
"""

from build123d import *  # noqa: F403

# --- board (photo-derived, see README dimension table) ----------------------
PCB_L = 66.0             # along X
PCB_W = 38.5             # along Y
PCB_T = 1.6
HOLE_DX = 60.0           # corner hole centre spacing along X  (estimate, caliper it)
HOLE_DY = 32.5          # corner hole centre spacing along Y  (estimate, caliper it)
UNDER_CLEAR = 4.0        # solder joints under the board
COMPONENT_H = 13.0       # free height above the board top (tallest part ~12)

# Lid openings, in board coordinates (board centre = origin).
DISPLAY_XY = (0.2, -10.2)
DISPLAY_SIZE = (23.3, 15.4)
WINDOW_MARGIN = 0.6      # per side, absorbs the photo error
TRIMPOT_XY = (5.0, 17.0)
TRIMPOT_HOLE_D = 4.0
BUTTON_XY = (19.1, -15.2)
BUTTON_HOLE_D = 5.0
TERMINAL_X = 29.3        # +/- , screw centres of both terminal blocks
TERMINAL_Y = (-2.5, 2.5)
TERMINAL_HOLE_D = 4.5

# --- case -------------------------------------------------------------------
CLEARANCE = 0.5          # board edge to inner wall, per side
WALL = 2.0
FLOOR = 2.0
LID_T = 2.0
LID_GAP = 0.2            # wall top to lid underside: clamp force goes into the board
CORNER_R = 3.0           # outer vertical edges

STANDOFF_D = 6.0
PILLAR_D = 6.0           # lid pillars, land on the bare ring around each hole

WIRE_NOTCH_W = 12.0      # U-notch in each short wall in front of the terminal block
WIRE_NOTCH_ABOVE_PCB = 0.5

# --- M2 hardware --------------------------------------------------------------
M2_CLEAR_D = 2.4         # ISO 273 medium
M2_HEAD_D = 3.8          # ISO 4762
M2_HEAD_H = 2.0
CBORE_D = M2_HEAD_D + 0.7
CBORE_DEPTH = 4.0        # deep recess so a stock M2 x 16 reaches the insert
SCREW_L = 16.0           # M2 x 16 socket head cap screw
INSERT_HOLE_D = 3.2      # common M2 heat-set insert, 3.2 x 4.0 hole
INSERT_HOLE_DEPTH = 4.5
MIN_ENGAGEMENT = 3.0

# --- derived ------------------------------------------------------------------
IN_L = PCB_L + 2 * CLEARANCE
IN_W = PCB_W + 2 * CLEARANCE
OUT_L = IN_L + 2 * WALL
OUT_W = IN_W + 2 * WALL
PCB_BOTTOM_Z = FLOOR + UNDER_CLEAR
PCB_TOP_Z = PCB_BOTTOM_Z + PCB_T
LID_BOTTOM_Z = PCB_TOP_Z + COMPONENT_H
LID_TOP_Z = LID_BOTTOM_Z + LID_T
WALL_TOP_Z = LID_BOTTOM_Z - LID_GAP
HOLES = [(sx * HOLE_DX / 2, sy * HOLE_DY / 2) for sx in (-1, 1) for sy in (-1, 1)]

SCREW_TIP_Z = LID_TOP_Z - CBORE_DEPTH - SCREW_L
INSERT_BOTTOM_Z = PCB_BOTTOM_Z - INSERT_HOLE_DEPTH
assert CBORE_DEPTH >= M2_HEAD_H + 0.2, "screw head would stand proud of the lid"
assert SCREW_TIP_Z >= INSERT_BOTTOM_Z + 0.3, (
    f"M2 x {SCREW_L} tip at z={SCREW_TIP_Z:.1f} hits the insert hole bottom "
    f"z={INSERT_BOTTOM_Z:.1f}: use a shorter screw or a deeper counterbore"
)
assert PCB_BOTTOM_Z - SCREW_TIP_Z >= MIN_ENGAGEMENT, (
    f"only {PCB_BOTTOM_Z - SCREW_TIP_Z:.1f} mm of thread in the insert"
)
assert INSERT_BOTTOM_Z >= 1.0, "less than 1 mm of floor under the insert hole"


def base():
    with BuildPart() as p:
        with BuildSketch():
            RectangleRounded(OUT_L, OUT_W, CORNER_R)
        extrude(amount=WALL_TOP_Z)
        with BuildSketch(Plane.XY.offset(FLOOR)):
            Rectangle(IN_L, IN_W)
        extrude(amount=WALL_TOP_Z, mode=Mode.SUBTRACT)

        # Standoffs with heat-set insert holes.
        with BuildSketch(Plane.XY.offset(FLOOR)):
            with Locations(*HOLES):
                Circle(STANDOFF_D / 2)
        extrude(amount=UNDER_CLEAR)
        with BuildSketch(Plane.XY.offset(INSERT_BOTTOM_Z)):
            with Locations(*HOLES):
                Circle(INSERT_HOLE_D / 2)
        extrude(amount=INSERT_HOLE_DEPTH, mode=Mode.SUBTRACT)

        # Wire notches through both short walls, open at the top.
        notch_h = WALL_TOP_Z - (PCB_TOP_Z + WIRE_NOTCH_ABOVE_PCB)
        with Locations((0, 0, WALL_TOP_Z - notch_h / 2)):
            Box(OUT_L + 2, WIRE_NOTCH_W, notch_h, mode=Mode.SUBTRACT)
        # (the box spans the whole length but only removes the two short walls:
        #  the cavity between them is already empty above the standoffs)
    return p.part


def lid():
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(LID_BOTTOM_Z)):
            RectangleRounded(OUT_L, OUT_W, CORNER_R)
        extrude(amount=LID_T)
        # Pillars down to the board top.
        with BuildSketch(Plane.XY.offset(PCB_TOP_Z)):
            with Locations(*HOLES):
                Circle(PILLAR_D / 2)
        extrude(amount=COMPONENT_H)

        with Locations(Plane.XY.offset(LID_TOP_Z)):
            with Locations(*HOLES):
                CounterBoreHole(
                    radius=M2_CLEAR_D / 2,
                    counter_bore_radius=CBORE_D / 2,
                    counter_bore_depth=CBORE_DEPTH,
                    depth=LID_T + COMPONENT_H,
                )
            with Locations(DISPLAY_XY):
                Box(
                    DISPLAY_SIZE[0] + 2 * WINDOW_MARGIN,
                    DISPLAY_SIZE[1] + 2 * WINDOW_MARGIN,
                    2 * LID_T + 1,
                    mode=Mode.SUBTRACT,
                )
            with Locations(TRIMPOT_XY):
                Hole(radius=TRIMPOT_HOLE_D / 2, depth=LID_T + 0.5)
            with Locations(BUTTON_XY):
                Hole(radius=BUTTON_HOLE_D / 2, depth=LID_T + 0.5)
            with Locations(*[(sx * TERMINAL_X, y) for sx in (-1, 1) for y in TERMINAL_Y]):
                Hole(radius=TERMINAL_HOLE_D / 2, depth=LID_T + 0.5)
    return p.part


def build():
    b, l = base(), lid()
    b.label, l.label = "base", "lid"
    return {"base": b, "lid": l}


if __name__ == "__main__":
    for name, shape in build().items():
        print(name, shape.bounding_box(), shape.volume)
