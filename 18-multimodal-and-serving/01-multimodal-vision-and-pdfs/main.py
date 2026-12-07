from __future__ import annotations

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
ASSETS_DIR = LESSON_DIR / "assets"
CHART_PATH = ASSETS_DIR / "cloud_spend_chart.png"
INVOICE_PDF_PATH = ASSETS_DIR / "vendor_invoice.pdf"


class QuarterSpend(BaseModel):
    quarter: str = Field(description="Quarter label like Q1, Q2, Q3, Q4.")
    amount_usd: float = Field(description="Spend amount in USD.")


class ChartSpendReport(BaseModel):
    """Structured telemetry extracted from a spend bar-chart image."""

    chart_title: str
    quarters: list[QuarterSpend]
    peak_quarter: str
    peak_amount_usd: float
    anomaly_note: str = Field(description="Any visual alert or spike callout visible on the chart.")


class InvoiceLine(BaseModel):
    description: str
    amount_usd: float


class ExtractedInvoice(BaseModel):
    """Structured FinOps fields extracted from a PDF invoice."""

    vendor_name: str
    invoice_number: str
    due_date: str
    line_items: list[InvoiceLine]
    total_due_usd: float


def load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    """Load a crisp scalable font when available, falling back to Pillow's sized default."""
    for candidate in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def generate_sample_assets() -> None:
    """Render a clean PNG bar chart and a PDF invoice into assets/."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    font_title = load_font(24)
    font_body = load_font(18)

    # 1. Generate cloud_spend_chart.png
    img = Image.new("RGB", (720, 420), color=(250, 251, 253))
    draw = ImageDraw.Draw(img)
    draw.text((40, 24), "2026 Quarterly Cloud Infrastructure Spend (USD)", fill=(20, 25, 35), font=font_title)
    draw.line([(70, 340), (660, 340)], fill=(90, 95, 110), width=3)
    draw.line([(70, 80), (70, 340)], fill=(90, 95, 110), width=3)

    bars = [
        ("Q1", 12000, (59, 130, 246), ""),
        ("Q2", 19500, (59, 130, 246), ""),
        ("Q3", 31000, (220, 38, 38), "SPIKE ALERT"),
        ("Q4", 24500, (59, 130, 246), ""),
    ]
    max_val = 35000
    for idx, (label, val, color, tag) in enumerate(bars):
        x0 = 115 + idx * 140
        x1 = x0 + 80
        bar_h = int((val / max_val) * 220)
        y0 = 340 - bar_h
        draw.rectangle([x0, y0, x1, 340], fill=color)
        draw.text((x0 + 22, 352), label, fill=(20, 25, 35), font=font_body)
        draw.text((x0 + 2, y0 - 26), f"${val:,}", fill=color, font=font_body)
        if tag:
            draw.text((x0 - 12, y0 - 52), tag, fill=(220, 38, 38), font=font_body)

    img.save(CHART_PATH, format="PNG")

    # 2. Generate vendor_invoice.pdf via Pillow
    inv = Image.new("RGB", (850, 620), color=(255, 255, 255))
    idraw = ImageDraw.Draw(inv)
    idraw.rectangle([40, 30, 810, 110], fill=(30, 41, 59))
    idraw.text((65, 55), "INVOICE  #INV-2026-409", fill=(255, 255, 255), font=font_title)

    idraw.text((60, 140), "Vendor: Northstar Cloud Ltd.", fill=(15, 23, 42), font=font_body)
    idraw.text((60, 175), "Bill To: Acme Engineering Corp", fill=(51, 65, 85), font=font_body)
    idraw.text((540, 140), "Issue Date: 2027-01-01", fill=(51, 65, 85), font=font_body)
    idraw.text((540, 175), "Due Date:   2027-01-31", fill=(15, 23, 42), font=font_body)

    idraw.line([(60, 230), (790, 230)], fill=(148, 163, 184), width=2)
    idraw.text((65, 245), "Line Item Description", fill=(15, 23, 42), font=font_body)
    idraw.text((630, 245), "Amount (USD)", fill=(15, 23, 42), font=font_body)
    idraw.line([(60, 280), (790, 280)], fill=(148, 163, 184), width=2)

    items = [
        ("Managed Kubernetes Cluster (Prod EU)", "$1,400.00"),
        ("Managed PostgreSQL High-Availability", "$650.00"),
        ("Cross-Region Data Egress (1.5 TB)", "$150.00"),
    ]
    y = 300
    for desc, amt in items:
        idraw.text((65, y), desc, fill=(30, 41, 59), font=font_body)
        idraw.text((650, y), amt, fill=(30, 41, 59), font=font_body)
        y += 45

    idraw.line([(60, 455), (790, 455)], fill=(30, 41, 59), width=2)
    idraw.text((470, 475), "TOTAL DUE:", fill=(15, 23, 42), font=font_title)
    idraw.text((645, 475), "$2,200.00", fill=(15, 23, 42), font=font_title)

    inv.save(INVOICE_PDF_PATH, format="PDF", resolution=150.0)


def encode_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    generate_sample_assets()
    print("=== Lesson 18-01: Multimodal Vision & PDF Structured Extraction ===\n")

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)

    # --- Part 1: Chart PNG Vision Extraction ---
    print(f"--- Part 1: Extracting Chart Data from {CHART_PATH.name} ---")
    chart_msg = HumanMessage(
        content=[
            {"type": "text", "text": "Extract all quarterly spend numbers, the peak quarter, and any alert annotations from this chart."},
            {"type": "image", "base64": encode_b64(CHART_PATH), "mime_type": "image/png"},
        ]
    )
    chart_report: ChartSpendReport = llm.with_structured_output(ChartSpendReport).invoke([chart_msg])
    print(f"Title: {chart_report.chart_title}")
    print(f"Quarters: {[(q.quarter, q.amount_usd) for q in chart_report.quarters]}")
    print(f"Peak: {chart_report.peak_quarter} (${chart_report.peak_amount_usd:,.2f}) | Alert: {chart_report.anomaly_note}\n")

    # --- Part 2: Native PDF Invoice Extraction + Deterministic Math Check ---
    print(f"--- Part 2: Extracting FinOps Invoice from {INVOICE_PDF_PATH.name} ---")
    pdf_msg = HumanMessage(
        content=[
            {"type": "text", "text": "Extract the vendor, invoice number, due date, all line items, and total due from this PDF."},
            {"type": "file", "base64": encode_b64(INVOICE_PDF_PATH), "mime_type": "application/pdf"},
        ]
    )
    invoice: ExtractedInvoice = llm.with_structured_output(ExtractedInvoice).invoke([pdf_msg])
    line_sum = round(sum(item.amount_usd for item in invoice.line_items), 2)
    math_ok = abs(line_sum - round(invoice.total_due_usd, 2)) < 0.01

    print(f"Vendor: {invoice.vendor_name} | Invoice: {invoice.invoice_number} | Due: {invoice.due_date}")
    for item in invoice.line_items:
        print(f"  - {item.description}: ${item.amount_usd:,.2f}")
    print(f"Extracted Total: ${invoice.total_due_usd:,.2f} | Computed Line Sum: ${line_sum:,.2f} | Math Valid={math_ok}")


if __name__ == "__main__":
    main()
