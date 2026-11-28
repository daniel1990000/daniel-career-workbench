"""Render the selected résumé template with local embedded fonts."""
import argparse
import json
from pathlib import Path
import subprocess
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "dist" / "current-applications"
FONTS = ROOT / "dist" / "assets" / "fonts"
LEFT, RIGHT = 43, 569
CONTENT = 148
ACCENT = colors.HexColor("#31544C")
TEXT = colors.HexColor("#26251F")
MUTED = colors.HexColor("#56544E")
RULE = colors.HexColor("#DCD9D1")
DEGREES = {
    "ba": ("University of Greenwich", "2023", "BA (Hons) Marketing Management | 2:1"),
    "msc": ("King’s College London", "Awarded Jan 2025", "MSc Climate Change: Environment, Science & Policy | Merit"),
}


def registration():
    for name, file in [
        ("Libre", "LibreFranklin.ttf"),
        ("LibreBold", "LibreFranklin-Bold.ttf"),
        ("News", "Newsreader.ttf"),
        ("NewsItalic", "Newsreader-Italic.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))


def paragraph(pdf, text, x, y, width, font="Libre", size=10.8, leading=15.7):
    style = ParagraphStyle("text", fontName=font, fontSize=size, leading=leading, textColor=TEXT)
    block = Paragraph(escape(text), style)
    _, height = block.wrap(width, 700)
    block.drawOn(pdf, x, y - height)
    return y - height


def heading(pdf, label, y):
    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(.6)
    pdf.line(LEFT, y, RIGHT, y)
    y -= 13
    pdf.setFillColor(ACCENT)
    pdf.setFont("LibreBold", 8.25)
    pdf.drawString(LEFT, y - 7, label)
    return y


def header(pdf, subtitle, include_site=False):
    pdf.setTitle("Daniel Spurr | " + subtitle)
    pdf.setAuthor("Daniel Spurr")
    pdf.setFillColor(TEXT)
    pdf.setFont("News", 35)
    pdf.drawString(LEFT, 730, "Daniel Spurr")
    pdf.setFont("LibreBold", 9.2)
    pdf.setFillColor(ACCENT)
    pdf.drawString(LEFT, 707, subtitle.upper())
    pdf.setFillColor(MUTED)
    pdf.setFont("Libre", 9.5)
    for i, contact in enumerate(["danielspurr60@gmail.com", "(437) 432-1860", "Toronto, ON"]):
        pdf.drawRightString(RIGHT, 743 - 13 * i, contact)
    if include_site:
        pdf.drawRightString(RIGHT, 704, "sciencedaniel.ca")
        pdf.linkURL("https://sciencedaniel.ca/", (498, 701, RIGHT, 714), relative=0)
    pdf.setStrokeColor(TEXT)
    pdf.setLineWidth(1.4)
    pdf.line(LEFT, 692, RIGHT, 692)


def make_resume(path, data):
    pdf = canvas.Canvas(str(path), pagesize=letter, pageCompression=1)
    header(pdf, data["label"], "msc" in data["education"])
    y = heading(pdf, "SUMMARY", 679)
    y = paragraph(pdf, data["summary"], CONTENT, y, RIGHT - CONTENT, "News", 13.2, 18.3) - 15
    y = heading(pdf, "EXPERIENCE", y)
    for employer, date, role, bullets in data["experience"]:
        pdf.setFillColor(TEXT)
        pdf.setFont("LibreBold", 11.0)
        pdf.drawString(CONTENT, y - 9, employer)
        if date:
            pdf.setFillColor(MUTED)
            pdf.setFont("Libre", 9.0)
            pdf.drawRightString(RIGHT, y - 9, date)
        y = paragraph(pdf, role, CONTENT, y - 14, RIGHT - CONTENT, "NewsItalic", 11.8, 13.8) - 5
        for bullet in bullets:
            pdf.setFillColor(ACCENT)
            pdf.circle(CONTENT + 2, y - 6, 1.2, stroke=0, fill=1)
            y = paragraph(pdf, bullet, CONTENT + 12, y, RIGHT - CONTENT - 12) - 4
        y -= 9
    y = heading(pdf, "EDUCATION", y)
    for degree in data["education"]:
        institute, year, name = DEGREES[degree]
        pdf.setFillColor(TEXT)
        pdf.setFont("LibreBold", 11.0)
        pdf.drawString(CONTENT, y - 9, institute)
        pdf.setFont("Libre", 9.2)
        pdf.drawRightString(RIGHT, y - 9, year)
        y = paragraph(pdf, name, CONTENT, y - 14, RIGHT - CONTENT, "NewsItalic", 11.6, 14.2) - 10
    y = heading(pdf, "SKILLS", y - 3)
    if paragraph(pdf, data["skills"], CONTENT, y, RIGHT - CONTENT) < 45:
        raise ValueError(f"Résumé exceeds template space: {path}")
    pdf.save()


def make_letter(path, data):
    pdf = canvas.Canvas(str(path), pagesize=letter, pageCompression=1)
    header(pdf, data["label"], True)
    y = 660
    for value in [
        "November 28, 2026",
        data["employer"],
        f'{data["role"]} | {data["requisition"]}',
        "Dear Hiring Committee,",
        *data["letter"],
        "I’m really interested in the role and I’d love to hear back.",
        "Kind regards,",
        "Daniel",
    ]:
        spacing = 3 if value == "Kind regards," else 13
        y = paragraph(pdf, value, LEFT, y, RIGHT - LEFT, size=11.4, leading=17.2) - spacing
    if y < 45:
        raise ValueError(f"Letter exceeds template space: {path}")
    pdf.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("slugs", nargs="*")
    selected = parser.parse_args().slugs
    registration()
    for slug, data in json.loads(Path(__file__).with_name("applications.json").read_text()).items():
        if selected and slug not in selected:
            continue
        folder = OUTPUT / slug
        folder.mkdir(parents=True, exist_ok=True)
        resume = folder / "Daniel_Spurr_resume.pdf"
        make_resume(resume, data)
        if "letter" in data:
            cover = folder / "Daniel_Spurr_cover_letter.pdf"
            make_letter(cover, data)
            if data.get("combine"):
                combined = folder / "Daniel_Spurr_application.pdf"
                combined.unlink(missing_ok=True)
                subprocess.run(["pdfunite", str(cover), str(resume), str(combined)], check=True)
