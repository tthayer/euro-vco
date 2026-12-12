#!/usr/bin/env python3
"""Generate the 3U 10HP Euro VCO front panel STL + holes.json.

Source of truth for panel geometry: HOLES/LABELS below mirror README.md §3.
Coordinates in HOLES/LABELS: x from panel left edge, y from panel TOP edge (mm).

Dependencies (pip): trimesh shapely mapbox-earcut manifold3d pillow numpy
    pip install trimesh shapely mapbox-earcut manifold3d pillow numpy

Run:  python3 panel/generate_panel.py
Out:  panel/vco_10hp_panel.stl   panel/holes.json
STL axes: X = width (0..50.50), Y = height (0..128.50, bottom..top), Z = thickness.
Print flat, front face (+Z) up (Prusa Mini+ bed is 180x180 mm; the
50.5 x 128.5 mm footprint fits flat). Labels recessed 0.4 mm into +Z face.
Mounting slots/thickness measured from ~/Downloads panel templates
("12 hp panel with holes.stl" etc.) - see SLOT_*/THICK comments below.
"""
import json
import os
import sys

import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))

PANEL_W = 50.50   # 10 HP nominal 50.80 - 0.3 clearance
PANEL_H = 128.50  # 3U Doepfer standard
THICK = 2.0       # face-plate thickness per ~/Downloads templates ("12 hp panel
                  # with holes.stl" is a flat 2.0 mm slab; blank-panel templates
                  # are ~2 mm faces + rear ribs, omitted here - ribs would foul
                  # pot bodies/perfboard)
LABEL_DEPTH = 0.4

# Mounting slots per the same templates (measured): 3.2 mm wide x 7.45 mm long
# along the width, centres 7.62 mm from each side edge, 3.0 mm from top/bottom.
SLOT_W = 3.2
SLOT_L = 7.45
SLOT_INSET_X = 7.62
SLOT_INSET_Y = 3.0

# (name, x_mm_from_left, y_mm_from_top, diameter_mm, kind)
# Mounting entries are slots: diameter_mm = slot width, see SLOT_* above.
HOLES = [
    ("mount_top_left",     7.62,   3.0, SLOT_W, "mounting_slot"),
    ("mount_top_right",   42.88,   3.0, SLOT_W, "mounting_slot"),
    ("mount_bottom_left",  7.62, 125.5, SLOT_W, "mounting_slot"),
    ("mount_bottom_right",42.88, 125.5, SLOT_W, "mounting_slot"),
    ("TUNE",              25.25,  24.0, 7.2, "pot"),
    ("FINE",              25.25,  46.0, 7.2, "pot"),
    ("OCTAVE",            25.25,  64.0, 6.6, "switch"),
    ("PWM",               13.00,  82.0, 7.2, "pot"),
    ("FM_ATT",            37.50,  82.0, 7.2, "pot"),
    ("V_OCT_in",          13.00, 105.0, 6.2, "jack"),
    ("FM_in",             25.25, 105.0, 6.2, "jack"),
    ("SYNC_in",           37.50, 105.0, 6.2, "jack"),
    ("SAW_out",           13.00, 119.0, 6.2, "jack"),
    ("TRI_out",           25.25, 119.0, 6.2, "jack"),
    ("PULSE_out",         37.50, 119.0, 6.2, "jack"),
]

# (text, x_centre_mm_from_left, y_centre_mm_from_top, cap_height_mm)
LABELS = [
    ("VCO",      25.25,   7.0, 3.0),
    ("TUNE",     25.25,  36.0, 2.4),
    ("FINE",     25.25,  56.0, 2.4),
    ("OCTAVE",   25.25,  71.5, 2.4),
    ("PWM",      13.00,  91.5, 2.2),
    ("FM ATT",   37.50,  91.5, 2.2),
    ("V/OCT",    13.00,  99.0, 2.2),
    ("FM",       25.25,  99.0, 2.2),
    ("SYNC",     37.50,  99.0, 2.2),
    ("SAW",      13.00, 112.8, 2.2),
    ("TRI",      25.25, 112.8, 2.2),
    ("PULSE",    37.50, 112.8, 2.2),
]


def y_stl(y_from_top):
    return PANEL_H - y_from_top


