#!/usr/bin/env python3
"""Export print-ready PDFs from the perfboard/schematic SVGs.

Outputs (in perfboard/):
  perfboard_top_A4_1-1.pdf        A4 portrait, drawing at TRUE 1:1 scale
  perfboard_underside_A4_1-1.pdf  A4 portrait, drawing at TRUE 1:1 scale
  perfboard_links_A4.pdf          A4 portrait checklist (from perfboard_links.md)
  wiring_diagram_A4.pdf           A4 landscape, fitted (not to scale)
  wiring_diagram_A3.pdf           A3 landscape, fitted (larger text)

1:1 pages carry crop marks + a 50 mm scale bar: print at 100% ("Actual
size", no fit-to-page) and measure the bar. Schematic pages are
fit-to-page vector - legible on A3, usable on A4.

Requirements: rsvg-convert (librsvg) on PATH, PyMuPDF (`pip install pymupdf`).
Run: python3 perfboard/export_pdfs.py
"""
import html
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MM = 72.0 / 25.4  # points per mm

A4 = (595.28, 841.89)
A4_LAND = (841.89, 595.28)
A3_LAND = (1190.55, 841.89)


def svg_to_pdf(svg, out):
    subprocess.run(["rsvg-convert", "-f", "pdf", svg, "-o", out], check=True)


def crop_marks(page, rect, inset=7, length=14):
    x0, y0, x1, y1 = rect.x0, rect.y0, rect.x1, rect.y1
    for cx, cy, dx, dy in [(x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)]:
        page.draw_line((cx + dx * inset, cy), (cx + dx * (inset + length), cy), color=(0, 0, 0), width=0.7)
        page.draw_line((cx, cy + dy * inset), (cx, cy + dy * (inset + length)), color=(0, 0, 0), width=0.7)


def perfboard_page(fitz, src_pdf, title, subtitle):
    """Embed src PDF page at 1:1 (zoom=1 pt-for-pt) centred on A4 portrait."""
    src = fitz.open(src_pdf)
    sp = src[0].rect
    doc = fitz.open()
    page = doc.new_page(width=A4[0], height=A4[1])
    x0 = (A4[0] - sp.width) / 2
    y0 = 190
    rect = fitz.Rect(x0, y0, x0 + sp.width, y0 + sp.height)
    page.show_pdf_page(rect, src, 0)
    crop_marks(page, rect)
    page.insert_text((36, 40), title, fontsize=17, fontname="hebo")
    page.insert_text((36, 60), subtitle, fontsize=11, fontname="helv")
    page.insert_text((36, 76), "Print at 100% / Actual size - DO NOT use fit-to-page. Check the 50 mm bar below with a ruler.",
                     fontsize=11, fontname="hebo", color=(0.75, 0, 0))
    # 50 mm scale bar under the drawing
    by = rect.y1 + 26
    page.draw_line((x0, by), (x0 + 50 * MM, by), color=(0, 0, 0), width=1.2)
    for dx in (0, 25 * MM, 50 * MM):
        page.draw_line((x0 + dx, by - 4), (x0 + dx, by + 4), color=(0, 0, 0), width=1.2)
    page.insert_text((x0, by + 18), "0        25        50 mm - must measure exactly 50.0 mm", fontsize=10, fontname="helv")
    page.insert_text((36, A4[1] - 30), "Euro VCO perfboard - 15x41 holes, 2.54 mm pitch. Underside view is mirrored in X.",
                     fontsize=10, fontname="helv", color=(0.3, 0.3, 0.3))
    assert abs(rect.width - sp.width) < 0.6 and abs(rect.height - sp.height) < 0.6
    return doc, sp


def schematic_page(fitz, src_pdf, page_size, footer):
    src = fitz.open(src_pdf)
    sp = src[0].rect
    doc = fitz.open()
    page = doc.new_page(width=page_size[0], height=page_size[1])
    margin = 36
    scale = min((page_size[0] - 2 * margin) / sp.width, (page_size[1] - 2 * margin - 24) / sp.height)
    w, h = sp.width * scale, sp.height * scale
    x0, y0 = (page_size[0] - w) / 2, margin
    page.show_pdf_page(fitz.Rect(x0, y0, x0 + w, y0 + h), src, 0)
    page.insert_text((x0, page_size[1] - 18), footer, fontsize=10, fontname="helv", color=(0.3, 0.3, 0.3))
    return doc


