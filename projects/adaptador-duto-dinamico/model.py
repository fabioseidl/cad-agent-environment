"""Adaptador de Duto Aerodinamico - Ar Condicionado Portatil HQ 8500 (150 mm).

3-module parametric build123d assembly ported from
reference/adaptador-duto-dinamico.scad:
  * modulo-1-mangueira : threaded hose entry collar (left-hand helical thread),
                         90-deg round-to-flat transition, female modular socket
  * modulo-2-central   : straight 250 x 60 x 80 mm flattened duct with male
                         modular tenons on both ends
  * modulo-3-janela    : female modular socket, 90-deg flat-to-round transition,
                         tapered smooth male spigot for a 150 mm window kit

Coordinates (assembled position, as rendered):
  * modulo-2-central centered at the origin, airflow along X
  * flattened duct width (250 mm) along Y, height (60 mm) along Z
  * modulo-1-mangueira at -X with hose inlet pointing +Z
  * modulo-3-janela at +X with window spigot pointing -Z

Print orientations (rotate in slicer):
  * modulo-1-mangueira : threaded collar rim down (rotate 180 deg around X)
  * modulo-2-central   : standing vertically along X (rotate 90 deg around Y)
  * modulo-3-janela    : window spigot rim down (already pointing -Z)

Build with:  .agents/tools/cad build adaptador-duto-dinamico
"""

import math
from build123d import *  # noqa: F403

# --- 1. Central flattened duct parameters (mm) ------------------------------
ALTURA_ACHATADA = 60.0        # Height of flattened section (along Z)
LARGURA_ACHATADA = 250.0      # Width of flattened section (along Y)
COMP_CENTRO = 80.0            # Length of straight central section (along X)
RAIO_CANTO_OVAL = 25.0        # Corner radius of flattened section
ESPESSURA_PAREDE = 2.4        # Nominal wall thickness (PETG/ABS/ASA)

# --- 2. Hose thread parameters (Modulo 1 - Inlet) ---------------------------
DIAM_MANGUEIRA_EXT = 151.5    # Outer diameter of hose spiral (150 mm + clearance)
PASSO_ROSCA = 8.0             # Thread pitch (standard 8 mm AC hose)
PROF_ROSCA = 1.6              # Thread ridge depth
COMP_BOCAL_MANGUEIRA = 38.0   # Depth of threaded collar
SENTIDO_ANTI_HORARIO = True   # Left-hand (CCW) universal portable AC hose thread

# --- 3. Window adapter parameters (Modulo 3 - Outlet) -----------------------
DIAM_JANELA_INTERNO = 150.0   # Inner diameter of window kit round port
FOLGA_JANELA = 0.35           # Clearance for snug fit (male OD = 149.65 mm)
COMP_ENCAIXE_JANELA = 35.0    # Length of smooth male spigot
TAPER_JANELA = 0.4            # Lead-in diameter taper at tip of spigot

# --- 4. Transition curves & modular joints ----------------------------------
COMP_TRANSICAO = 160.0        # Horizontal length of 90-deg transition curve
DESLOCAMENTO_Z = 50.0         # Vertical drop/rise of transition curve
COMP_ENCAIXE_MOD = 12.0       # Depth of male-female modular socket
FOLGA_ENCAIXE_MOD = 0.25      # Glue clearance per side on modular socket
FLANGE_REFORCO = 1.6          # Radial reinforcement thickness on female socket

# --- Loft resolution --------------------------------------------------------
LOFT_STATIONS = 13            # Number of B-Rep loft cross-sections (smooth NURBS)

# --- Derived dimensions -----------------------------------------------------
DIAM_EXT_BOCAL = DIAM_MANGUEIRA_EXT + 2 * ESPESSURA_PAREDE
DIAM_PONTA_MACHO = DIAM_JANELA_INTERNO - FOLGA_JANELA
DIAM_EXT_JANELA = DIAM_PONTA_MACHO + 2 * ESPESSURA_PAREDE
R_ROSCA_MENOR = DIAM_MANGUEIRA_EXT / 2 - PROF_ROSCA


def _hybrid_dims(t: float, diam_base: float, offset_r: float = 0.0):
    """Return (height_u, width_v, corner_r) for smoothstep parameter t in [0, 1]."""
    s = t * t * (3.0 - 2.0 * t)
    h = diam_base + (ALTURA_ACHATADA - diam_base) * s + 2.0 * offset_r
    w = diam_base + (LARGURA_ACHATADA - diam_base) * s + 2.0 * offset_r
    r = (diam_base / 2.0) + (RAIO_CANTO_OVAL - diam_base / 2.0) * s + offset_r
    r_safe = max(0.2, min(r, min(h, w) / 2.0))
    return h, w, r_safe


