#!/usr/bin/env python3
"""Generate perfboard layout (top + underside) and machine-readable link list.

Board: 15 x 41 holes, 2.54 mm pitch (35.6 x 101.6 mm hole span; cut a
~38 x 105 mm piece of plain perfboard, holes are isolated - no copper
traces. All inter-pad connections are the underside wire links listed in
perfboard_layout.json / drawn in perfboard_underside.svg).

Coordinates: col 1..15 (left->right), row 1..41 (top->bottom), viewed from
the component (top) side. Underside view is mirrored in X.

Run: python3 perfboard/generate_perfboard.py   (stdlib only)
Out: perfboard/perfboard_top.svg, perfboard/perfboard_underside.svg,
     perfboard/perfboard_layout.json
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS, PITCH = 15, 41, 2.54

# --- component placement -------------------------------------------------
# pads: (pad_name, col, row, net)
COMPONENTS = [
    # power, top zone
    ("D5", "D", "1N5817", [("a", 8, 2, "+12H"), ("k", 10, 2, "+12P")]),
    ("D6", "D", "1N5817", [("k", 8, 3, "-12H"), ("a", 10, 3, "-12P")]),
    ("C5", "CE", "10uF", [("+", 12, 2, "+12P"), ("-", 14, 2, "GND")]),
    ("C6", "CE", "10uF", [("-", 12, 4, "-12P"), ("+", 14, 4, "GND")]),
    ("C7", "C", "100nF", [("a", 8, 5, "+12P"), ("b", 10, 5, "GND")]),
    ("C8", "C", "100nF", [("a", 8, 6, "-12P"), ("b", 10, 6, "GND")]),
    ("U4", "REG", "78L05", [("IN", 11, 5, "+12P"), ("GND", 12, 5, "GND"), ("OUT", 13, 5, "+5")]),
    ("U5", "REG", "79L05", [("GND", 11, 7, "GND"), ("IN", 12, 7, "-12P"), ("OUT", 13, 7, "-5")]),
    ("C12", "CE", "10uF", [("+", 8, 7, "+12P"), ("-", 9, 7, "GND")]),
    ("C13", "C", "100nF", [("a", 8, 8, "+12P"), ("b", 9, 8, "GND")]),
    ("C14", "CE", "10uF", [("-", 11, 9, "GND"), ("+", 13, 9, "+5")]),
    ("C15", "C", "100nF", [("a", 15, 7, "+5"), ("b", 15, 8, "GND")]),
    ("C16", "CE", "10uF", [("+", 8, 9, "GND"), ("-", 10, 9, "-12P")]),
    ("C17", "C", "100nF", [("a", 8, 10, "-12P"), ("b", 9, 10, "GND")]),
    ("C18", "CE", "10uF", [("+", 12, 10, "GND"), ("-", 13, 10, "-5")]),
    ("C19", "C", "100nF", [("a", 15, 9, "-5"), ("b", 15, 10, "GND")]),
    # U1 core zone
    ("Q1", "Q", "2N3904*", [("E", 9, 11, "EMIT"), ("B", 10, 11, "BB"), ("C", 11, 11, "INTN")]),
    ("RT1", "RT", "2k multi", [("t1", 13, 11, "vc_sum"), ("t3", 15, 11, "GND"), ("w", 14, 12, "BB")]),
    ("R7", "R", "1M", [("a", 8, 12, "+12P"), ("b", 10, 12, "INTN")]),
    ("R12", "R", "1M", [("a", 13, 12, "dc_saw"), ("b", 15, 12, "COMPIN")]),
    ("Q2", "Q", "2N3904*", [("E", 9, 13, "EMIT"), ("B", 10, 13, "GND"), ("C", 11, 13, "SAWC")]),
    ("R13", "R", "1M", [("a", 13, 13, "EMIT"), ("b", 15, 13, "FMATT_WIPER")]),
    ("C2", "CF", "2n2 film", [("a", 9, 14, "SAWC"), ("b", 11, 14, "+12P")]),
    ("R9", "R", "10k", [("a", 1, 14, "+12P"), ("b", 2, 14, "THR")]),
    ("R6", "R", "2k tempco*", [("a", 12, 15, "SUM"), ("b", 14, 15, "vc_sum")]),
    ("C1", "CF", "1nF", [("a", 8, 15, "INTN"), ("b", 10, 15, "INT_OUT")]),
    ("R14", "R", "4k7", [("a", 8, 16, "SYNC_TIP"), ("b", 10, 16, "MID_SYNC")]),
    ("R10", "R", "10k", [("a", 1, 16, "THR"), ("b", 2, 16, "GND")]),
    ("R8", "R", "10k", [("a", 8, 17, "EMIT"), ("b", 10, 17, "INT_OUT")]),
    ("R11", "R", "22k", [("a", 1, 18, "COMPOUT"), ("b", 2, 18, "THR")]),
    ("C3", "C", "10nF", [("a", 12, 18, "MID_SYNC"), ("b", 14, 18, "COMPOUT")]),
    ("C9", "C", "100nF", [("a", 8, 19, "+12P"), ("b", 10, 19, "GND")]),
    ("RT2", "RT", "2k multi", [("t1", 8, 20, "COMPOUT"), ("t3", 10, 20, "RESET_MID"), ("w", 9, 21, "RESET_MID")]),
    ("D1", "D", "1N4148", [("a", 12, 20, "RESET_MID"), ("k", 14, 20, "MID12")]),
    ("D2", "D", "1N4148", [("a", 12, 21, "MID12"), ("k", 14, 21, "SAWC")]),
    ("R1", "R", "100k 0.1%", [("a", 2, 19, "SUM"), ("b", 2, 21, "VOCT_IN")]),
    ("R2", "R", "220k", [("a", 4, 19, "SUM"), ("b", 4, 21, "TUNE_WIPER")]),
    ("R3", "R", "2M2", [("a", 6, 19, "SUM"), ("b", 6, 21, "FINE_WIPER")]),
    ("R4", "R", "499k 0.1%", [("a", 8, 21, "SUM"), ("b", 10, 21, "SW_A")]),
    ("R5", "R", "499k 0.1%", [("a", 12, 22, "SUM"), ("b", 14, 22, "SW_B")]),
    # U2 zone
    ("R15", "R", "10k", [("a", 8, 22, "dc_saw"), ("b", 10, 22, "U2A_M")]),
    ("R16", "R", "20k", [("a", 12, 23, "U2A_OUT"), ("b", 14, 23, "U2A_M")]),
    ("R31", "R", "22k", [("a", 8, 24, "+12P"), ("b", 10, 24, "VREFSAW")]),
    ("R17", "R", "1k", [("a", 12, 24, "U2A_OUT"), ("b", 14, 24, "SAW_OUT")]),
    ("R26", "R", "10k", [("a", 8, 26, "ABSOUT"), ("b", 10, 26, "ABSIN")]),
    ("R25", "R", "10k", [("a", 12, 26, "ABSOUT"), ("b", 14, 26, "ABSIN")]),
    ("D4", "D", "1N4148", [("a", 8, 27, "X"), ("k", 10, 27, "U2Cp")]),
    ("C20", "C", "100nF", [("a", 12, 27, "VREFSAW"), ("b", 14, 27, "GND")]),
    ("D3", "D", "1N4148", [("a", 8, 28, "ABSOUT"), ("k", 10, 28, "X")]),
    ("C4", "C", "47pF", [("a", 12, 28, "X"), ("b", 14, 28, "ABSOUT")]),
    ("R32", "R", "18k", [("a", 8, 29, "VREFSAW"), ("b", 10, 29, "GND")]),
    ("R27", "R", "10k", [("a", 12, 29, "U2Cp"), ("b", 14, 29, "VCEN_BUF")]),
    ("C10", "C", "100nF", [("a", 8, 30, "+12P"), ("b", 10, 30, "GND")]),
    ("R35", "R", "8k7", [("a", 12, 30, "+12P"), ("b", 14, 30, "VREFTRI")]),
    ("R28", "R", "10k", [("a", 8, 31, "ABSOUT"), ("b", 10, 31, "U2D_M")]),
    ("R29", "R", "40k", [("a", 12, 31, "TRI_OUTNODE"), ("b", 14, 31, "U2D_M")]),
    ("R36", "R", "18k", [("a", 12, 32, "VREFTRI"), ("b", 14, 32, "GND")]),
    ("C22", "C", "100nF", [("a", 8, 32, "VREFTRI"), ("b", 10, 32, "GND")]),
    ("R30", "R", "1k", [("a", 8, 34, "TRI_OUTNODE"), ("b", 10, 34, "TRI_OUT")]),
    # U3 zone
    ("R18", "R", "10k", [("a", 8, 33, "PWM_WIPER"), ("b", 10, 33, "U3A_M")]),
    ("R19", "R", "10k", [("a", 12, 33, "VTHPWM"), ("b", 14, 33, "U3A_M")]),
    ("R37", "R", "10k", [("a", 8, 35, "+12P"), ("b", 10, 35, "PWMREF")]),
    ("C23", "C", "100nF", [("a", 12, 35, "PWMREF"), ("b", 14, 35, "GND")]),
    ("R20", "R", "1M", [("a", 12, 36, "COMP"), ("b", 14, 36, "VTHPWM")]),
    ("R38", "R", "10k", [("a", 8, 37, "PWMREF"), ("b", 10, 37, "GND")]),
    ("R33", "R", "12k", [("a", 12, 37, "+12P"), ("b", 14, 37, "VCEN")]),
    ("C11", "C", "100nF", [("a", 8, 38, "+12P"), ("b", 10, 38, "GND")]),
    ("R34", "R", "12k", [("a", 12, 39, "VCEN"), ("b", 14, 39, "GND")]),
    ("C21", "C", "100nF", [("a", 8, 39, "VCEN"), ("b", 10, 39, "GND")]),
    ("R21", "R", "20k", [("a", 8, 40, "COMP"), ("b", 10, 40, "U3C_M")]),
    ("R22", "R", "10k", [("a", 12, 40, "-5"), ("b", 14, 40, "U3C_M")]),
    ("R23", "R", "10k", [("a", 8, 41, "PULSE_OUTNODE"), ("b", 10, 41, "U3C_M")]),
    ("R24", "R", "1k", [("a", 12, 41, "PULSE_OUTNODE"), ("b", 14, 41, "PULSE_OUT")]),
]

# DIP-14 sockets: (ref, top_row) left col 3 pins1-7 downward, right col 6 pins8-14 upward
SOCKETS = [("U1", 11), ("U2", 22), ("U3", 32)]
SOCKET_NETS = {
    "U1": {1: "dc_saw", 2: "dc_saw", 3: "SAWC", 4: "+12P", 5: "THR", 6: "COMPIN",
           7: "COMPOUT", 8: "vc_sum", 9: "SUM", 10: "GND", 11: "-12P", 12: "GND",
           13: "INTN", 14: "INT_OUT"},
    "U2": {1: "U2A_OUT", 2: "U2A_M", 3: "VREFSAW", 4: "+12P", 5: "dc_saw", 6: "ABSOUT",
           7: "X", 8: "ABSOUT", 9: "ABSIN", 10: "U2Cp", 11: "-12P", 12: "VREFTRI",
           13: "U2D_M", 14: "TRI_OUTNODE"},
    "U3": {1: "VTHPWM", 2: "U3A_M", 3: "PWMREF", 4: "+12P", 5: "dc_saw", 6: "VTHPWM",
           7: "COMP", 8: "PULSE_OUTNODE", 9: "U3C_M", 10: "GND", 11: "-12P", 12: "VCEN",
           13: "VCEN_BUF", 14: "VCEN_BUF"},
}

# JPWR 2x5: bottom row(row2) cols2-6 = pins1-5, top row(row1) cols6-2 = pins6-10
JPWR_PADS = []
for col, pin, net in [(2, 1, "-12H"), (3, 2, "-12H"), (4, 3, "GND"), (5, 4, "GND"), (6, 5, "GND")]:
    JPWR_PADS.append((f"{pin}", col, 2, net))
for col, pin, net in [(6, 6, "GND"), (5, 7, "GND"), (4, 8, "GND"), (3, 9, "+12H"), (2, 10, "+12H")]:
    JPWR_PADS.append((f"{pin}", col, 1, net))

# extra single pads (panel-wire landings / taps / test point)
TAPS = [
    ("TAP_12P_PANEL", 15, 14, "+12P"), ("TAP_N12P_PANEL", 15, 17, "-12P"),
    ("TAP_GND_U1", 15, 20, "GND"), ("SW_COMMON", 15, 19, "SUM"),
    ("P4_GNDEND", 15, 16, "GND"), ("TP_SAW", 15, 15, "dc_saw"),
    ("TAP_GND_U2", 15, 25, "GND"), ("TAP_5P_PANEL", 15, 34, "+5"),
    ("TAP_N5_PANEL", 15, 37, "-5"), ("TAP_GND_U3", 15, 39, "GND"),
    ("P3_GNDEND", 15, 36, "GND"), ("TAP_12P_PANEL2", 15, 21, "+12P"),
]

PANEL_WIRES = [
    ("P1 TUNE end A (CW)", "+12P", "TAP_12P_PANEL (15,14)"),
    ("P1 TUNE end B (CCW)", "-12P", "TAP_N12P_PANEL (15,17)"),
    ("P1 TUNE wiper", "TUNE_WIPER", "R2.b (4,21)"),
    ("P2 FINE end A (CW)", "+12P", "TAP_12P_PANEL (15,14)"),
    ("P2 FINE end B (CCW)", "-12P", "TAP_N12P_PANEL (15,17)"),
    ("P2 FINE wiper", "FINE_WIPER", "R3.b (6,21)"),
    ("P3 PWM +5 end", "+5", "TAP_5P_PANEL (15,34)"),
    ("P3 PWM GND end", "GND", "P3_GNDEND (15,36)"),
    ("P3 PWM wiper", "PWM_WIPER", "R18.a (8,33)"),
    ("P4 FMATT wiper", "FMATT_WIPER", "R13.b (15,13)"),
    ("P4 FMATT GND end", "GND", "P4_GNDEND (15,16)"),
    ("J2 FM tip", "(to P4 lug on panel only)", "no board pad"),
    ("SW1 throw A", "SW_A", "R4.b (10,21)"),
    ("SW1 throw B", "SW_B", "R5.b (14,22)"),
    ("SW1 common", "SUM", "SW_COMMON (15,19)"),
    ("J1 V/OCT tip", "VOCT_IN", "R1.b (2,21)"),
    ("J1 sleeve", "GND", "R10.b (2,16)"),
    ("J2 sleeve", "GND", "P4_GNDEND (15,16)"),
    ("J3 SYNC tip", "SYNC_TIP", "R14.a (8,16)"),
    ("J3 sleeve", "GND", "C9.b (10,19)"),
    ("J4 SAW tip", "SAW_OUT", "R17.b (14,24)"),
    ("J4 sleeve", "GND", "C20.b (14,27)"),
    ("J5 TRI tip", "TRI_OUT", "R30.b (10,34)"),
    ("J5 sleeve", "GND", "R36.b (14,32)"),
    ("J6 PULSE tip", "PULSE_OUT", "R24.b (14,41)"),
    ("J6 sleeve", "GND", "TAP_GND_U3 (15,39)"),
]

NET_COLOUR = {"+12P": "red", "+5": "red", "+12H": "red", "-12P": "black", "-5": "black",
              "-12H": "black", "GND": "black"}


def all_pads():
    """yield (pad_id, col, row, net, ref) for every solder pad."""
    for pin, col, row, net in JPWR_PADS:
        yield (f"JPWR.{pin}", col, row, net, "JPWR")
    for ref, top in SOCKETS:
        for i in range(7):
            p = i + 1
            yield (f"{ref}.{p}", 3, top + i, SOCKET_NETS[ref][p], ref)
            p2 = 14 - i
            yield (f"{ref}.{p2}", 6, top + i, SOCKET_NETS[ref][p2], ref)
    for ref, kind, val, pads in COMPONENTS:
        for pname, col, row, net in pads:
            yield (f"{ref}.{pname}", col, row, net, ref)
    for name, col, row, net in TAPS:
        yield (name, col, row, net, "TAP")


def check():
    seen = {}
    errs = []
    for pid, c, r, net, ref in all_pads():
        if not (1 <= c <= COLS and 1 <= r <= ROWS):
            errs.append(f"{pid} out of board at ({c},{r})")
        if (c, r) in seen:
            errs.append(f"pad collision at ({c},{r}): {seen[(c, r)]} vs {pid}")
        seen[(c, r)] = pid
    return errs


def net_links():
    """Nearest-neighbour chain of underside wire links per net."""
    nets = {}
    occupied = {}
    for pid, c, r, net, ref in all_pads():
        nets.setdefault(net, []).append((pid, c, r))
        occupied[(c, r)] = net

    def bridge_ok(a, b, net):
        # A solder bridge is only safe if no hole on the straight line
        # between the pads belongs to a different net.
        steps = max(abs(b[1] - a[1]), abs(b[2] - a[2]))
        if steps > 2:
            return False
        for i in range(1, steps):
            cc = round(a[1] + (b[1] - a[1]) * i / steps)
            rr = round(a[2] + (b[2] - a[2]) * i / steps)
            if occupied.get((cc, rr), net) != net:
                return False
        return True

    links = []
    rail_nets = {"+12P", "-12P", "GND", "+5", "-5", "dc_saw", "+12H", "-12H"}
    for net, pads in sorted(nets.items()):
        if len(pads) < 2:
            continue
        if net in rail_nets:
            # rails run the length of the board: chain in row order
            ordered = sorted(pads, key=lambda p: (p[2], p[1]))
            for a, b in zip(ordered, ordered[1:]):
                d = max(abs(b[1] - a[1]), abs(b[2] - a[2]))
                links.append({"net": net, "from": a[0], "from_rc": [a[1], a[2]],
                              "to": b[0], "to_rc": [b[1], b[2]], "span_holes": d,
                              "colour": NET_COLOUR.get(net, "yellow"),
                              "solder_bridge_ok": bridge_ok(a, b, net)})
            continue
        remaining = pads[1:]
        cur = pads[0]
        while remaining:
            nxt = min(remaining, key=lambda p: (p[1] - cur[1]) ** 2 + (p[2] - cur[2]) ** 2)
            d = max(abs(nxt[1] - cur[1]), abs(nxt[2] - cur[2]))
            links.append({"net": net, "from": cur[0], "from_rc": [cur[1], cur[2]],
                          "to": nxt[0], "to_rc": [nxt[1], nxt[2]],
                          "span_holes": d,
                          "colour": NET_COLOUR.get(net, "yellow"),
                          "solder_bridge_ok": bridge_ok(cur, nxt, net)})
            remaining.remove(nxt)
            cur = nxt
    return nets, links


def X(c):
    return (c - 1) * PITCH


def Y(r):
    return (r - 1) * PITCH


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


def svg_top():
    w, h = COLS * PITCH, ROWS * PITCH
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 {w + 12:.1f} {h + 16:.1f}" '
           f'width="{w + 12:.1f}mm" height="{h + 16:.1f}mm" font-family="sans-serif">',
           '<rect x="-6" y="-6" width="{}" height="{}" fill="white"/>'.format(w + 12, h + 16)]
    # hole grid
    for r in range(1, ROWS + 1):
        for c in range(1, COLS + 1):
            out.append(f'<circle cx="{X(c):.2f}" cy="{Y(r):.2f}" r="0.45" fill="none" stroke="#999" stroke-width="0.12"/>')
    # coordinate axes labels
    for c in range(1, COLS + 1):
        out.append(f'<text x="{X(c):.2f}" y="-2.2" font-size="1.7" text-anchor="middle" fill="#666">{c}</text>')
    for r in range(1, ROWS + 1):
        out.append(f'<text x="-2.2" y="{Y(r) + 0.6:.2f}" font-size="1.7" text-anchor="end" fill="#666">{r}</text>')
    out.append(f'<text x="0" y="{h + 4.2:.1f}" font-size="2.0" fill="#333">TOP VIEW cols1-15 rows1-41 pitch2.54mm</text>')
    # JPWR
    out.append(f'<rect x="{X(2) - 1.3:.2f}" y="{Y(1) - 1.3:.2f}" width="{4 * PITCH + 2.6:.2f}" height="{PITCH + 2.6:.2f}" fill="none" stroke="#333" stroke-width="0.35"/>')
    out.append(f'<text x="{X(1) - 0.5:.2f}" y="{Y(2) + 4.6:.2f}" font-size="1.9" text-anchor="start" font-weight="bold">JPWR pin1 (2,2)=-12V</text>')
    # sockets
    for ref, top in SOCKETS:
        x0, x1 = X(3) - 1.6, X(6) + 1.6
        y0, y1 = Y(top) - 1.6, Y(top + 6) + 1.6
        out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" fill="none" stroke="#333" stroke-width="0.4"/>')
        out.append(f'<circle cx="{X(3):.2f}" cy="{Y(top) - 0.9:.2f}" r="0.55" fill="#333"/>')
        out.append(f'<text x="{(x0 + x1) / 2:.2f}" y="{(y0 + y1) / 2 + 0.7:.2f}" font-size="2.6" text-anchor="middle" font-weight="bold">{ref}</text>')
    # components
    for ref, kind, val, pads in COMPONENTS:
        x0, y0, x1, y1 = X(pads[0][1]), Y(pads[0][2]), X(pads[-1][1]), Y(pads[-1][2])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        lab = f"{ref}" + (f" {val}" if kind in ("Q", "REG", "RT", "CE") else "")
        if kind == "R":
            horiz = (y0 == y1)
            pts = []
            for i in range(7):
                t = i / 6.0
                px_ = x0 + (x1 - x0) * t
                py_ = y0 + (y1 - y0) * t
                off = 0.0 if i in (0, 6) else (0.75 if i % 2 else -0.75)
                pts.append((px_ + (0 if horiz else off), py_ + (off if horiz else 0)))
            poly = " ".join(f"{a:.2f},{b:.2f}" for a, b in pts)
            out.append(f'<polyline points="{poly}" fill="none" stroke="#333" stroke-width="0.28"/>')
            lx, ly = (mx, my - 1.4) if horiz else (mx + 1.2, my + 0.55)
            anchor = "middle" if horiz else "start"
            out.append(f'<text x="{lx:.2f}" y="{ly:.2f}" font-size="1.6" text-anchor="{anchor}" font-weight="bold">{esc(ref)}</text>')
        elif kind == "D":
            # triangle pointing from anode (first pad) to cathode (last pad), bar at cathode
            dx, dy = x1 - x0, y1 - y0
            ln = max(abs(dx), abs(dy), 0.001)
            ux, uy = dx / ln, dy / ln
            vx, vy = -uy, ux
            bx, by = mx + ux * 1.1, my + uy * 1.1
            tx1, ty1 = mx - ux * 1.1 + vx * 1.0, my - uy * 1.1 + vy * 1.0
            tx2, ty2 = mx - ux * 1.1 - vx * 1.0, my - uy * 1.1 - vy * 1.0
            out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{tx1:.2f}" y2="{ty1:.2f}" stroke="#333" stroke-width="0.25"/>')
            out.append(f'<polygon points="{bx:.2f},{by:.2f} {tx1:.2f},{ty1:.2f} {tx2:.2f},{ty2:.2f}" fill="none" stroke="#333" stroke-width="0.25"/>')
            out.append(f'<line x1="{bx + vx * 1.0:.2f}" y1="{by + vy * 1.0:.2f}" x2="{bx - vx * 1.0:.2f}" y2="{by - vy * 1.0:.2f}" stroke="#333" stroke-width="0.5"/>')
            out.append(f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="#333" stroke-width="0.25"/>')
            out.append(f'<text x="{mx:.2f}" y="{my - 1.8:.2f}" font-size="1.6" text-anchor="middle" font-weight="bold">{esc(ref)}</text>')
        elif kind in ("C", "CF"):
            out.append(f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="0.95" fill="none" stroke="#333" stroke-width="0.25"/>')
            out.append(f'<text x="{mx:.2f}" y="{my + 1.7:.2f}" font-size="1.45" text-anchor="middle">{esc(ref)}</text>')
        elif kind == "CE":
            out.append(f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="1.4" fill="none" stroke="#333" stroke-width="0.3"/>')
            px_, py_ = X(pads[0][1]), Y(pads[0][2])
            out.append(f'<text x="{px_ + 1.2:.2f}" y="{py_ - 1.0:.2f}" font-size="1.7" font-weight="bold">+</text>')
            out.append(f'<text x="{mx:.2f}" y="{my - 2.3:.2f}" font-size="1.45" text-anchor="middle">{esc(ref)}</text>')
        elif kind == "RT":
            out.append(f'<rect x="{min(p[1] for p in pads) * 0 + X(min(p[1] for p in pads)) - 1.3:.2f}" y="{Y(min(p[2] for p in pads)) - 1.3:.2f}" width="{(max(p[1] for p in pads) - min(p[1] for p in pads)) * PITCH + 2.6:.2f}" height="{(max(p[2] for p in pads) - min(p[2] for p in pads)) * PITCH + 2.6:.2f}" fill="none" stroke="#333" stroke-width="0.3"/>')
            out.append(f'<text x="{mx:.2f}" y="{my + 0.6:.2f}" font-size="1.8" text-anchor="middle" font-weight="bold">{esc(ref)}</text>')
        elif kind in ("Q", "REG"):
            out.append(f'<rect x="{X(pads[0][1]) - 1.2:.2f}" y="{Y(pads[0][2]) - 1.6:.2f}" width="{(pads[-1][1] - pads[0][1]) * PITCH + 2.4:.2f}" height="3.2" fill="none" stroke="#333" stroke-width="0.3"/>')
            out.append(f'<text x="{mx:.2f}" y="{my + 0.55:.2f}" font-size="1.6" text-anchor="middle" font-weight="bold">{esc(ref)}</text>')
    # taps
    for name, c, r, net in TAPS:
        out.append(f'<circle cx="{X(c):.2f}" cy="{Y(r):.2f}" r="0.8" fill="#333"/>')
        short = (name.replace("TAP_", "").replace("_PANEL", "").replace("_PANEL2", "2")
                 .replace("P4_GNDEND", "P4GND").replace("P3_GNDEND", "P3GND")
                 .replace("SW_COMMON", "SWCOM").replace("TP_SAW", "TPSAW"))
        out.append(f'<text x="{X(c) - 1.2:.2f}" y="{Y(r) + 0.55:.2f}" font-size="1.35" text-anchor="end">{esc(short)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def svg_underside(links):
    w, h = COLS * PITCH, ROWS * PITCH

    def MX(c):
        return X(COLS + 1 - c)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 {w + 12:.1f} {h + 16:.1f}" '
           f'width="{w + 12:.1f}mm" height="{h + 16:.1f}mm" font-family="sans-serif">',
           '<rect x="-6" y="-6" width="{}" height="{}" fill="white"/>'.format(w + 12, h + 16)]
    for r in range(1, ROWS + 1):
        for c in range(1, COLS + 1):
            out.append(f'<circle cx="{MX(c):.2f}" cy="{Y(r):.2f}" r="0.45" fill="none" stroke="#bbb" stroke-width="0.12"/>')
    colour = {"red": "#c00", "black": "#222", "yellow": "#b58900"}
    for lk in links:
        (c1, r1), (c2, r2) = lk["from_rc"], lk["to_rc"]
        col = colour.get(lk["colour"], "#999")
        dash = ' stroke-dasharray="1.2 0.7"' if lk["solder_bridge_ok"] else ""
        out.append(f'<line x1="{MX(c1):.2f}" y1="{Y(r1):.2f}" x2="{MX(c2):.2f}" y2="{Y(r2):.2f}" stroke="{col}" stroke-width="0.32"{dash}/>')
    for pid, c, r, net, ref in all_pads():
        out.append(f'<circle cx="{MX(c):.2f}" cy="{Y(r):.2f}" r="0.5" fill="#333"/>')
    out.append(f'<text x="0" y="{h + 4.2:.1f}" font-size="2.0" fill="#333">UNDERSIDE mirrored - solid=wire dashed=bridge</text>')
    out.append(f'<text x="0" y="{h + 7.2:.1f}" font-size="1.6" fill="#333">pad IDs/coords: perfboard_layout.json links[] (same coords, X mirrored here)</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    errs = check()
    if errs:
        print("LAYOUT ERRORS:")
        for e in errs:
            print(" -", e)
        raise SystemExit(1)
    nets, links = net_links()
    comps = []
    for ref, kind, val, pads in COMPONENTS:
        comps.append({"ref": ref, "kind": kind, "value": val,
                      "pads": [{"pad": p, "col": c, "row": r, "net": n} for p, c, r, n in pads]})
    for ref, top in SOCKETS:
        pads = []
        for i in range(7):
            pads.append({"pad": str(i + 1), "col": 3, "row": top + i, "net": SOCKET_NETS[ref][i + 1]})
            pads.append({"pad": str(14 - i), "col": 6, "row": top + i, "net": SOCKET_NETS[ref][14 - i]})
        comps.append({"ref": ref, "kind": "SOCK", "value": "TL074 DIP14 socket", "pads": pads})
    comps.append({"ref": "JPWR", "kind": "HDR", "value": "10-pin shrouded header",
                  "pads": [{"pad": p, "col": c, "row": r, "net": n} for p, c, r, n in JPWR_PADS]})
    data = {
        "board": {"cols": COLS, "rows": ROWS, "pitch_mm": PITCH,
                  "hole_span_mm": [(COLS - 1) * PITCH, (ROWS - 1) * PITCH],
                  "cut_size_mm_approx": [38, 105],
                  "type": "plain perfboard, isolated holes (no traces)"},
        "orientation": "cols left->right, rows top->bottom, component side up. Underside is mirrored in X.",
        "notes": ["* = matched pair Q1/Q2 and tempco R6 - see README §9",
                  "Links span<=2 holes may be solder bridges instead of wire",
                  "GND links form the ground bus - run them as one continuous wire where practical",
                  "Panel wires land on the pads listed in panel_wires"],
        "components": comps,
        "taps": [{"pad": n, "col": c, "row": r, "net": net} for n, c, r, net in TAPS],
        "nets": {k: [p[0] for p in v] for k, v in sorted(nets.items())},
        "links": links,
        "panel_wires": [{"from_panel": a, "net": b, "to_board": c} for a, b, c in PANEL_WIRES],
    }
    with open(os.path.join(HERE, "perfboard_top.svg"), "w") as f:
        f.write(svg_top())
    with open(os.path.join(HERE, "perfboard_underside.svg"), "w") as f:
        f.write(svg_underside(links))
    with open(os.path.join(HERE, "perfboard_layout.json"), "w") as f:
        json.dump(data, f, indent=1)
    # human-readable underside link list, grouped by net
    md = ["# Underside links (generated - do not edit by hand)",
          "",
          "Wire/solder-bridge between the two pads of each row. Coords are (col,row) "
          "on the 15x41 grid, component side. 'bridge OK' = safe solder bridge "
          "(no foreign-net pad between); unmarked = insulated wire.",
          ""]
    cur = None
    for lk in links:
        if lk["net"] != cur:
            cur = lk["net"]
            md.append(f"## {cur} ({lk['colour']})")
            md.append("")
        md.append(f"- {lk['from']} {tuple(lk['from_rc'])} -> {lk['to']} {tuple(lk['to_rc'])}"
                  f"  span {lk['span_holes']} holes" + (" (bridge OK)" if lk["solder_bridge_ok"] else ""))
    md += ["", "## Panel wires", ""]
    for a, b, c in PANEL_WIRES:
        md.append(f"- {a} [{b}] -> {c}")
    with open(os.path.join(HERE, "perfboard_links.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"OK: {len(data['components'])} components, {len(links)} underside links, "
          f"{sum(1 for l in links if l['solder_bridge_ok'])} solder-bridgeable")
    print("wrote perfboard_top.svg, perfboard_underside.svg, perfboard_layout.json, perfboard_links.md")


if __name__ == "__main__":
    main()
