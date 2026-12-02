import time

from app.config import settings
from app.db.models import Document, Job
from app.db.session import SessionLocal
from app.pipeline.extractor import run_extraction
from app.queue.claim import claim_job


def process_one() -> bool:
    """Returns True if a job was handled, False if the queue was empty."""
    with SessionLocal() as db:
        job = claim_job(db)
        if job is None:
            return False

        # plain numbers, so we can still use them after a rollback
        job_id, doc_id, attempts = job.id, job.document_id, job.attempts

        doc = db.get(Document, doc_id)
        if doc is None:
            # the document was deleted while it waited, nothing to do
            db.delete(job)
            db.commit()
            return True

        doc.status = "processing"
        db.commit()

        try:
            run_extraction(db, doc)
            job.status = "done"
            job.error = None
        except Exception as error:
            db.rollback()
            job = db.get(Job, job_id)
            doc = db.get(Document, doc_id)
            if job is None:
                return True  # deleted while we were working

            job.error = str(error)[:500]
            if attempts >= settings.max_attempts:
                job.status = "failed"  # give up
                if doc:
                    doc.status = "failed"
                    doc.error = job.error
            else:
                job.status = "queued"  # try again
                if doc:
                    doc.status = "queued"
        db.commit()
        return True


if __name__ == "__main__":
    print("Worker started. Waiting for jobs...")
    while True:
        try:
            if not process_one():
                time.sleep(settings.poll_seconds)
        except Exception as error:
            # one bad job must never kill the worker
            print(f"Worker error: {error}")
            time.sleep(settings.poll_seconds)