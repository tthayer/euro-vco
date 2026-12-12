#!/usr/bin/env python3
"""Combine everything into one build-order PDF: Euro_VCO_Build_Manual.pdf.

Order (build sequence):
  Cover + contents (with page numbers)
  A Spec at a glance            (README §2)
  B Bill of materials           (BOM.md)
  C Matched pair, tempco & safety (README §9 + §11)
  D Print the panel             (README §3+§5 + hole diagram from holes.json)
  E Power header - verify first (WIRING §2)
  F Place components            (perfboard top, TRUE 1:1 US Letter page)
  G Schematic                   (wiring diagram, US Letter landscape page)
  H Underside wiring            (underside 1:1 page + links checklist)
  I Panel wiring & first power  (WIRING §7-8)
  J Calibration                 (README §8)
  K Fault quick-checks          (WIRING §9)

Source pages (perfboard 1:1, schematic, links) are embedded verbatim, so
their scale/print properties are unchanged. Text sections are rendered
from the repo Markdown (single source of truth - edit the .md files).

Requirements: rsvg-convert + PyMuPDF (export_pdfs.py runs first).
Run: python3 perfboard/export_combined_pdf.py
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LETTER = (612.0, 792.0)  # US Letter portrait, pt (8.5 x 11 in)
MM = 72.0 / 25.4
MARGIN = 42
CW = LETTER[0] - 2 * MARGIN  # content width pt


def wrap(fitz, text, font, size, width):
    lines, cur = [], ""
    for wd in text.split():
        trial = (cur + " " + wd).strip()
        if fitz.get_text_length(trial, fontname=font, fontsize=size) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


class Renderer:
    """Paginated US Letter portrait text renderer over a fitz document."""

    def __init__(self, fitz, doc):
        self.fitz = fitz
        self.doc = doc
        self.page = None  # created lazily on first section/page break
        self.y = MARGIN

    @property
    def pageno(self):
        return self.doc.page_count - 1

    def new_page(self):
        self.page = self.doc.new_page(width=LETTER[0], height=LETTER[1])
        self.y = MARGIN

    def _flow(self, lines, font, size, leading, indent=0, gap_after=0):
        if self.page is None:
            self.new_page()
        need = leading * len(lines)
        if self.y + need > LETTER[1] - MARGIN:
            self.new_page()
        for line in lines:
            self.page.insert_text((MARGIN + indent, self.y + size), line,
                                  fontsize=size, fontname=font)
            self.y += leading
        self.y += gap_after

    def h1(self, text):
        if self.y > MARGIN + 30:
            self.new_page()
        self._flow(wrap(self.fitz, text, "hebo", 16, CW), "hebo", 16, 21, gap_after=6)

    def h2(self, text):
        self.y += 6
        self._flow(wrap(self.fitz, text, "hebo", 12.5, CW), "hebo", 12.5, 17, gap_after=3)

    def h3(self, text):
        self.y += 4
        self._flow(wrap(self.fitz, text, "hebo", 11, CW), "hebo", 11, 15, gap_after=2)

    def para(self, text, size=10.5):
        self._flow(wrap(self.fitz, clean(text), "helv", size, CW), "helv", size, 14.5, gap_after=4)

    def bullet(self, text):
        ls = wrap(self.fitz, "- " + clean(text), "helv", 10.5, CW - 14)
        self._flow(ls, "helv", 10.5, 14.5, indent=14, gap_after=2)

    def tablerow(self, text, header=False):
        font, size = ("hebo", 8.5) if header else ("helv", 8.5)
        ls = wrap(self.fitz, text, font, size, CW)
        self._flow(ls, font, size, 11.5, gap_after=1)


def clean(s):
    return s.replace("**", "").replace("`", "").replace("~~", "").strip()


def md_section(path, start, end=None):
    """Lines from heading containing `start` up to (not incl.) heading containing `end`."""
    lines = open(path).read().splitlines()
    out, on = [], False
    for ln in lines:
        if ln.startswith("#") and start in ln:
            on = True
        elif on and end and ln.startswith("#") and end in ln:
            break
        if on:
            out.append(ln)
    return out


def render_md(r, lines, skip_first_heading=False):
    first = True
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("|"):
            if set(s) <= set("|-: "):
                continue
            cells = [clean(c) for c in s.strip("|").split("|")]
            header = any(h in cells[0].lower() for h in ("item", "ref", "output", "control", "symptom")) \
                if cells else False
            r.tablerow(" | ".join(cells), header=header)
        elif s.startswith("### "):
            r.h3(clean(s[4:]))
        elif s.startswith("## "):
            if first and skip_first_heading:
                first = False
                continue
            r.h2(clean(s[3:]))
        elif s.startswith("# "):
            if first and skip_first_heading:
                first = False
                continue
            r.h1(clean(s[2:]))
        elif s.startswith("- "):
            r.bullet(s[2:])
        elif s.startswith("> "):
            r.para(s[2:])
        else:
            r.para(s)
        first = False


def panel_diagram_page(doc, fitz):
    """Draw panel hole diagram (not to scale) from panel/holes.json."""
    data = json.load(open(os.path.join(ROOT, "panel", "holes.json")))
    page = doc.new_page(width=LETTER[0], height=LETTER[1])
    Wmm, Hmm = data["panel"]["width_mm"], data["panel"]["height_mm"]
    avail_w, avail_h = CW, LETTER[1] - 330
    s = min(avail_w / Wmm, avail_h / Hmm)  # pt per mm
    pw, ph = Wmm * s, Hmm * s
    x0, y0 = (LETTER[0] - pw) / 2, 150
    page.insert_text((MARGIN, 52), "Panel D - hole diagram (not to scale)", fontsize=16, fontname="hebo")
    page.insert_text((MARGIN, 72), f"Panel {Wmm:.1f} x {Hmm:.1f} mm, {data['panel']['thickness_mm']:.1f} mm thick. "
                                   "x from left edge, y from top edge (mm).", fontsize=10.5, fontname="helv")
    page.draw_rect(fitz.Rect(x0, y0, x0 + pw, y0 + ph), color=(0, 0, 0), width=1.2)
    for h in data["holes"]:
        cx, cy = x0 + h["x_mm"] * s, y0 + h["y_mm_from_top"] * s
        if h["kind"] == "mounting_slot":
            # stadium polygon: straight top/bottom + semicircular ends
            import math as _m
            hl = (h["slot_length_mm"] - h["slot_width_mm"]) * s / 2  # centre offset of end arcs
            rr = h["slot_width_mm"] * s / 2
            pts = [(cx - hl, cy - rr), (cx + hl, cy - rr)]
            for i in range(1, 9):
                a = -_m.pi / 2 + _m.pi * i / 8
                pts.append((cx + hl + rr * _m.cos(a), cy + rr * _m.sin(a)))
            pts.append((cx - hl, cy + rr))
            for i in range(1, 8):
                a = _m.pi / 2 + _m.pi * i / 8
                pts.append((cx - hl + rr * _m.cos(a), cy + rr * _m.sin(a)))
            page.draw_polyline(pts, color=(0, 0, 0), closePath=True)
            ly = cy + rr + 10 if h["y_mm_from_top"] < 20 else cy - rr - 3
            page.insert_text((cx + 3, ly), f"{h['name']}", fontsize=6.5, fontname="helv")
        else:
            page.draw_circle(fitz.Point(cx, cy), h["diameter_mm"] * s / 2, color=(0, 0, 0))
    for lab in data["labels"]:
        cx, cy = x0 + lab["x_centre_mm"] * s, y0 + lab["y_centre_mm_from_top"] * s
        tw = fitz.get_text_length(lab["text"], fontname="hebo", fontsize=8)
        page.insert_text((cx - tw / 2, cy), lab["text"], fontsize=8, fontname="hebo")
    # dimension notes
    ny = y0 + ph + 26
    for note in ["Mounting slots 3.2 x 7.45 mm, centres 7.62 mm from side edges, 3.0 mm from ends "
                 "(per ~/Downloads templates).",
                 "Print flat front-up on Prusa Mini+, PETG/ASA, 0.2 mm layers, >=4 perimeters, >=40% infill. "
                 "Holes oversized 0.2 mm - ream to fit, do not force nuts.",
                 "Full spec: README.md sections 3 and 5. Machine-readable: panel/holes.json."]:
        for line in wrap(fitz, note, "helv", 10.5, CW):
            page.insert_text((MARGIN, ny), line, fontsize=10.5, fontname="helv")
            ny += 14.5
    return doc.page_count - 1


def main():
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    # fresh source PDFs first (regenerates SVGs + individual PDFs)
    subprocess.run([sys.executable, os.path.join(HERE, "export_pdfs.py")], check=True,
                   env={**os.environ, "PYTHONPATH": os.pathsep.join(
                       p for p in [os.environ.get("PYTHONPATH", ""), "/tmp/euro/pylibs"] if p)})

    doc = fitz.open()
    cover = doc.new_page(width=LETTER[0], height=LETTER[1])
    cover.insert_text((MARGIN, 90), "EURO VCO", fontsize=34, fontname="hebo")
    cover.insert_text((MARGIN, 122), "3U Eurorack analog VCO - discrete matched-pair core", fontsize=16, fontname="helv")
    cover.insert_text((MARGIN, 146), "BUILD MANUAL - everything in build order", fontsize=13, fontname="hebo")
    cover.insert_text((MARGIN, 176), "Rev B specification. Not bench-verified: build, calibrate (section J), measure before claiming accuracy.",
                      fontsize=11, fontname="helv", color=(0.75, 0, 0))
    y = 215
    cover.insert_text((MARGIN, y), "How to use this manual:", fontsize=13, fontname="hebo")
    for line in [
        "Sections follow the physical build order A-K. Work top to bottom.",
        "Pages F and H are TRUE 1:1 - print those at 100% (check the 50 mm bar).",
        "Section G (schematic) is fit-to-page vector on US Letter landscape.",
        "Tick off underside links (section H checklist) as you solder them.",
        "Power off for ribbon-cable changes. Bench supply limit 100 mA/rail on first power.",
    ]:
        y += 20
        for wl in wrap(fitz, line, "helv", 11, CW):
            cover.insert_text((MARGIN, y), wl, fontsize=11, fontname="helv")
            y += 15
    y += 14
    cover.insert_text((MARGIN, y), "Contents (in build order):", fontsize=13, fontname="hebo")
    contents_y = y + 26
    starts = {}

    r = Renderer(fitz, doc)
    readme = os.path.join(ROOT, "README.md")
    wiring = os.path.join(ROOT, "WIRING.md")
    bom = os.path.join(ROOT, "BOM.md")

    def section(key, title):
        # start on a fresh page unless the current page is still empty
        if r.page is None or r.y > MARGIN + 5:
            r.new_page()
        starts[key] = r.pageno
        r.h1(title)
        return r.pageno

    # A spec
    section("A", "A - Spec at a glance")
    render_md(r, md_section(readme, "## 2. Electrical", "## 3. Panel"))
    # B BOM
    section("B", "B - Bill of materials")
    render_md(r, md_section(bom, "# BOM"), skip_first_heading=True)
    # C matched pair + safety
    section("C", "C - Matched pair, tempco resistor & safety")
    render_md(r, md_section(readme, "## 9. Matched", "## 10. Sources"))
    render_md(r, md_section(readme, "## 11. Safety", "## 12. Files"))
    # D panel print (text + diagram)
    section("D", "D - Print the panel")
    render_md(r, md_section(readme, "## 3. Panel spec", "## 4. Power"))
    render_md(r, md_section(readme, "## 5. Printing", "## 6. Circuit"))
    starts["D-diagram"] = panel_diagram_page(doc, fitz)
    # E power verify
    section("E", "E - Power header: verify first")
    render_md(r, md_section(wiring, "## 2. Power header", "## 3. U1 core"))
    # F top 1:1 (insert verbatim)
    r.new_page()
    starts["F"] = r.pageno
    r.h1("F - Place components (perfboard top, true 1:1)")
    r.para("Print at 100% and check the 50 mm bar. Place every part by (col,row) on the 15x41 grid. "
           "JPWR pin 1 at (2,2) = -12V end. Q1/Q2 glued together, R6 tempco against them.")
    doc.insert_pdf(fitz.open(os.path.join(HERE, "perfboard_top_Letter_1-1.pdf")))
    # G schematic (landscape page inserted verbatim)
    r.new_page()
    starts["G"] = r.pageno
    r.h1("G - Schematic")
    r.para("Fit-to-page vector on US Letter landscape (separately: perfboard/wiring_diagram_Letter.pdf). "
           "Matching net stubs are the same net; crossing without a dot = no connection.")
    doc.insert_pdf(fitz.open(os.path.join(HERE, "wiring_diagram_Letter.pdf")))
    # H underside 1:1 + links
    r.new_page()
    starts["H"] = r.pageno
    r.h1("H - Underside wiring")
    r.para("Underside 1:1 page first (mirrored X), then the links checklist. "
           "Bridge OK = safe solder bridge; unmarked = insulated wire. Tick off as you go.")
    doc.insert_pdf(fitz.open(os.path.join(HERE, "perfboard_underside_Letter_1-1.pdf")))
    doc.insert_pdf(fitz.open(os.path.join(HERE, "perfboard_links_Letter.pdf")))
    r.new_page()
    # I panel wiring + build order
    section("I", "I - Panel wiring, build order & first power-up")
    render_md(r, md_section(wiring, "## 7. Panel wiring", "## 9. Fault"))
    # J calibration
    section("J", "J - Calibration")
    render_md(r, md_section(readme, "## 8. Calibration", "## 9. Matched"))
    # K faults
    section("K", "K - Fault quick-checks")
    render_md(r, md_section(wiring, "## 9. Fault"))

    # contents page numbers onto cover (reload page 0: PyMuPDF page objects
    # can go stale after insert_pdf operations)
    cover = doc.load_page(0)
    labels = [
        ("A", "Spec at a glance"), ("B", "Bill of materials"),
        ("C", "Matched pair, tempco & safety"), ("D", "Print the panel (+ hole diagram)"),
        ("E", "Power header - verify first"), ("F", "Place components (perfboard top, 1:1)"),
        ("G", "Schematic (wiring diagram)"), ("H", "Underside wiring (1:1 + links checklist)"),
        ("I", "Panel wiring, build order & first power-up"), ("J", "Calibration"),
        ("K", "Fault quick-checks"),
    ]
    cy = contents_y
    for key, label in labels:
        pg = starts[key] + 1  # 1-based human page number
        cover.insert_text((MARGIN, cy), f"{key}. {label}", fontsize=12, fontname="helv")
        cover.insert_text((LETTER[0] - MARGIN, cy), f"p. {pg}", fontsize=12, fontname="hebo")
        cy += 21

    out = os.path.join(ROOT, "Euro_VCO_Build_Manual.pdf")
    doc.set_metadata({"title": "Euro VCO Build Manual (Rev B)",
                      "subject": "Build-order manual: BOM, panel, perfboard, schematic, wiring, calibration"})
    doc.save(out)
    print(f"wrote {out}: {doc.page_count} pages")
    for key, label in labels:
        print(f"  {key} {label}: p. {starts[key] + 1}")


if __name__ == "__main__":
    main()
