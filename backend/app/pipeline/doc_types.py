from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel

from app.schemas.invoice import InvoiceData
from app.schemas.resume import ResumeData
from app.validators.invoice_rules import check_invoice
from app.validators.resume_rules import check_resume


@dataclass
class DocType:
    name: str
    schema: type[BaseModel]
    check: Callable  # runs the validation rules
    prompt_version: str
    key_fields: list[str]  # these decide the overall confidence
    source_fields: list[str]  # these must appear in the document text


DOC_TYPES = {
    "invoice": DocType(
        name="invoice",
        schema=InvoiceData,
        check=check_invoice,
        prompt_version="invoice_v1",
        key_fields=["invoice_number", "invoice_date", "seller_gstin", "total_amount"],
        source_fields=["invoice_number", "seller_gstin", "buyer_gstin"],
    ),
    "resume": DocType(
        name="resume",
        schema=ResumeData,
        check=check_resume,
        prompt_version="resume_v1",
        key_fields=["full_name", "email", "phone"],
        source_fields=["email", "full_name"],
    ),
}