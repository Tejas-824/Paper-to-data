from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Job


def claim_job(db: Session) -> Job | None:
    job = db.execute(
        select(Job)
        .where(Job.status == "queued")
        .order_by(Job.id)
        .with_for_update(skip_locked=True)  # skip rows another worker holds
        .limit(1)
    ).scalar_one_or_none()

    if job is None:
        return None

    job.status = "running"
    job.attempts += 1
    job.locked_at = func.now()
    db.commit()
    return job