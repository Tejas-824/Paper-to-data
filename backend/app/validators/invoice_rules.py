import re

from app.schemas.invoice import InvoiceData

# 15 characters: 2 digits state, 10 char PAN, 1 entity, Z, 1 checksum
GSTIN_PATTERN = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")

# small rounding differences are normal in invoices
TOLERANCE = 1.0


def check_invoice(inv: InvoiceData) -> list[dict]:
    issues = []

    for field in ("seller_gstin", "buyer_gstin"):
        value = getattr(inv, field)
        if value and not GSTIN_PATTERN.match(value.strip().upper()):
            issues.append({"fields": [field], "message": f"{field} does not look like a valid GSTIN"})

    # line items should add up to the subtotal
    amounts = [item.amount for item in inv.line_items if item.amount is not None]
    if amounts and inv.subtotal is not None:
        if abs(sum(amounts) - inv.subtotal) > TOLERANCE:
            issues.append({
                "fields": ["line_items", "subtotal"],
                "message": f"Line items add up to {sum(amounts):.2f} but subtotal is {inv.subtotal:.2f}",
            })

    # subtotal + taxes should equal the total
    if inv.subtotal is not None and inv.total_amount is not None:
        tax = (inv.cgst or 0) + (inv.sgst or 0) + (inv.igst or 0)
        expected = inv.subtotal + tax
        if abs(expected - inv.total_amount) > TOLERANCE:
            issues.append({
                "fields": ["subtotal", "total_amount"],
                "message": f"Subtotal + tax is {expected:.2f} but total is {inv.total_amount:.2f}",
            })

    return issues