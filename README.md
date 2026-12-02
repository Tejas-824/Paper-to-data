# PaperToData

Upload an invoice or a resume (PDF, scan or photo) and it reads the details for you. A person only checks the ones it is unsure about.

A personal project, built to learn how to make an AI system that can be trusted, not just one that calls an AI API.

## How it works

1. You upload a file. The page never waits, a background worker does the reading.
2. The worker reads the text directly from the PDF, or uses OCR if it is a scan or photo.
3. Gemini turns the text into clean fields (invoice number, GSTIN, totals, name, email, skills and so on).
4. Checks run: GSTIN format, line items add up to the subtotal, tax adds up to the total, email and phone look valid.
5. If everything looks right, the result is saved. If not, it goes to a review page where a person fixes it.
6. An eval script tests the whole thing on fake documents with known answers, so every change gets a score.

## What is in it

- **Two document types:** GST invoices and resumes, each with its own fields and checks
- **Review page:** shows the uncertain fields and warnings, and saves corrections separately from the AI answer
- **Guardrails:** file size and type limits, duplicate detection, empty values instead of guesses, retry limits, a check that values really appear in the document, prompt-injection detection and random spot checks
- **Dashboard:** accuracy by field and file type, share of documents fully automated, and silent errors (wrong answers that were auto-approved)

## Tech

Next.js, FastAPI, PostgreSQL (also used as the job queue), Gemini API, Tesseract OCR, PyMuPDF, OpenCV

## Run it (Windows)

You need Python, Node.js, PostgreSQL, Tesseract OCR and a free Gemini API key.

Create the database:

```
psql -U postgres -c "CREATE DATABASE papertodata;"
```

Create `backend/.env`:

```
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/papertodata
GEMINI_API_KEY=your_key
```

Set up the backend:

```
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
```

Create `frontend/.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then start three terminals:

```
# 1. API (backend folder, venv active)
uvicorn app.main:app --reload

# 2. Worker (backend folder, venv active)
python -m app.worker.run

# 3. Website (frontend folder)
npm install
npm run dev
```

Open http://localhost:3000

## Run the evals

Make fake documents with answers, then score the system (from the `evals` folder, then the `backend` folder, venv active):

```
python generate_invoices.py --count 30
python ..\evals\run_evals.py --type invoice --providers gemini --sleep 10
```

Results show on the Evals page.

## Results so far

On 6 fake invoices, field accuracy went from 80.6% to 91.7% after fixing how scanned pages are cleaned before OCR. Digital PDFs were read perfectly, and no wrong answer was auto-approved. This is a small test set, so treat the numbers as a first baseline, not a final score.

## Known limits

- Uses the Gemini free tier, which gives busy (503) or quota (429) errors at times. A backup model helps but cannot fully fix it.
- Photos are the weakest case, there is no straightening step yet.
- Test with fake documents only. Free-tier data may be used by Google to improve its models.
