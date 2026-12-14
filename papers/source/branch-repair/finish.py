"""Optional page furniture for the typeset note. Requires reportlab and pymupdf."""
import io
import sys
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import fitz


def finish(source, dest):
    book = fitz.open(source)
    assert len(book) == 6
    stream = io.BytesIO()
    w, h = book[0].rect.width, book[0].rect.height
    c = Canvas(stream, pagesize=(w, h), invariant=1)
    ink, teal, subtle, hairline = map(HexColor, ["#152C3B", "#00665E", "#425A6B", "#BDD4D4"])
    x = .76 * 72
    for num in range(1, len(book) + 1):
        c.setFillColor(teal)
        c.rect(x, h-42.5, 3.5, 10, fill=1, stroke=0)
        c.rect(x+6.5, h-42.5, 3.5, 6, fill=1, stroke=0)
        c.rect(x+13, h-42.5, 3.5, 10, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 9.15)
        c.setFillColor(ink)
        c.drawString(x+24, h-41, "BOOLEAN LOCK LAB")
        c.setFillColor(subtle)
        c.setFont("Helvetica", 8.8)
        c.drawRightString(w-x, h-41, "RESEARCH NOTE    /    13 DEC 2026")
        c.setStrokeColor(hairline)
        c.setLineWidth(.65)
        c.line(x, h-54, w-x, h-54)
        c.line(x, 51, w-x, 51)
        c.setFillColor(subtle)
        c.setFont("Helvetica", 9.2)
        c.drawString(x, 33, "Finding safe choices in 3-SAT")
        c.setFillColor(teal)
        c.setFont("Helvetica-Bold", 9.2)
        c.drawRightString(w-x, 33, f"{num}    /    {len(book)}")
        c.showPage()
    c.save()
    overlay = fitz.open(stream=stream.getvalue(), filetype="pdf")
    for i, page in enumerate(book):
        page.show_pdf_page(page.rect, overlay, i)
    book.set_metadata(dict(title="Finding safe choices in 3-SAT", author="Boolean Lock Lab",
                           subject="Failed-literal reasoning and satisfiability-preserving repairs",
                           keywords="3-SAT, satisfiability, unit propagation, partial assignments"))
    book.save(dest, deflate=True, garbage=4)
    book.close()


if __name__ == "__main__":
    finish(Path(sys.argv[1]), Path(sys.argv[2]))