def _rounded_rect_points(h: float, w: float, r: float, n_pts: int = 48):
    """Sample n_pts uniformly by arc-length around a rounded rectangle (h along u, w along v).

    Starts at (+h/2, 0) and proceeds CCW. Degenerates smoothly to an exact circle
    when h == w == 2*r, keeping 1 smooth closed edge at every loft station.
    """
    hu = max(0.0, h / 2.0 - r)
    hv = max(0.0, w / 2.0 - r)
    arc_len = 0.5 * math.pi * r

    # 8 perimeter segments starting at (+h/2, 0) going CCW:
    # (length, evaluator(frac) -> (u, v))
    segs = [
        (hv, lambda f: (h / 2.0, f * hv)),
        (arc_len, lambda f: (hu + r * math.cos(f * math.pi / 2), hv + r * math.sin(f * math.pi / 2))),
        (2 * hu, lambda f: (hu - f * 2 * hu, w / 2.0)),
        (arc_len, lambda f: (-hu + r * math.cos(math.pi / 2 + f * math.pi / 2), hv + r * math.sin(math.pi / 2 + f * math.pi / 2))),
        (2 * hv, lambda f: (-h / 2.0, hv - f * 2 * hv)),
        (arc_len, lambda f: (-hu + r * math.cos(math.pi + f * math.pi / 2), -hv + r * math.sin(math.pi + f * math.pi / 2))),
        (2 * hu, lambda f: (-hu + f * 2 * hu, -w / 2.0)),
        (arc_len, lambda f: (hu + r * math.cos(1.5 * math.pi + f * math.pi / 2), -hv + r * math.sin(1.5 * math.pi + f * math.pi / 2))),
        (hv, lambda f: (h / 2.0, -hv + f * hv)),
    ]
    total = sum(L for L, _ in segs)

    pts = []
    for k in range(n_pts):
        d = (k / n_pts) * total
        acc = 0.0
        for L, fn in segs:
            if L > 1e-9 and d <= acc + L + 1e-9:
                frac = min(1.0, max(0.0, (d - acc) / L))
                pts.append(fn(frac))
                break
            acc += L
    return pts


def _hybrid_wire(plane: Plane, t: float, diam_base: float, offset_r: float = 0.0) -> Wire:
    """Create a smooth periodic Spline Wire on `plane` for station `t`."""
    h, w, r = _hybrid_dims(t, diam_base, offset_r)
    pts_2d = _rounded_rect_points(h, w, r, n_pts=48)
    pts_3d = [plane.from_local_coords((u, v, 0.0)) for u, v in pts_2d]
    return Wire(Spline(pts_3d, periodic=True))


def _flat_profile_face(plane: Plane, offset_r: float = 0.0) -> Face:
    """Create a flattened duct cross-section Face (height along local X, width along local Y)."""
    h, w, r_safe = _hybrid_dims(1.0, 150.0, offset_r)
    with BuildSketch(plane) as sk:
        RectangleRounded(h, w, min(r_safe, min(h, w) / 2.0 - 0.01))
    return sk.sketch.faces()[0]


def _transition_shell(direcao: int, diam_boca: float) -> Solid:
    """Build a hollow 90-deg B-Rep transition duct with uniform ESPESSURA_PAREDE walls.

    Uses true 3D B-Rep shelling (offset) on the smooth periodic-spline loft,
    leaving both planar end faces open.
    """
    wires = []
    for i in range(LOFT_STATIONS):
        t = i / (LOFT_STATIONS - 1)
        theta = t * (math.pi / 2.0)
        x = COMP_TRANSICAO * (1.0 - math.cos(theta))
        z = direcao * DESLOCAMENTO_Z * math.sin(theta)

        # Lag tilt angle slightly at start so inner-bend edge stays monotonic
        # and never self-intersects despite DESLOCAMENTO_Z < diam_boca / 2.
        alpha = (math.pi / 2.0) * (t ** 1.6)
        ca, sa = math.cos(alpha), math.sin(alpha)

        if direcao < 0:
            x_dir = (ca, 0.0, sa)
            z_dir = (-sa, 0.0, ca)
        else:
            x_dir = (ca, 0.0, -sa)
            z_dir = (sa, 0.0, ca)

        plane = Plane(origin=(x, 0.0, z), x_dir=x_dir, z_dir=z_dir)
        wires.append(_hybrid_wire(plane, t, diam_boca, offset_r=0.0))

    outer_loft = Solid.make_loft(wires)
    end_faces = [f for f in outer_loft.faces() if f.geom_type == GeomType.PLANE]
    return offset(outer_loft, amount=-ESPESSURA_PAREDE, openings=end_faces)


