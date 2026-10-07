from pydantic import BaseModel


class LineItem(BaseModel):
    description: str | None = None
    hsn_code: str | None = None
    quantity: float | None = None
    rate: float | None = None
    amount: float | None = None


class InvoiceData(BaseModel):
    invoice_number: str | None = None
    invoice_date: str | None = None
    seller_name: str | None = None
    seller_gstin: str | None = None
    buyer_name: str | None = None
    buyer_gstin: str | None = None
    line_items: list[LineItem] = []
    subtotal: float | None = None
    cgst: float | None = None
    sgst: float | None = None
    igst: float | None = None
    total_amount: float | None = None