def label_polygons(text, cx, cy_from_top, cap_h_mm):
    """Render text, return (shapely geometry in STL mm coords, pixel size)."""
    from PIL import Image, ImageDraw, ImageFont

    font_paths = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font = None
    for p in font_paths:
        if os.path.exists(p):
            try:
                font = ImageFont.truetype(p, 96)
                break
            except Exception:
                continue
    if font is None:
        font = ImageFont.load_default(size=96)

    img = Image.new("L", (1200, 240), 0)
    d = ImageDraw.Draw(img)
    d.text((10, 10), text, fill=255, font=font)
    arr = np.asarray(img)
    rows, cols = np.where(arr > 110)
    if len(rows) == 0:
        return None
    r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
    ink_h_px = r1 - r0 + 1
    px = cap_h_mm / ink_h_px  # mm per pixel; y down in image, up in STL
    # centre line in STL coords
    cy = y_stl(cy_from_top)
    # top of ink (smallest row) maps to highest STL y
    x_left = cx - (c1 - c0 + 1) * px / 2.0
    y_top = cy + ink_h_px * px / 2.0
    squares = []
    for r, c in zip(rows.tolist(), cols.tolist()):
        if r < r0 or r > r1 or c < c0 or c > c1:
            continue
        x = x_left + (c - c0) * px
        y = y_top - (r - r0 + 1) * px
        squares.append(box(x, y, x + px, y + px))
    if not squares:
        return None
    g = unary_union(squares)
    # Opening: merge corner-touching pixels, drop specks. Without this the
    # pixel-square union is full of pinch points -> non-manifold extrusions.
    g = g.buffer(px * 1.5).buffer(-px * 1.5)
    if g.is_empty:
        return g
    return g


def main():
    holes_geom = []
    for name, x, ytop, dia, kind in HOLES:
        cy = y_stl(ytop)
        if kind == "mounting_slot":
            half_flat = (SLOT_L - SLOT_W) / 2.0
            seg = LineString([(x - half_flat, cy), (x + half_flat, cy)])
            holes_geom.append(seg.buffer(SLOT_W / 2.0, quad_segs=12))
        else:
            holes_geom.append(Point(x, cy).buffer(dia / 2.0, quad_segs=12))
    poly = Polygon(box(0, 0, PANEL_W, PANEL_H).exterior.coords,
                   holes=[h.exterior.coords for h in holes_geom])
    mesh = trimesh.creation.extrude_polygon(poly, height=THICK)
    print(f"base panel: watertight={mesh.is_watertight} volume={mesh.volume:.1f} mm^3")

    # Recessed labels: extrude ink polygons through the front face, subtract.
    label_geoms = []
    for text, cx, cyt, cap_h in LABELS:
        g = label_polygons(text, cx, cyt, cap_h)
        if g is not None and not g.is_empty:
            label_geoms.append(g)
    if label_geoms:
        label_poly = unary_union(label_geoms)
        # Polygon/MultiPolygon -> extrude each part
        polys = list(label_poly.geoms) if label_poly.geom_type == "MultiPolygon" else [label_poly]
        cutters = []
        skipped = 0
        for p in polys:
            if p.is_empty or p.area < 1e-6:
                continue
            p = p.simplify(0.02, preserve_topology=True)
            if p.is_empty or p.area < 1e-6:
                continue
            m = trimesh.creation.extrude_polygon(p, height=1.2)
            if not (m.is_watertight and m.volume > 0):
                skipped += 1
                continue
            m.apply_translation([0, 0, THICK - LABEL_DEPTH])
            cutters.append(m)
        print(f"label cutter solids: {len(cutters)} kept, {skipped} skipped (non-manifold)")
        try:
            out = trimesh.boolean.difference([mesh] + cutters, engine="manifold")
            if out is not None and out.volume > 0:
                mesh = out
                print(f"labels recessed: {len(cutters)} cutter solids")
            else:
                print("WARNING: label boolean returned empty; exporting unlabeled panel")
        except Exception as e:
            print(f"WARNING: label boolean failed ({e}); exporting unlabeled panel")

    stl_path = os.path.join(HERE, "vco_10hp_panel.stl")
    mesh.export(stl_path)
    print(f"wrote {stl_path}")
    print(f"  bounds: {mesh.bounds.tolist()}")
    print(f"  watertight={mesh.is_watertight} volume={mesh.volume:.1f} mm^3 faces={len(mesh.faces)}")

    data = {
        "panel": {"width_mm": PANEL_W, "height_mm": PANEL_H, "thickness_mm": THICK,
                  "format": "3U 10HP"},
        "coordinate_origin": "x = mm from panel left edge, y = mm from panel top edge, front face view",
        "holes": [
            {"name": n, "x_mm": x, "y_mm_from_top": y,
             "diameter_mm": d, "kind": k,
             **({"slot_length_mm": SLOT_L, "slot_width_mm": SLOT_W,
                "slot_axis": "x"} if k == "mounting_slot" else {})}
            for (n, x, y, d, k) in HOLES
        ],
        "labels": [
            {"text": t, "x_centre_mm": x, "y_centre_mm_from_top": y, "cap_height_mm": h}
            for (t, x, y, h) in LABELS
        ],
    }
    with open(os.path.join(HERE, "holes.json"), "w") as f:
        json.dump(data, f, indent=2)
    print("wrote holes.json")


if __name__ == "__main__":
    main()
