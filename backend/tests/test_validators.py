from app.schemas.invoice import InvoiceData, LineItem
from app.validators.invoice_rules import check_invoice


def test_correct_invoice_has_no_issues():
    inv = InvoiceData(
        line_items=[LineItem(amount=100), LineItem(amount=200)],
        subtotal=300, cgst=27, sgst=27, total_amount=354,
        seller_gstin="27ABCDE1234F1Z5",
    )
    assert check_invoice(inv) == []


def test_wrong_total_is_caught():
    inv = InvoiceData(subtotal=300, cgst=27, sgst=27, total_amount=999)
    assert len(check_invoice(inv)) == 1


def test_bad_gstin_is_caught():
    inv = InvoiceData(seller_gstin="12345")
    assert len(check_invoice(inv)) == 1