def _female_socket_flange(z_center: float) -> Solid:
    """Reinforced female modular socket at x in [COMP_TRANSICAO, COMP_TRANSICAO + COMP_ENCAIXE_MOD].

    Includes a 2 mm collar lap onto the transition duct (x in [COMP_TRANSICAO - 2, COMP_TRANSICAO])
    whose inner face (-0.95 mm) sits cleanly inside the duct's 2.4 mm wall, avoiding coplanar faces.
    """
    lap = 2.0
    p_outer = Plane(
        origin=(COMP_TRANSICAO - lap, 0.0, z_center),
        x_dir=(0.0, 0.0, 1.0),
        z_dir=(1.0, 0.0, 0.0),
    )
    outer = extrude(_flat_profile_face(p_outer, FLANGE_REFORCO), amount=COMP_ENCAIXE_MOD + lap)

    p_cut = Plane(
        origin=(COMP_TRANSICAO - lap - 0.5, 0.0, z_center),
        x_dir=(0.0, 0.0, 1.0),
        z_dir=(1.0, 0.0, 0.0),
    )
    socket_cut = extrude(
        _flat_profile_face(p_cut, -ESPESSURA_PAREDE / 2 + FOLGA_ENCAIXE_MOD),
        amount=COMP_ENCAIXE_MOD + lap + 1.5,
    )
    return outer - socket_cut


def _hose_thread_groove() -> Solid:
    """Create a 45-deg trapezoidal helical groove solid confined to the collar bore.

    Trapezoidal 45-deg flanks match corrugated AC hose spirals, print without
    supports on FDM, and triangulate cleanly for 3MF/STL export.
    """
    z_start = -PASSO_ROSCA * 0.25
    helix_h = COMP_BOCAL_MANGUEIRA + PASSO_ROSCA * 0.75
    helix = Helix(
        pitch=PASSO_ROSCA,
        height=helix_h,
        radius=R_ROSCA_MENOR,
        center=(0.0, 0.0, z_start),
        lefthand=SENTIDO_ANTI_HORARIO,
    )

    overlap = 0.8
    r_in = R_ROSCA_MENOR - overlap
    r_out = R_ROSCA_MENOR + PROF_ROSCA
    half_root = 0.8
    half_base = half_root + (r_out - r_in)  # 45-deg flanks

    profile_plane = Plane(
        origin=(0.0, 0.0, z_start),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, -1.0, 0.0),
    )
    with BuildSketch(profile_plane) as sk:
        Polygon(
            (r_in, -half_base),
            (r_out, -half_root),
            (r_out, half_root),
            (r_in, half_base),
        )
    groove = sweep(sk.sketch.faces()[0], path=helix, binormal=Axis.Z)

    # Clip cleanly inside the threaded zone [0.5, COMP_BOCAL_MANGUEIRA - 3.0] so
    # the helix never touches the z=0 duct seam or the 2 mm entry chamfer at z=36.
    clip_h = COMP_BOCAL_MANGUEIRA - 3.5
    clip = Pos(0, 0, 0.5 + clip_h / 2) * Cylinder(
        radius=DIAM_EXT_BOCAL, height=clip_h
    )
    return (Rot(0, 0, 37) * groove) & clip


def build_modulo_1_mangueira():
    """Module 1: Threaded hose inlet + 90-deg transition + female modular socket."""
    duct_shell = _transition_shell(-1, DIAM_EXT_BOCAL)

    # Collar sits on z in [0, COMP_BOCAL_MANGUEIRA] with a +0.3 mm radial lip so its
    # outer cylinder never grazes the spline loft at z=0; an inner lap ring (OD/2 - 1.0)
    # extends 1.5 mm into duct_shell's wall for a clean watertight union.
    collar = Pos(0, 0, COMP_BOCAL_MANGUEIRA / 2) * Cylinder(
        radius=DIAM_EXT_BOCAL / 2 + 0.3, height=COMP_BOCAL_MANGUEIRA
    )
    inner_lap = Pos(0, 0, -0.5) * Cylinder(
        radius=DIAM_EXT_BOCAL / 2 - 1.0, height=2.0
    )
    bore = Pos(0, 0, (COMP_BOCAL_MANGUEIRA - 2.0) / 2) * Cylinder(
        radius=R_ROSCA_MENOR, height=COMP_BOCAL_MANGUEIRA + 4.0
    )
    thread_groove = _hose_thread_groove()
    entry_chamfer = Pos(0, 0, COMP_BOCAL_MANGUEIRA - 2.0 + 1.1) * Cone(
        bottom_radius=R_ROSCA_MENOR,
        top_radius=(DIAM_MANGUEIRA_EXT + 1.5) / 2,
        height=2.2,
    )
    collar_hollow = (collar + inner_lap) - bore - thread_groove - entry_chamfer

    flange_hollow = _female_socket_flange(-DESLOCAMENTO_Z)
    return duct_shell + collar_hollow + flange_hollow


