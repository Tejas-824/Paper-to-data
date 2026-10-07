from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.config import settings
from app.cost.tracker import call_cost
from app.db.models import Document, Extraction
from app.pipeline.confidence import field_scores, overall_score
from app.pipeline.guardrails.output_checks import parse_json
from app.pipeline.llm_client import ask_gemini, ask_ollama
from app.pipeline.ocr import ocr_text
from app.pipeline.pdf_extract import extract_text
from app.schemas.invoice import InvoiceData
from app.validators.invoice_rules import check_invoice

PROMPT_VERSION = "invoice_v1"
PROMPT_FILE = Path(__file__).parent / "prompts" / f"{PROMPT_VERSION}.txt"


def _try_model(provider: str, prompt: str) -> dict | None:
    ask = ask_ollama if provider == "ollama" else ask_gemini
    data = parse_json(ask(prompt))
    if data is None:
        return None

    try:
        invoice = InvoiceData.model_validate(data)
    except ValidationError:
        return None  # model returned wrong types, treat as failed

    issues = check_invoice(invoice)
    fields = invoice.model_dump()
    scores = field_scores(fields, issues)
    return {
        "fields": fields,
        "issues": issues,
        "confidence": scores,
        "overall": overall_score(scores),
        "model": provider,
    }


def run_extraction(db: Session, doc: Document) -> None:
    path = Path(doc.file_path)
    text = extract_text(path) if doc.pdf_kind == "digital" else ocr_text(path)
    if not text.strip():
        raise ValueError("No text could be read from this document")

    prompt = PROMPT_FILE.read_text(encoding="utf-8") + "\n" + text

    best = _try_model("ollama", prompt)
    total_cost = call_cost("ollama")

    # low confidence: ask the stronger model and keep the better answer
    is_low = best is None or best["overall"] < settings.confidence_threshold
    if is_low and settings.gemini_api_key:
        second = _try_model("gemini", prompt)
        total_cost += call_cost("gemini")
        if second and (best is None or second["overall"] > best["overall"]):
            best = second

    if best is None:
        raise ValueError("Models did not return usable output")

    db.add(Extraction(
        document_id=doc.id,
        fields=best["fields"],
        confidence=best["confidence"],
        issues=best["issues"],
        overall=best["overall"],
        model_used=best["model"],
        cost=total_cost,
        prompt_version=PROMPT_VERSION,
    ))
    doc.status = "auto_approved" if best["overall"] >= settings.confidence_threshold else "needs_review"