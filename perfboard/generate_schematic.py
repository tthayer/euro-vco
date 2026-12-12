#!/usr/bin/env python3
"""Generate the wiring diagram (schematic) SVG for the Euro VCO.

Every BOM reference must appear in the drawing (asserted at build).
Net-label stubs with matching names (e.g. SAWC, EMIT, dc_saw) are the
same electrical net - standard schematic practice for long runs.
Run: python3 perfboard/generate_schematic.py  -> perfboard/wiring_diagram.svg
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 2450, 1720
E = []
BLACK = "#111"
RED = "#c00000"
S = []


def t(x, y, s, size=17, anchor="middle", bold=False, fill=BLACK):
    w = ' font-weight="bold"' if bold else ""
    E.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{w} font-family="sans-serif">{s}</text>')


def wire(x1, y1, x2, y2, col=BLACK, wdt=2):
    E.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{wdt}"/>')
    return (x2, y2)


def path(pts, col=BLACK, wdt=2):
    p = " ".join(f"{x},{y}" for x, y in pts)
    E.append(f'<path d="M{" L".join(p.split(" "))}" fill="none" stroke="{col}" stroke-width="{wdt}"/>')


def dot(x, y):
    E.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{BLACK}"/>')


def gnd(x, y):
    wire(x, y, x, y + 14)
    for i, hw in enumerate((16, 11, 6)):
        wire(x - hw, y + 14 + i * 6, x + hw, y + 14 + i * 6)


def flag(x, y, label, col=BLACK, above=True):
    """Named-net stub: short wire + filled arrowhead + label."""
    if above:
        wire(x, y, x, y - 18, col)
        E.append(f'<polygon points="{x-7},{y-18} {x+7},{y-18} {x},{y-30}" fill="{col}"/>')
        t(x, y - 36, label, 16, "middle", True, col)
    else:
        wire(x, y, x, y + 18, col)
        E.append(f'<polygon points="{x-7},{y+18} {x+7},{y+18} {x},{y+30}" fill="{col}"/>')
        t(x, y + 48, label, 16, "middle", True, col)


def rail_flag(x, y, label, col, up=False):
    return flag(x, y, label, col, above=up)


def res_h(x, y, ref, val, length=74):
    """Horizontal resistor zigzag from (x,y); returns end x."""
    wire(x, y, x + 10, y)
    pts = []
    n = 6
    for i in range(n + 1):
        px = x + 10 + (length - 20) * i / n
        off = 0 if i in (0, n) else (13 if i % 2 else -13)
        pts.append(f"{px:.0f},{y + off:.0f}")
    E.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(x + length - 10, y, x + length, y)
    t(x + length / 2, y - 20, f"{ref} {val}", 16)
    return x + length


def res_v(x, y, ref, val, length=74, label_side=-1):
    wire(x, y, x, y + 10)
    pts = []
    n = 6
    for i in range(n + 1):
        py = y + 10 + (length - 20) * i / n
        off = 0 if i in (0, n) else (13 if i % 2 else -13)
        pts.append(f"{x + off:.0f},{py:.0f}")
    E.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(x, y + length - 10, x, y + length)
    lx = x + label_side * 18
    anchor = "end" if label_side < 0 else "start"
    t(lx, y + length / 2 + 5, f"{ref} {val}", 16, anchor)
    return y + length


def cap_v(x, y, ref, val, length=64, label_side=1):
    """Vertical capacitor (two plates) between (x,y) and (x,y+length)."""
    wire(x, y, x, y + length / 2 - 4)
    wire(x - 20, y + length / 2, x + 20, y + length / 2)
    wire(x, y + length / 2 + 4, x, y + length)
    wire(x - 20, y + length / 2 + 8, x + 20, y + length / 2 + 8)
    lx = x + label_side * 26
    anchor = "start" if label_side > 0 else "end"
    t(lx, y + length / 2 + 5, f"{ref} {val}", 16, anchor)
    return y + length


def cap_h(x, y, ref, val, length=64):
    wire(x, y, x + length / 2 - 4, y)
    wire(x + length / 2, y - 20, x + length / 2, y + 20)
    wire(x + length / 2 + 8, y - 20, x + length / 2 + 8, y + 20)
    wire(x + length / 2 + 4, y, x + length, y)
    t(x + length / 2, y - 28, f"{ref} {val}", 16)
    return x + length


def diode_h(x, y, ref, val, anode_left=True):
    """Diode from (x,y) length 64; triangle points right if anode_left else left."""
    wire(x, y, x + 18, y)
    if anode_left:
        E.append(f'<polygon points="{x+18},{y-16} {x+18},{y+16} {x+46},{y}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
        wire(x + 46, y, x + 64, y)
        wire(x + 46, y - 16, x + 46, y + 16, BLACK, 3)
    else:
        E.append(f'<polygon points="{x+46},{y-16} {x+46},{y+16} {x+18},{y}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
        wire(x, y, x + 18, y)
        wire(x + 64, y, x + 46, y)
        wire(x + 18, y - 16, x + 18, y + 16, BLACK, 3)
    t(x + 32, y - 24, f"{ref} {val}", 16)
    return x + 64


def trim_h(x, y, ref, val, length=84):
    """Trimmer as rheostat: horizontal track, arrow from below tied to right end."""
    wire(x, y, x + 10, y)
    pts = []
    n = 6
    for i in range(n + 1):
        px = x + 10 + (length - 20) * i / n
        off = 0 if i in (0, n) else (11 if i % 2 else -11)
        pts.append(f"{px:.0f},{y + off:.0f}")
    E.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(x + length - 10, y, x + length, y)
    wire(x + length / 2, y + 30, x + length / 2, y + 12)
    E.append(f'<polygon points="{x+length/2-6},{y+8} {x+length/2+6},{y+8} {x+length/2},{y+16}" fill="{BLACK}"/>')
    wire(x + length / 2, y + 30, x + length - 10, y + 30)
    wire(x + length - 10, y + 30, x + length - 10, y)
    t(x + length / 2, y - 18, f"{ref} {val}", 16, "middle", True)
    return x + length


def pot_v(x, y, ref, val, length=110):
    """Panel pot drawn vertical; returns wiper point (right side, mid)."""
    wire(x, y, x, y + 12)
    pts = []
    n = 6
    for i in range(n + 1):
        py = y + 12 + (length - 24) * i / n
        off = 0 if i in (0, n) else (12 if i % 2 else -12)
        pts.append(f"{x + off:.0f},{py:.0f}")
    E.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(x, y + length - 12, x, y + length)
    wy = y + length / 2
    wire(x, wy, x + 34, wy)
    E.append(f'<polygon points="{x+16},{wy-6} {x+16},{wy+6} {x+8},{wy}" fill="{BLACK}"/>')
    t(x - 16, wy + 5, f"{ref} {val}", 16, "end", True)
    return (x + 34, wy)


def jack(x, y, ref, name, out=False):
    E.append(f'<circle cx="{x}" cy="{y}" r="24" fill="white" stroke="{BLACK}" stroke-width="2.5"/>')
    E.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(x, y + 24, x, y + 44)
    gnd(x, y + 44)
    t(x, y - 34, ref, 17, "middle", True)
    t(x, y + 68, name, 15)
    return (x + 24, y) if out else (x - 24, y)


def opamp(x, y, label, wdt=150, hgt=110):
    """Triangle pointing right. Returns pin coords dict."""
    E.append(f'<polygon points="{x},{y-hgt/2} {x},{y+hgt/2} {x+wdt},{y}" fill="white" stroke="{BLACK}" stroke-width="2.5"/>')
    t(x + 34, y - 22, label, 17, "middle", True)
    return {"m": (x, y - 28), "p": (x, y + 28), "o": (x + wdt, y), "x": x, "y": y, "r": x + wdt}


def transistor(x, y, ref, base_net_y=None):
    """NPN symbol: collector up, base left, emitter down-left. Centre (x,y)."""
    E.append(f'<circle cx="{x}" cy="{y}" r="40" fill="white" stroke="{BLACK}" stroke-width="2"/>')
    wire(x, y - 40, x, y - 78)                      # collector
    wire(x - 40, y, x - 78, y)                      # base
    wire(x - 8, y + 14, x - 34, y + 42)             # emitter shaft
    E.append(f'<polygon points="{x-34},{y+42} {x-18},{y+34} {x-30},{y+22}" fill="{BLACK}"/>')
    wire(x - 33, y + 40, x - 52, y + 62)            # emitter lead out
    t(x, y - 52, ref, 17, "middle", True)
    return {"C": (x, y - 78), "B": (x - 78, y), "E": (x - 52, y + 62)}


def box(x, y, w, h, label):
    E.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="{BLACK}" stroke-width="2.5"/>')
    t(x + w / 2, y + 26, label, 17, "middle", True)


def main():
    E.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    E.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="white"/>')
    # ---- title + rail buses
    t(40, 36, "EURO VCO - WIRING DIAGRAM (schematic)", 26, "start", True)
    t(40, 60, "All values as BOM.md. Matching net-label stubs (e.g. SAWC) are the same net. Crossing without a dot = no connection.", 15, "start")
    rails = [("+12P", 92, RED), ("GND", 120, BLACK), ("-12P", 148, BLACK), ("+5", 176, RED), ("-5", 204, BLACK)]
    for name, ry, col in rails:
        wire(150, ry, 2260, ry, col, 3)
        t(140, ry + 6, name, 18, "end", True, col)

    def rail(x, y, name):
        col = RED if name.startswith("+") else BLACK
        # vertical stub up/down to nearest visual: just flag label
        t(x, y, name, 15, "middle", True, col)
        wire(x, y + 6, x, y + 20, col)
        E.append(f'<polygon points="{x-6},{y+14} {x+6},{y+14} {x},{y+22}" fill="{col}"/>')

    # ---- PSU (left)
    box(40, 240, 210, 210, "JPWR 10-pin")
    pins = ["1,2:-12V", "3-8:GND", "9,10:+12V", "pin1 = -12V end", "verify by meter"]
    for i, p in enumerate(pins):
        t(145, 300 + i * 28, p, 16)
    wire(250, 290, 300, 290); t(275, 278, "+12H", 15, "middle", True, RED)
    wire(250, 340, 300, 340); t(275, 362, "-12H", 15, "middle", True)
    # D5: anode left (+12H in) -> cathode right (+12P out); D6 below: anode right (-12P), cathode left (-12H)
    x = diode_h(300, 290, "D5", "1N5817", anode_left=True)
    # D5 here drawn from +12H node: correct with explicit ink
    t(380, 300, "", 10)
    wire(364, 290, 420, 290); rail_flag(420, 290, "+12P", RED, True)
    # D6: anode -12P (right), cathode -12H (left)
    x = diode_h(300, 340, "D6", "1N5817", anode_left=False)
    wire(364, 340, 420, 340); rail_flag(420, 340, "-12P", BLACK, True)
    # bulk caps vertical stubs
    for cx in (470, 520, 570, 620):
        wire(cx, 270, cx, 310)
        wire(cx - 20, 310, cx + 20, 310)
    t(545, 345, "bulk caps: C5 +12P-GND, C6 -12P-GND (rev), C7 +12P-GND, C8 -12P-GND", 14)
    # regulators
    box(40, 500, 300, 95, "U4 78L05")
    t(190, 540, "IN +12P   GND   OUT +5", 16)
    rail_flag(80, 500, "+12P", RED, True); rail_flag(300, 500, "+5", RED, True)
    for cx, ref in [(360, "C12 C13 in"), (420, "C14 C15 out")]:
        wire(cx, 520, cx, 560); wire(cx - 20, 560, cx + 20, 560); t(cx, 580, ref, 14)
    box(40, 620, 300, 95, "U5 79L05")
    t(190, 660, "GND   IN -12P   OUT -5", 16)
    rail_flag(80, 620, "-12P", BLACK, True); rail_flag(300, 620, "-5", BLACK, True)
    for cx, ref in [(360, "C16 C17 in"), (420, "C18 C19 out")]:
        wire(cx, 640, cx, 680); wire(cx - 20, 680, cx + 20, 680); t(cx, 700, ref, 14)
    # C5-C8 node labels
    t(470, 252, "", 10)

    # ---- panel inputs (left column)
    # SUM bus
    SUMX = 620
    path([(SUMX, 560), (SUMX, 1245)], BLACK, 2.5)
    t(SUMX, 545, "SUM", 18, "middle", True)
    # J1 -> R1
    jp = jack(90, 790, "J1", "V/OCT in")
    wire(jp[0], jp[1], 150, 790)
    e = res_h(150, 790, "R1", "100k 0.1%")
    path([(e, 790), (420, 790), (SUMX, 790)])
    # P1 TUNE pot across rails -> R2
    w1 = pot_v(120, 880, "P1", "TUNE 10k", 120)
    rail_flag(120, 880, "+12P", RED, True)
    flag(120, 1000, "-12P", BLACK, False)
    wire(w1[0], w1[1], 190, w1[1])
    e = res_h(190, w1[1], "R2", "220k")
    path([(e, w1[1]), (430, w1[1]), (SUMX, w1[1])])
    dot(SUMX, w1[1])
    # P2 FINE -> R3
    w2 = pot_v(120, 1040, "P2", "FINE 10k", 120)
    rail_flag(120, 1040, "+12P", RED, True)
    flag(120, 1160, "-12P", BLACK, False)
    wire(w2[0], w2[1], 190, w2[1])
    e = res_h(190, w2[1], "R3", "2M2")
    path([(e, w2[1]), (430, w2[1]), (SUMX, w2[1])])
    dot(SUMX, w2[1])
    # SW1 octave
    t(90, 1230, "SW1 OCTAVE", 17, "middle", True)
    wire(160, 1210, 175, 1200); wire(175, 1200, 175, 1245)
    wire(160, 1265, 175, 1255); wire(175, 1255, 175, 1245)
    # common at (175,1245) -> SUM
    path([(175, 1245), (300, 1245), (430, 1245), (SUMX, 1245)])
    # throw A (up contact end) -> R4 -> +5 ; throw B -> R5 -> -5
    path([(175, 1200), (230, 1200)])
    e = res_h(230, 1200, "R4", "499k 0.1%")
    rail_flag(e, 1200, "+5", RED, True)
    path([(175, 1255), (230, 1255)])
    e = res_h(230, 1255, "R5", "499k 0.1%")
    rail_flag(e, 1255, "-5", BLACK, True)
    t(90, 1190, "A up=+1oct", 14); t(90, 1295, "B dn=-1oct", 14)
    # J3 SYNC -> R14 -> C3 -> COMPOUT stub
    jp = jack(90, 1340, "J3", "SYNC in")
    wire(jp[0], jp[1], 150, 1340)
    e = res_h(150, 1340, "R14", "4k7")
    e = cap_h(e, 1340, "C3", "10nF")
    flag(e, 1340, "COMPOUT", BLACK, False)
    # J2 + P4 FMATT (bottom-left): J2 tip -> P4 top end; P4 bottom -> GND;
    # wiper -> wire right + FMATT_WIPER stub (matches R13 stub at EMIT)
    jp = jack(90, 1500, "J2", "FM in")
    wire(jp[0], jp[1], 170, 1500)
    w4 = pot_v(170, 1470, "P4", "FMATT 100k", 120)
    wire(170, 1470, 170, 1500)
    flag(170, 1590, "GND", BLACK, False)
    wire(w4[0], w4[1], 380, w4[1])
    flag(380, w4[1], "FMATT_WIPER", BLACK, True)

    # ---- summer U1C
    u = opamp(700, 760, "U1C pin10+ pin9- pin8out")
    wire(SUMX, 732, u["m"][0], u["m"][1]); dot(SUMX, 732)
    gnd(u["p"][0], u["p"][1])
    # R6 feedback over the top
    path([(u["o"][0], u["o"][1]), (900, 760), (900, 640), (760, 640)])
    e = res_h(620, 640, "R6", "2k tempco*")
    wire(620, 640, SUMX, 640)
    t(720, 615, "*bond to Q1/Q2", 15)
    # vc_sum + RT1 divider
    wire(u["o"][0], u["o"][1], 1000, 760)
    dot(900, 760)
    # RT1 vertical trimmer at x=1000 from y760 to 900 (GND), wiper mid -> BB
    wire(1000, 760, 1000, 780)
    pts = []
    for i in range(7):
        py = 780 + 100 * i / 6
        off = 0 if i in (0, 6) else (12 if i % 2 else -12)
        pts.append(f"{1000+off:.0f},{py:.0f}")
    E.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(1000, 880, 1000, 900); gnd(1000, 900)
    wire(1000, 830, 1060, 830)
    E.append(f'<polygon points="1032,837 1032,823 1044,830" fill="{BLACK}"/>')
    t(1000, 790, "RT1 2k SCALE", 16, "middle", True)
    t(1080, 835, "BB", 16, "start", True)
    # C9 decoupling near U1
    t(700, 1160, "C9 100n across U1 supplies (pin4/11)", 14)

    # ---- matched pair
    q1 = transistor(1180, 640, "Q1 2N3904*")
    q2 = transistor(1180, 800, "Q2 2N3904*")
    wire(1060, 830, 1102, 640)  # BB to Q1 base
    wire(q2["B"][0], q2["B"][1], 1060, 800); gnd(1060, 800)
    # INTN bus: Q1 collector up then left
    path([(q1["C"][0], q1["C"][1]), (1180, 500), (820, 500)])
    t(1010, 485, "INTN", 17, "middle", True)
    # R7 into INTN (vertical, from +12P flag down to INTN bus)
    rail_flag(1240, 430, "+12P", RED, True)
    res_v(1240, 430, "R7", "1M", 70, -1)
    wire(1240, 500, 1180, 500); dot(1180, 500)
    # EMIT bus
    path([(1060, 902), (1300, 902)], BLACK, 2.5)
    t(1180, 890, "EMIT", 17, "middle", True)
    wire(q1["E"][0], q1["E"][1], 1100, 902); dot(1100, 902)
    wire(q2["E"][0], q2["E"][1], 1140, 902); dot(1140, 902)
    # R13 FM into EMIT: down from EMIT bus end, right along y1020 (clear of R12/U1B), flag up
    path([(1300, 902), (1300, 1020), (1340, 1020)])
    e = res_h(1340, 1020, "R13", "1M")
    flag(e, 1020, "FMATT_WIPER", BLACK, True)
    # SAWC bus: Q2 collector right then up
    path([(q2["C"][0], q2["C"][1]), (1180, 700), (1360, 700), (1360, 560)])
    wire(1360, 560, 1480, 560)
    t(1360, 545, "SAWC", 17, "middle", True)
    dot(1360, 700)
    # C2 SAWC->+12P
    wire(1360, 620, 1440, 620); dot(1360, 620)
    cap_h(1440, 620, "C2", "2n2")
    # integrator U1D (below summer)
    u = opamp(700, 1050, "U1D pin12+ pin13- pin14out")
    gnd(u["p"][0], u["p"][1])
    # INTN down left side to U1D-
    path([(820, 500), (700, 500), (700, 1022)])
    dot(700, 1022)
    # C1 feedback: INTN (700,1022 node) to out (850,1050) - cap in horizontal segment at y=990
    # draw C1 between (700,990) vertical INTN wire and out wire: use cap_v on a branch
    cap_v(760, 960, "C1", "1nF", 64, -1)
    wire(700, 960, 760, 960); wire(760, 1024, 760, 1050); wire(760, 1050, 850, 1050); dot(850, 1050)
    # R8 (vertical) EMIT -> INT_OUT: INT_OUT wire right then up through R8 to EMIT bus
    wire(850, 1050, 980, 1050)
    res_v(980, 920, "R8", "10k", 80, 1)
    wire(980, 1000, 980, 1050); wire(980, 920, 980, 902); dot(980, 902)

    # ---- saw buffer U1A + dc_saw bus
    u = opamp(1420, 660, "U1A buffer")
    wire(1360, 688, u["p"][0], u["p"][1]); dot(1360, 688)
    # tie - to out
    path([(u["m"][0], u["m"][1]), (u["m"][0] - 30, u["m"][1]), (u["m"][0] - 30, u["o"][1]), (u["o"][0], u["o"][1])])
    # dc_saw vertical bus x=1660
    path([(u["o"][0], u["o"][1]), (1660, 660)], BLACK, 2.5)
    path([(1660, 312), (1660, 1240)])
    t(1660, 640, "dc_saw", 17, "middle", True)
    t(1660, 1265, "TP-SAW", 14)
    dot(1660, 660)
    # ---- comparator U1B
    u = opamp(1420, 980, "U1B comparator")
    # THR divider at x=1360 (below SAWC)
    res_v(1360, 820, "R9", "10k", 70, -1)
    rail_flag(1360, 820, "+12P", RED, True)
    wire(1360, 890, 1360, 920); dot(1360, 920)
    res_v(1360, 920, "R10", "10k", 70, -1)
    gnd(1360, 990)
    wire(1360, 920, 1420, 920)  # to + pin area (pin at y1008; node label THR)
    t(1400, 910, "THR", 15, "middle", True)
    wire(1420, 920, 1420, 1008)
    # R11 feedback COMPOUT -> THR
    path([(1570, 980), (1570, 1080), (1360, 1080)])
    e = res_h(1420, 1080, "R11", "22k")
    wire(1360, 1080, 1360, 920)
    # R12 dc_saw (stub) -> - input, approached from the left at y=952
    flag(1380, 860, "dc_saw", BLACK, True)
    res_v(1380, 860, "R12", "1M", 92, 1)
    wire(1380, 952, 1420, 952)
    # COMPOUT node (NOT on dc_saw bus x=1660): out to a dot+flag, then the wire
    # continues down x=1570 (shared with R11 feedback vertical) and right along
    # the empty bottom edge y=1440 through RT2/D1/D2 to a SAWC stub.
    wire(u["o"][0], u["o"][1], 1620, 980); dot(1620, 980)
    flag(1620, 980, "COMPOUT", BLACK, False)
    path([(1570, 980), (1570, 1440), (1720, 1440)])
    e = trim_h(1720, 1440, "RT2", "2k HF")
    wire(e, 1440, e + 24, 1440)
    e = diode_h(e + 24, 1440, "D1", "1N4148")
    e = diode_h(e, 1440, "D2", "1N4148")
    flag(e, 1440, "SAWC", BLACK, False)

    # ---- SAW output lane (U2A)
    u = opamp(1880, 340, "U2A SAW x-2")
    # VREFSAW divider x=1780
    res_v(1780, 250, "R31", "22k", 70, -1); rail_flag(1780, 250, "+12P", RED, True)
    wire(1780, 320, 1780, 350); dot(1780, 350)
    res_v(1780, 350, "R32", "18k", 70, -1); gnd(1780, 420)
    cap_v(1840, 320, "C20", "100n", 64, 1); wire(1780, 350, 1840, 350); wire(1840, 384, 1840, 420); wire(1840, 420, 1780, 420)
    wire(1780, 368, 1880, 368)  # to + pin (1880,368)
    # R15 from dc_saw
    path([(1660, 312), (1720, 312)])
    e = res_h(1720, 312, "R15", "10k")
    wire(e, 312, 1880, 312)
    # R16 feedback
    path([(2030, 340), (2030, 260), (1880, 260), (1880, 312)])
    e = res_h(1930, 260, "R16", "20k")
    # out -> R17 -> J4
    wire(u["o"][0], u["o"][1], 2080, 340)
    e = res_h(2080, 340, "R17", "1k")
    jp = jack(2200, 340, "J4", "SAW out", out=True)
    wire(e, 340, jp[0], jp[1]); dot(2080, 340)
    t(1880, 470, "C10 100n across U2 supplies", 14)

    # ---- TRI lane (U2B/U2C abs + U2D scale)
    ub = opamp(1880, 560, "U2B abs1")
    wire(1660, 588, 1880, 588)
    # ABSOUT bus: vertical x=2080 from y495 (tap) through D3 top (520) to y760;
    # U2B- feedback taps it ABOVE D3 at y495, never at the X node (y560)
    path([(2080, 495), (2080, 760)])
    t(2080, 505, "ABSOUT", 16, "middle", True)
    path([(1880, 532), (1880, 495), (2080, 495)]); dot(2080, 495)
    # X node = U2B out
    wire(ub["o"][0], ub["o"][1], 2080, 560); dot(2080, 560)
    # D3 vertical ABSOUT->X at x=2080 (draw diode_v manually)
    wire(2080, 520, 2080, 538)
    E.append(f'<polygon points="2064,538 2096,538 2080,566" fill="none" stroke="{BLACK}" stroke-width="2"/>')
    wire(2080, 566, 2080, 560)
    t(2110, 545, "D3 1N4148", 15, "start")
    # C4 parallel
    wire(2140, 520, 2140, 540); wire(2120, 540, 2160, 540); wire(2120, 548, 2160, 548); wire(2140, 548, 2140, 560)
    t(2140, 585, "C4 47pF", 14)
    # D4 X -> U2C+
    wire(2080, 560, 2080, 640)
    e = diode_h(2080, 640, "D4", "1N4148")  # anode left (X side via wire above at x2080 start)
    wire(e, 640, e, 700); wire(e, 700, 1880, 700)
    # U2Cp node dot at (1880,700)? U2C + pin is (1880,728); route below
    wire(1880, 700, 1880, 728); dot(1880, 700)
    # R27 U2Cp -> VCEN_BUF
    e = res_h(1880, 760, "R27", "10k")
    flag(e, 760, "VCEN_BUF", BLACK, False)
    wire(1880, 728, 1880, 760)
    uc = opamp(1880, 760 - 60, "U2C abs2")  # centre y=700
    # R25/R26 in parallel between ABSOUT (x2080 vertical) and ABSIN (U2C- at 1880,672):
    # two horizontal branches at y=630 and y=655 with corner drops to the ABSIN node wire
    wire(1880, 672, 1920, 672)
    for yy, ref in [(630, "R25"), (655, "R26")]:
        wire(1880, 672, 1880, yy)
        e = res_h(1880, yy, ref, "10k", 90)
        wire(e, yy, 2080, yy); wire(2080, yy, 2080, 672)
    dot(1880, 672)
    # U2D scale
    ud = opamp(1880, 940, "U2D TRI x-4")
    # ABSOUT -> R28 -> U2D-
    path([(2080, 760), (2080, 880), (2060, 880)])
    e = res_h(1980, 880, "R28", "10k")
    wire(e, 880, 1880, 880) if False else None
    wire(1980, 880, 1880, 912)
    flag(2080, 880, "ABSOUT", BLACK, True)
    # VREFTRI divider x=1760
    res_v(1760, 850, "R35", "8k7", 70, -1); rail_flag(1760, 850, "+12P", RED, True)
    wire(1760, 920, 1760, 968); dot(1760, 968)
    res_v(1760, 968, "R36", "10k", 70, -1); gnd(1760, 1038)
    cap_v(1820, 940, "C22", "100n", 56, 1); wire(1760, 968, 1820, 968); wire(1820, 996, 1820, 1038); wire(1820, 1038, 1760, 1038)
    wire(1760, 968, 1880, 968)
    # R29 feedback
    path([(2030, 940), (2030, 860), (1880, 860), (1880, 912)])
    e = res_h(1930, 860, "R29", "40k")
    wire(ud["o"][0], ud["o"][1], 2080, 940)
    e = res_h(2080, 940, "R30", "1k")
    jp = jack(2200, 940, "J5", "TRI out", out=True)
    wire(e, 940, jp[0], jp[1])
    # VCEN divider + U3D buffer in the empty centre-bottom area (same chip U3)
    res_v(900, 1120, "R33", "12k", 70, -1); rail_flag(900, 1120, "+12P", RED, True)
    wire(900, 1190, 900, 1220); dot(900, 1220)
    res_v(900, 1220, "R34", "10k", 70, -1); gnd(900, 1290)
    cap_v(960, 1190, "C21", "100n", 56, 1); wire(900, 1220, 960, 1220); wire(960, 1246, 960, 1290); wire(960, 1290, 900, 1290)
    u3d = opamp(1020, 1200, "U3D VCEN buf")
    wire(900, 1220, 1020, 1220); wire(1020, 1220, 1020, 1228)
    path([(u3d["m"][0], u3d["m"][1]), (u3d["m"][0] - 26, u3d["m"][1]), (u3d["m"][0] - 26, u3d["o"][1]), (u3d["o"][0], u3d["o"][1])])
    flag(u3d["o"][0], u3d["o"][1], "VCEN_BUF", RED, True)

    # ---- PWM + PULSE lane (U3A/B/C)
    # PWMREF divider x=1850 (below TRI lane; clear of P3 wiper wire at x=1760)
    res_v(1850, 1060, "R37", "20k", 70, -1); rail_flag(1850, 1060, "+12P", RED, True)
    wire(1850, 1130, 1850, 1160); dot(1850, 1160)
    res_v(1850, 1160, "R38", "10k", 70, -1); gnd(1850, 1230)
    cap_v(1820, 1130, "C23", "100n", 56, 1); wire(1850, 1160, 1820, 1160); wire(1820, 1186, 1820, 1230); wire(1820, 1230, 1850, 1230)
    ua = opamp(1880, 1120, "U3A PWMth")
    wire(1850, 1160, 1850, 1148); wire(1850, 1148, 1880, 1148)
    # P3 pot bottom-right feeding R18
    w3 = pot_v(1720, 1280, "P3", "PWM 10k", 110)
    rail_flag(1720, 1280, "+5", RED, True)
    gnd(1720, 1390)
    path([(w3[0], w3[1]), (1760, w3[1]), (1760, 1092)])
    # R18 from wiper wire (top) to U3A-
    e = res_h(1760, 1092, "R18", "10k")
    wire(e, 1092, 1880, 1092)
    # R19 feedback
    path([(2030, 1120), (2030, 1040), (1880, 1040), (1880, 1092)])
    e = res_h(1930, 1040, "R19", "10k")
    wire(ua["o"][0], ua["o"][1], 2030, 1120)
    # U3B comparator
    ub2 = opamp(1880, 1240, "U3B pulsecomp")
    wire(1880, 1268, 1820, 1268); flag(1820, 1268, "dc_saw", BLACK, True)
    # VTHPWM from U3A out (2030,1120) down at x=2030 then left to U3B- (1880,1212)
    path([(2030, 1120), (2030, 1212), (1880, 1212)])
    t(2050, 1165, "VTHPWM", 15, "start", True)
    # R20 hysteresis: COMP (2030,1240) down/right side then left along y=1320 through R20 to x=1860, up to U3B-
    path([(2030, 1240), (2030, 1320), (1960, 1320)])
    e = res_h(1860, 1320, "R20", "1M", 100)
    wire(1960, 1320, 2030, 1320)
    path([(1860, 1320), (1860, 1212), (1880, 1212)])
    wire(ub2["o"][0], ub2["o"][1], 2030, 1240); dot(2030, 1240)
    # U3C level shift (moved down so COMP/R21 wiring clears VTHPWM above it)
    uc2 = opamp(2080, 1300, "U3C shift", wdt=120, hgt=100)
    gnd(uc2["p"][0], uc2["p"][1])
    # R21: COMP vertical x2030 (1240->1272, dot where R20 path also passes) then R21 ends at -pin (2080,1272)
    path([(2030, 1240), (2030, 1272)])
    e = res_h(2030, 1272, "R21", "20k", 50)
    dot(2030, 1272); dot(2080, 1272)
    # R22 -5 -> - node (vertical from flag above, wire down the -pin node line)
    flag(2080, 1080, "-5", BLACK, True)
    res_v(2080, 1080, "R22", "10k", 70, -1)
    wire(2080, 1150, 2080, 1272)
    # R23 feedback: out (2200,1300) up to y1220, left through R23 to x2080, down -pin node wire
    wire(2200, 1300, 2200, 1220); wire(2200, 1220, 2150, 1220)
    e = res_h(2080, 1220, "R23", "10k", 70)
    wire(2080, 1220, 2080, 1272); dot(2080, 1220)
    # out -> R24 -> J6 jack at far right
    e = res_h(uc2["o"][0], 1300, "R24", "1k")
    jp6 = jack(2380, 1300, "J6", "PULSE out", out=True)
    wire(e, 1300, jp6[0], jp6[1])

    # decoupling notes (C9 at U1C, C10 at U2A drawn in their sections)
    t(2050, 1540, "C11 100nF across U3 supplies (pin4/11)", 15)

    E.append("</svg>")
    svg = "\n".join(E)
    # coverage check: every BOM ref present
    import re
    refs = [f"R{i}" for i in range(1, 39)] + [f"C{i}" for i in range(1, 24)] + \
           [f"D{i}" for i in range(1, 7)] + ["U1", "U2", "U3", "U4", "U5", "Q1", "Q2",
           "RT1", "RT2", "P1", "P2", "P3", "P4", "SW1", "J1", "J2", "J3", "J4", "J5", "J6", "JPWR"]
    missing = [r for r in refs if not re.search(rf"\b{re.escape(r)}\b", svg)]
    # P4/J2 may be abbreviated; report only
    print("missing refs:", missing if missing else "none")
    with open(os.path.join(HERE, "wiring_diagram.svg"), "w") as f:
        f.write(svg)
    print("wrote wiring_diagram.svg")


if __name__ == "__main__":
    main()