def links_pdf(fitz, md_path, out):
    """Render perfboard_links.md (## headings + '-' bullets), manual pagination."""
    blocks = [("h1", "Euro VCO - perfboard underside links"),
              ("p", "Tick each link off as soldered. Coords (col,row) on the 15x41 grid, "
                    "component side; underside drawing is mirrored in X. "
                    "'bridge OK' = safe solder bridge; unmarked = insulated wire.")]
    for ln in open(md_path).read().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("# Underside") or ln.startswith("Wire/solder") or ln.startswith("on the 15x41"):
            continue
        if ln.startswith("## "):
            blocks.append(("h2", ln[3:]))
        elif ln.startswith("- "):
            blocks.append(("li", ln[2:]))
        else:
            blocks.append(("p", ln))
    doc = fitz.open()
    x0, ytop, x1, ybot = 42, 42, A4[0] - 42, A4[1] - 42
    page = doc.new_page(width=A4[0], height=A4[1])
    y = ytop

    def wrap(text, font, size, width):
        words, lines, cur = text.split(), [], ""
        for wd in words:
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

    for kind, text in blocks:
        if kind == "h1":
            font, size, leading, indent = "hebo", 17, 22, 0
        elif kind == "h2":
            font, size, leading, indent = "hebo", 12.5, 18, 0
        elif kind == "li":
            font, size, leading, indent = "helv", 10, 13, 14
            text = "- " + text
        else:
            font, size, leading, indent = "helv", 10, 13, 0
        ls = wrap(text, font, size, (x1 - x0) - indent)
        need = leading * len(ls) + (6 if kind in ("h1", "h2") else 0)
        if y + need > ybot:
            page = doc.new_page(width=A4[0], height=A4[1])
            y = ytop
        y += 6 if kind == "h2" else 0
        for line in ls:
            page.insert_text((x0 + indent, y + size), line, fontsize=size, fontname=font)
            y += leading
        y += 4 if kind == "h1" else 0
    doc.set_metadata({"title": "Euro VCO - perfboard underside links"})
    doc.save(out)
    return len(doc)


def main():
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            print("PyMuPDF not found: pip install pymupdf", file=sys.stderr)
            raise SystemExit(1)
    if not shutil.which("rsvg-convert"):
        print("rsvg-convert not found (install librsvg)", file=sys.stderr)
        raise SystemExit(1)

    # regenerate SVGs first so PDFs always match the generators
    subprocess.run([sys.executable, os.path.join(HERE, "generate_perfboard.py")], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "generate_schematic.py")], check=True)

    tmp = tempfile.mkdtemp(prefix="euro-vco-pdf-")
    jobs = []
    for name, svg, title, sub in [
        ("perfboard_top_A4_1-1.pdf", "perfboard_top.svg", "Euro VCO - perfboard TOP (component side)",
         "15x41 holes, 2.54mm pitch. JPWR pin1 at (2,2). Sockets U1/U2/U3 cols 3/6."),
        ("perfboard_underside_A4_1-1.pdf", "perfboard_underside.svg", "Euro VCO - perfboard UNDERSIDE (mirrored X)",
         "Underside wire links. Solid = wire, dashed = solder bridge OK. Pad IDs in perfboard_links.md."),
    ]:
        src = os.path.join(tmp, name.replace(".pdf", "_src.pdf"))
        svg_to_pdf(os.path.join(HERE, svg), src)
        doc, sp = perfboard_page(fitz, src, title, sub)
        doc.set_metadata({"title": title, "subject": "Euro VCO perfboard, print at 100%"})
        out = os.path.join(HERE, name)
        doc.save(out)
        jobs.append((name, f"1:1, drawing {sp.width / MM:.1f} x {sp.height / MM:.1f} mm"))

    for name, size, label in [("wiring_diagram_A4.pdf", A4_LAND, "A4 landscape"),
                              ("wiring_diagram_A3.pdf", A3_LAND, "A3 landscape")]:
        src = os.path.join(tmp, "schem_src.pdf")
        if not os.path.exists(src):
            svg_to_pdf(os.path.join(HERE, "wiring_diagram.svg"), src)
        footer = (f"Euro VCO wiring diagram ({label}, fit-to-page vector, not to scale). "
                  "Matching net stubs are the same net; crossing without a dot = no connection. Print A3 for larger text.")
        doc = schematic_page(fitz, src, size, footer)
        doc.set_metadata({"title": "Euro VCO - wiring diagram", "subject": label})
        doc.save(os.path.join(HERE, name))
        jobs.append((name, label + ", fitted"))

    n = links_pdf(fitz, os.path.join(HERE, "perfboard_links.md"), os.path.join(HERE, "perfboard_links_A4.pdf"))
    jobs.append(("perfboard_links_A4.pdf", f"A4 portrait, {n} page(s)"))

    for name, desc in jobs:
        print(f"wrote perfboard/{name}  ({desc})")


if __name__ == "__main__":
    main()
