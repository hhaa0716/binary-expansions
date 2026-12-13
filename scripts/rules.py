# SPDX-License-Identifier: MIT
"""Draw the running rules as a lightweight vector underlay."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

out = Path(__file__).resolve().parents[1] / ".build" / "media"
out.mkdir(parents=True, exist_ok=True)
# With a dynamic font the default preamble contains no unused Helvetica resource.
pdfmetrics.registerFont(TTFont("FrameFont", "Vera.ttf"))
palettes = ("126458", "2B5486", "83432D")
for n, col in enumerate(palettes, 1):
    pdf = Canvas(
        str(out / f"rules-{n}.pdf"),
        pagesize=A4,
        invariant=1,
        initialFontName="FrameFont",
    )
    pdf.setTitle("Binary expansions")
    pdf.setAuthor("")
    pdf.setCreator("ReportLab")
    x, right = 25 * mm, A4[0] - 25 * mm
    y = A4[1] - 18.6 * mm
    pdf.setStrokeColor(HexColor("#BCC8CE"))
    pdf.setLineWidth(0.45)
    pdf.line(x, y, right, y)
    pdf.line(x, 18.6 * mm, right, 18.6 * mm)
    pdf.setStrokeColor(HexColor("#" + col))
    pdf.setLineWidth(1.5)
    pdf.line(x, y, x + 12 * mm, y)
    pdf.showPage()
    pdf.save()
