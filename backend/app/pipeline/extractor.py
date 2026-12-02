from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.config import settings
from app.cost.cost_cap import fallback_allowed
from app.cost.tracker import call_cost, record_call
from app.db.models import Document, Extraction
from app.pipeline.classifier import classify
from app.pipeline.confidence import field_scores, overall_score
from app.pipeline.doc_types import DOC_TYPES, DocType
from app.pipeline.guardrails.injection import find_injection
from app.pipeline.guardrails.output_checks import missing_in_source, parse_json
from app.pipeline.llm_client import ask_gemini, ask_ollama
from app.pipeline.ocr import ocr_text
from app.pipeline.pdf_extract import extract_text
from app.pipeline.sampling import should_sample
from app.pipeline.guardrails.gstin_fix import fix_gstin

PROMPTS = Path(__file__).parent / "prompts"


def read_text(path: Path, pdf_kind: str) -> str:
    text = extract_text(path) if pdf_kind == "digital" else ocr_text(path)
    if not text.strip():
        raise ValueError("No text could be read from this document")
    return text


def _try_model(provider: str, prompt: str, text: str, dt: DocType, db, doc_id) -> dict | None:
    ask = ask_ollama if provider == "ollama" else ask_gemini
    raw = ask(prompt)
    if db is not None:
        record_call(db, doc_id, provider)

    data = parse_json(raw)
    if data is None:
        for key in ("seller_gstin", "buyer_gstin"):
            if data.get(key):
                data[key] = fix_gstin(str(data[key]))       
        return None
    try:
        parsed = dt.schema.model_validate(data)
    except ValidationError:
        return None  # wrong types, treat as a failed attempt

    fields = parsed.model_dump()
    issues = dt.check(parsed) + missing_in_source(fields, text, dt.source_fields)
    scores = field_scores(fields, issues)
    return {
        "fields": fields,
        "issues": issues,
        "confidence": scores,
        "overall": overall_score(scores, dt.key_fields),
        "model": provider,
    }


def extract_document(text, doc_type, db=None, doc_id=None, providers=("gemini",)) -> dict:
    dt = DOC_TYPES[doc_type]
    template = (PROMPTS / f"{dt.prompt_version}.txt").read_text(encoding="utf-8")
    # tags tell the model where the document starts and ends
    prompt = f"{template}\n<document>\n{text}\n</document>"

    best, cost, last_error = None, 0.0, None
    for provider in providers:
        # already good enough, no need to pay for a stronger model
        if best and best["overall"] >= settings.confidence_threshold:
            break
        if provider == "gemini" and not (settings.gemini_api_key and fallback_allowed(db)):
            continue
        try:
            result = _try_model(provider, prompt, text, dt, db, doc_id)
        except Exception as error:
            last_error = error  # model is down or quota is hit, try the next one
            continue

        cost += call_cost(provider)
        if result and (best is None or result["overall"] > best["overall"]):
            best = result

    if best is None:
        reason = f" ({str(last_error)[:200]})" if last_error else ""
        raise ValueError("Models did not return usable output" + reason)

    flags = find_injection(text)
    if flags:
        best["issues"].append({
            "fields": [],
            "message": "The document contains text that looks like instructions to an AI. Please check it.",
        })

    best.update(cost=cost, prompt_version=dt.prompt_version, force_review=bool(flags))
    return best


def run_extraction(db: Session, doc: Document) -> None:
    text = read_text(Path(doc.file_path), doc.pdf_kind)

    # user chose "auto detect" on upload
    if doc.doc_type == "auto":
        guessed, _ = classify(text)
        if guessed == "unknown":
            doc.status = "needs_review"
            doc.error = "Could not tell if this is an invoice or a resume. Please choose the type."
            return
        doc.doc_type = guessed

    result = extract_document(text, doc.doc_type, db=db, doc_id=doc.id)

    needs_review = result["overall"] < settings.confidence_threshold or result["force_review"]

    # a random slice of "good" documents still goes to a human
    sampled = False
    if not needs_review and should_sample():
        needs_review, sampled = True, True
        result["issues"].append({"fields": [], "message": "Random quality check. Please confirm this result."})

    db.add(Extraction(
        document_id=doc.id,
        fields=result["fields"],
        confidence=result["confidence"],
        issues=result["issues"],
        overall=result["overall"],
        model_used=result["model"],
        cost=result["cost"],
        prompt_version=result["prompt_version"],
    ))
    doc.sampled = sampled
    doc.status = "needs_review" if needs_review else "auto_approved"