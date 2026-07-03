"""
Turns a finished research report into:
1. A downloadable PDF (generate_pdf)
2. A shareable image link via ImgBB (get_shareable_image_link)

Both are optional add-ons on top of the core agent pipeline in app.py.
"""

import io
import re
import base64
import textwrap

import requests
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

from utils.helper import get_env


# --------------------------------------------------
# PDF export
# --------------------------------------------------

def _latin1_safe(text: str) -> str:
    """fpdf2's built-in fonts only support latin-1. Strip anything outside
    that range (emoji, smart quotes, etc.) rather than crashing on export."""
    return text.encode("latin-1", "ignore").decode("latin-1")


def _write(pdf: FPDF, text: str, h: float = 6) -> None:
    """multi_cell in fpdf2 can leave the cursor at an odd x position after
    a line that fills the width exactly, which then raises 'not enough
    horizontal space' on the next call. Resetting x to the left margin
    before every call avoids that."""
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, h, text)


def generate_pdf(topic: str, notes: str, critique: str, final_report: str) -> bytes:
    """Builds a simple, clean PDF from the three agent outputs.
    Returns raw PDF bytes, ready for st.download_button."""

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    _write(pdf, _latin1_safe("ResearchPilot AI Report"), 10)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(90, 90, 90)
    _write(pdf, _latin1_safe(f"Topic: {topic}"), 8)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    sections = [
        ("Final Report", final_report),
        ("Research Notes", notes),
        ("Critique", critique),
    ]

    for title, body in sections:
        pdf.set_font("Helvetica", "B", 14)
        _write(pdf, _latin1_safe(title), 9)
        pdf.set_font("Helvetica", "", 11)
        # Markdown headers (#, ##, ###) just get bolded, no other parsing
        for line in _latin1_safe(body or "").split("\n"):
            stripped = line.strip()
            if stripped.startswith("#"):
                pdf.set_font("Helvetica", "B", 12)
                _write(pdf, stripped.lstrip("#").strip(), 7)
                pdf.set_font("Helvetica", "", 11)
            else:
                _write(pdf, line, 6)
        pdf.ln(4)

    return bytes(pdf.output(dest="S"))


# --------------------------------------------------
# Shareable image link (ImgBB)
# --------------------------------------------------

def _render_report_image(topic: str, final_report: str, width: int = 1000) -> bytes:
    """Renders the report as a simple word-wrapped PNG so it can be
    uploaded to ImgBB (ImgBB hosts images, not PDFs/text)."""

    try:
        font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
        font_body = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    wrapped_lines = [f"Topic: {topic}", ""]
    for paragraph in (final_report or "").split("\n"):
        wrapped_lines.extend(textwrap.wrap(paragraph, width=95) or [""])

    line_height = 22
    height = 100 + line_height * len(wrapped_lines)
    img = Image.new("RGB", (width, max(height, 300)), "white")
    draw = ImageDraw.Draw(img)

    draw.text((30, 20), "ResearchPilot AI — Report", font=font_title, fill="black")
    y = 70
    for line in wrapped_lines:
        draw.text((30, y), line, font=font_body, fill="black")
        y += line_height

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_shareable_image_link(topic: str, final_report: str) -> str:
    """Renders the report to an image and uploads it to ImgBB.
    Returns the public image URL. Raises on failure."""

    api_key = get_env("IMGBB_API_KEY")
    image_bytes = _render_report_image(topic, final_report)
    image_b64 = base64.b64encode(image_bytes).decode()

    resp = requests.post(
        "https://api.imgbb.com/1/upload",
        data={
            "key": api_key,
            "image": image_b64,
            "name": re.sub(r"[^a-zA-Z0-9_-]", "_", topic)[:60] or "report",
        },
        timeout=30,
    )
    data = resp.json()
    if not data.get("success"):
        raise RuntimeError(data.get("error", {}).get("message", "ImgBB upload failed"))

    return data["data"]["url"]
