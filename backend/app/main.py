from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import documents, evals, review

app = FastAPI(title="PaperToData")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(review.router)
app.include_router(evals.router)


@app.get("/health")
def health():
    return {"status": "ok"}