def build_modulo_2_central():
    """Module 2: Straight 250 x 60 x 80 mm flattened duct with male tenons on both ends."""
    mid_plane = Plane(origin=(0.0, 0.0, 0.0), x_dir=(0.0, 0.0, 1.0), z_dir=(1.0, 0.0, 0.0))

    outer_body = extrude(
        _flat_profile_face(mid_plane, 0.0), amount=COMP_CENTRO / 2, both=True
    )

    tenon_r = extrude(
        _flat_profile_face(
            Plane(origin=(COMP_CENTRO / 2, 0.0, 0.0), x_dir=(0.0, 0.0, 1.0), z_dir=(1.0, 0.0, 0.0)),
            -ESPESSURA_PAREDE / 2,
        ),
        amount=COMP_ENCAIXE_MOD,
    )
    tenon_l = extrude(
        _flat_profile_face(
            Plane(origin=(-COMP_CENTRO / 2, 0.0, 0.0), x_dir=(0.0, 0.0, 1.0), z_dir=(-1.0, 0.0, 0.0)),
            -ESPESSURA_PAREDE / 2,
        ),
        amount=COMP_ENCAIXE_MOD,
    )

    inner_cut = extrude(
        _flat_profile_face(mid_plane, -ESPESSURA_PAREDE),
        amount=COMP_CENTRO / 2 + COMP_ENCAIXE_MOD + 2.0,
        both=True,
    )

    return outer_body + tenon_l + tenon_r - inner_cut


def build_modulo_3_janela():
    """Module 3: Female modular socket + 90-deg transition + tapered smooth window spigot."""
    duct_shell = _transition_shell(+1, DIAM_EXT_JANELA)

    spigot = Pos(0, 0, -COMP_ENCAIXE_JANELA / 2) * Cone(
        bottom_radius=(DIAM_PONTA_MACHO - TAPER_JANELA) / 2,
        top_radius=DIAM_PONTA_MACHO / 2,
        height=COMP_ENCAIXE_JANELA,
    )
    # 2.4 mm step ring bridging spigot (OD 149.65) into duct_shell wall (ID 149.65, OD 154.45).
    # Outer radius sits 1.0 mm inside duct_shell OD to avoid tangent spline/cylinder seam.
    step_ring = Pos(0, 0, (ESPESSURA_PAREDE - 0.5) / 2) * Cylinder(
        radius=DIAM_EXT_JANELA / 2 - 1.0, height=ESPESSURA_PAREDE + 0.5
    )
    spigot_bore = Pos(0, 0, (-COMP_ENCAIXE_JANELA + ESPESSURA_PAREDE) / 2) * Cylinder(
        radius=(DIAM_PONTA_MACHO - 2 * ESPESSURA_PAREDE) / 2,
        height=COMP_ENCAIXE_JANELA + ESPESSURA_PAREDE + 2.0,
    )
    spigot_hollow = (spigot + step_ring) - spigot_bore

    flange_hollow = _female_socket_flange(DESLOCAMENTO_Z)
    return duct_shell + spigot_hollow + flange_hollow


def build():
    # Position modules in their mated assembled state around modulo-2-central.
    # modulo-2-central spans x in [-40, +40] with male tenons at [-52, -40] and [+40, +52].
    # modulo-1 female socket (local x in [160, 172], z=-50) mates onto [-52, -40], z=0.
    offset_x = COMP_CENTRO / 2 + COMP_ENCAIXE_MOD + COMP_TRANSICAO

    m1 = Pos(-offset_x, 0.0, DESLOCAMENTO_Z) * build_modulo_1_mangueira()
    m2 = build_modulo_2_central()
    m3 = Pos(offset_x, 0.0, -DESLOCAMENTO_Z) * Rot(0, 0, 180) * build_modulo_3_janela()

    m1.label = "modulo-1-mangueira"
    m2.label = "modulo-2-central"
    m3.label = "modulo-3-janela"

    return {
        "modulo-1-mangueira": m1,
        "modulo-2-central": m2,
        "modulo-3-janela": m3,
    }


if __name__ == "__main__":
    parts = build()
    for name, shape in parts.items():
        print(name, shape.bounding_box(), f"vol={shape.volume:.1f}", f"valid={shape.is_valid}")
