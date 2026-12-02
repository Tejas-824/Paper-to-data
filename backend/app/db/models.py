from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_hash: Mapped[str] = mapped_column(String(64), unique=True)
    original_name: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    doc_type: Mapped[str] = mapped_column(String(30), default="invoice")
    pdf_kind: Mapped[str] = mapped_column(String(20))  # digital, scanned, photo
    # queued, processing, auto_approved, needs_review, reviewed, failed
    status: Mapped[str] = mapped_column(String(20), default="queued")
    error: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    sampled: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    __table_args__ = (Index("ix_documents_status_type", "status", "doc_type"),)


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True)  # queued, running, done, failed
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime)
    error: Mapped[str | None] = mapped_column(String(500))


class Extraction(Base):
    __tablename__ = "extractions"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    fields: Mapped[dict] = mapped_column(JSONB)
    confidence: Mapped[dict] = mapped_column(JSONB)  # score per field
    issues: Mapped[list] = mapped_column(JSONB)  # validation problems found
    overall: Mapped[float] = mapped_column(Float)
    model_used: Mapped[str] = mapped_column(String(30))
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    prompt_version: Mapped[str] = mapped_column(String(30))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    corrected_fields: Mapped[dict] = mapped_column(JSONB)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class LlmCall(Base):
    __tablename__ = "llm_calls"

    id: Mapped[int] = mapped_column(primary_key=True)
    # if a document is deleted we keep the call count, but forget which document
    document_id: Mapped[int | None] = mapped_column(ForeignKey("documents.id", ondelete="SET NULL"))
    provider: Mapped[str] = mapped_column(String(30), index=True)
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class EvalRun(Base):
    # one row = accuracy of one field, for one pdf kind, in one eval run
    __tablename__ = "eval_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String(30), index=True)
    version: Mapped[str] = mapped_column(String(80))
    doc_type: Mapped[str] = mapped_column(String(30))
    pdf_kind: Mapped[str] = mapped_column(String(20))
    field: Mapped[str] = mapped_column(String(50))
    accuracy: Mapped[float] = mapped_column(Float)  # 0 to 100
    n_docs: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class EvalSummary(Base):
    # one row = the headline numbers of one eval run
    __tablename__ = "eval_summaries"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String(30), unique=True)
    version: Mapped[str] = mapped_column(String(80))
    doc_type: Mapped[str] = mapped_column(String(30))
    n_docs: Mapped[int] = mapped_column(Integer)
    field_accuracy: Mapped[float] = mapped_column(Float)
    automation_rate: Mapped[float] = mapped_column(Float)
    silent_error_rate: Mapped[float] = mapped_column(Float)  # wrong answers that were auto-approved
    avg_cost: Mapped[float] = mapped_column(Float)
    fallback_rate: Mapped[float] = mapped_column(Float)
    avg_seconds: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())    