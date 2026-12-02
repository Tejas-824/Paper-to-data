"""Makes fake GST invoices with known answers.

Run:  python evals/generate_invoices.py --count 30
"""
import argparse
import json
import random
import string
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from faker import Faker
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from degrade import make_photo, make_scanned

fake = Faker("en_IN")
OUT = Path(__file__).parent / "datasets" / "invoices"

STATE_CODES = ["27", "29", "07", "33", "24", "09"]
ITEMS = [
    ("Laptop stand", "8302"), ("USB cable", "8544"), ("Office chair", "9401"),
    ("Printer paper", "4802"), ("LED bulb", "8539"), ("Notebook", "4820"),
    ("Wireless mouse", "8471"), ("Steel bottle", "7323"),
]
# two layouts, so the model cannot just memorise one format
LABELS = {
    "classic": {"no": "Invoice No", "date": "Date", "buyer": "Bill to", "total": "Total"},
    "compact": {"no": "Inv #", "date": "Dated", "buyer": "Buyer", "total": "Grand Total"},
}


def make_gstin() -> str:
    pan = (
        "".join(random.choices(string.ascii_uppercase, k=5))
        + "".join(random.choices(string.digits, k=4))
        + random.choice(string.ascii_uppercase)
    )
    return f"{random.choice(STATE_CODES)}{pan}{random.randint(1, 9)}Z{random.choice(string.digits + string.ascii_uppercase)}"


def make_invoice() -> dict:
    items = []
    for name, hsn in random.sample(ITEMS, random.randint(2, 5)):
        qty = random.randint(1, 20)
        rate = round(random.uniform(50, 2500), 2)
        items.append({
            "description": name, "hsn_code": hsn, "quantity": qty,
            "rate": rate, "amount": round(qty * rate, 2),
        })

    subtotal = round(sum(i["amount"] for i in items), 2)
    seller_gstin, buyer_gstin = make_gstin(), make_gstin()

    # same state: CGST + SGST. Different state: IGST
    if seller_gstin[:2] == buyer_gstin[:2]:
        cgst = sgst = round(subtotal * 0.09, 2)
        igst = None
    else:
        cgst = sgst = None
        igst = round(subtotal * 0.18, 2)

    total = round(subtotal + (cgst or 0) + (sgst or 0) + (igst or 0), 2)
    when = date.today() - timedelta(days=random.randint(0, 365))

    return {
        "invoice_number": f"INV/{when.year}/{random.randint(100, 9999)}",
        "invoice_date": when.isoformat(),
        "seller_name": fake.company(),
        "seller_gstin": seller_gstin,
        "buyer_name": fake.company(),
        "buyer_gstin": buyer_gstin,
        "line_items": items,
        "subtotal": subtotal, "cgst": cgst, "sgst": sgst, "igst": igst,
        "total_amount": total,
    }


def draw_pdf(inv: dict, path: Path, layout: str) -> None:
    labels = LABELS[layout]
    c = canvas.Canvas(str(path), pagesize=A4)
    _, height = A4

    c.setFont("Helvetica-Bold", 18 if layout == "classic" else 14)
    c.drawString(40, height - 50, "TAX INVOICE")
    c.setFont("Helvetica", 10)

    shown_date = date.fromisoformat(inv["invoice_date"]).strftime("%d/%m/%Y")
    header = [
        f"{labels['no']}: {inv['invoice_number']}",
        f"{labels['date']}: {shown_date}",
        "",
        f"Seller: {inv['seller_name']}",
        f"GSTIN: {inv['seller_gstin']}",
        "",
        f"{labels['buyer']}: {inv['buyer_name']}",
        f"GSTIN: {inv['buyer_gstin']}",
    ]
    y = height - 80
    for line in header:
        c.drawString(40, y, line)
        y -= 15

    # items table
    y -= 20
    columns = [40, 230, 300, 360, 450]
    for x, title in zip(columns, ["Item", "HSN", "Qty", "Rate", "Amount"]):
        c.drawString(x, y, title)
    y -= 15
    for item in inv["line_items"]:
        values = [item["description"], item["hsn_code"], item["quantity"],
                  f"{item['rate']:,.2f}", f"{item['amount']:,.2f}"]
        for x, value in zip(columns, values):
            c.drawString(x, y, str(value))
        y -= 15

    # totals
    y -= 15
    totals = [("Subtotal", inv["subtotal"]), ("CGST (9%)", inv["cgst"]),
              ("SGST (9%)", inv["sgst"]), ("IGST (18%)", inv["igst"]),
              (labels["total"], inv["total_amount"])]
    for name, value in totals:
        if value is not None:
            c.drawString(360, y, name)
            c.drawString(450, y, f"{value:,.2f}")
            y -= 15

    c.save()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    Faker.seed(args.seed)

    pdfs, truth = OUT / "pdfs", OUT / "ground_truth"
    pdfs.mkdir(parents=True, exist_ok=True)
    truth.mkdir(parents=True, exist_ok=True)

    kinds = ["digital", "scanned", "photo"]
    for n in range(1, args.count + 1):
        kind = kinds[n % 3]
        name = f"inv_{n:03d}_{kind}"
        invoice = make_invoice()
        pdf_path = pdfs / f"{name}.pdf"

        draw_pdf(invoice, pdf_path, random.choice(list(LABELS)))
        if kind == "scanned":
            make_scanned(pdf_path)
        elif kind == "photo":
            make_photo(pdf_path, pdfs / f"{name}.jpg")
            pdf_path.unlink()  # keep only the jpg

        (truth / f"{name}.json").write_text(json.dumps(invoice, indent=2))

    print(f"Made {args.count} invoices in {OUT}")


if __name__ == "__main__":
    main()