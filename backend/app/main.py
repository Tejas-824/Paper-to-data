import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import documents, evals, review
from app.config import settings
from app.worker.run import process_one


def worker_loop():
    while True:
        try:
            if not process_one():
                time.sleep(settings.poll_seconds)
        except Exception as error:
            print(f"Worker error: {error}")  # one bad job must never stop the loop
            time.sleep(settings.poll_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.run_worker_in_api:
        threading.Thread(target=worker_loop, daemon=True).start()
    yield


app = FastAPI(title="PaperToData", lifespan=lifespan)

origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
if settings.frontend_url:
    origins.append(settings.frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(review.router)
app.include_router(evals.router)


@app.get("/health")
def health():
    return {"status": "ok"}