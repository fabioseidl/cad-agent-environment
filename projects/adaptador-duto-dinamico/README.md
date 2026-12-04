# Adaptador de Duto Aerodinâmico (AC Portátil HQ 8500 - 150 mm)

Status: built

## Brief

Modular 3-piece aerodynamic duct adapter for a portable air conditioner (HQ 8500, 150 mm exhaust hose), ported from the user-supplied OpenSCAD design:

1. **Módulo 1 (`modulo-1-mangueira`)**: Entry collar with counter-clockwise (left-hand) internal helical thread for a 150 mm corrugated AC hose, entry chamfer, 90° smooth transition curve into a flattened 250 × 60 mm oval section, and reinforced female modular socket.
2. **Módulo 2 (`modulo-2-central`)**: Straight flattened central section (250 mm wide × 60 mm tall × 80 mm long) with 12 mm male modular tenons on both ends.
3. **Módulo 3 (`modulo-3-janela`)**: Reinforced female modular socket, 90° smooth transition curve back to round, and tapered smooth male spigot (149.65 mm OD) that inserts into a 150 mm window kit port.

Intended material: **PETG** (or ABS/ASA for heat resistance on AC exhaust), 2.4 mm nominal wall thickness.

## Source material

| File | What it shows | Measurements taken from it |
| ---- | ------------- | -------------------------- |
| `reference/adaptador-duto-dinamico.scad` | Original OpenSCAD parametric script provided by the user | All driving dimensions, thread pitch/depth, clearances, and modular joint geometry |

## Dimensions

| Parameter | Value (mm) | Source | Confidence |
| --------- | ---------- | ------ | ---------- |
| `ALTURA_ACHATADA` | 60.0 | User OpenSCAD (`altura_achatada`) | Stated |
| `LARGURA_ACHATADA` | 250.0 | User OpenSCAD (`largura_achatada`) | Stated |
| `COMP_CENTRO` | 80.0 | User OpenSCAD (`comp_centro`) | Stated |
| `RAIO_CANTO_OVAL` | 25.0 | User OpenSCAD (`raio_canto_oval`) | Stated |
| `ESPESSURA_PAREDE` | 2.4 | User OpenSCAD (`espessura_parede`) | Stated |
| `DIAM_MANGUEIRA_EXT` | 151.5 | User OpenSCAD (`diam_mangueira_ext`) | Stated |
| `PASSO_ROSCA` | 8.0 | User OpenSCAD (`passo_rosca`) | Stated |
| `PROF_ROSCA` | 1.6 | User OpenSCAD (`prof_rosca`) | Stated |
| `COMP_BOCAL_MANGUEIRA` | 38.0 | User OpenSCAD (`comp_bocal_mangueira`) | Stated |
| `DIAM_JANELA_INTERNO` | 150.0 | User OpenSCAD (`diam_janela_interno`) | Stated (verify on window kit) |
| `FOLGA_JANELA` | 0.35 | User OpenSCAD (`folga_janela`) | Stated |
| `COMP_ENCAIXE_JANELA` | 35.0 | User OpenSCAD (`comp_encaixe_janela`) | Stated |
| `COMP_TRANSICAO` | 160.0 | User OpenSCAD (`comp_transicao`) | Stated |
| `DESLOCAMENTO_Z` | 50.0 | User OpenSCAD (`deslocamento_z`) | Stated |
| `COMP_ENCAIXE_MOD` | 12.0 | User OpenSCAD (`comp_encaixe_mod`) | Stated |
| `FOLGA_ENCAIXE_MOD` | 0.25 | User OpenSCAD (`folga_encaixe_mod`) | Stated |

## Assumptions and open questions

- Confirm the actual inner diameter of the window kit port (`DIAM_JANELA_INTERNO`, currently 150.0 mm) with calipers before final print.
- Modules are exported in their **assembled** coordinate frame (consistent with repo convention for multi-part assemblies). For 3D printing, orient each STL on the slicer bed:
  - `modulo-1-mangueira`: threaded collar rim down (rotate 180° around X).
  - `modulo-2-central`: standing vertically along X (rotate 90° around Y) — prints support-free.
  - `modulo-3-janela`: window spigot rim down (already oriented along -Z).

## Design decisions

Three geometric issues in the draft OpenSCAD script were corrected in the build123d port while keeping every parameter identical:

1. **Flattened profile orientation**: In the OpenSCAD draft, `perfil_hibrido` placed `largura_achatada` (250 mm) along local X and `altura_achatada` (60 mm) along local Y, so `rotate([0, 90, 0])` made the duct 250 mm tall in Z and 60 mm wide in Y. In `model.py`, the flattened duct is 250 mm wide along Y and 60 mm tall along Z, matching the comments (`altura_achatada = 60`, `deslocamento_z = 50`).
2. **90° transition path & tangent alignment**: In the OpenSCAD draft, `duto_curvo_transicao` started horizontal at `t=0` (90° off from the vertical cylindrical collar) and ended vertical at `t=1` (90° off from the horizontal flange). In `model.py`, the B-Rep loft starts in the XY plane tangent to the vertical collar (`z = 0`) and transitions smoothly into the YZ plane tangent to the horizontal flattened duct (`x = COMP_TRANSICAO`, `z = ±DESLOCAMENTO_Z`) without inner-bend self-intersection.
3. **Modular socket mating in assembly**: `modulo-1-mangueira` and `modulo-3-janela` are positioned so their 12 mm female sockets seat cleanly over `modulo-2-central`'s 12 mm male tenons (zero overlap with the central body).
4. **True B-Rep helical thread**: The left-hand internal hose thread (`PASSO_ROSCA = 8.0 mm`, `PROF_ROSCA = 1.6 mm`) is swept along a `build123d` `Helix` rather than faceted linear-extrude slices.

## Changelog

- Initial port from `reference/adaptador-duto-dinamico.scad` to parametric `build123d` 3-module assembly.
