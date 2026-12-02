"""Makes fake resumes with known answers.

Run:  python evals/generate_resumes.py --count 30
"""
import argparse
import json
import random
import string
from pathlib import Path

import numpy as np
from faker import Faker
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from degrade import make_photo, make_scanned

fake = Faker("en_IN")
OUT = Path(__file__).parent / "datasets" / "resumes"

TITLES = ["Software Engineer", "Data Analyst", "Backend Developer", "QA Engineer", "DevOps Engineer"]
SKILLS = ["Python", "SQL", "React", "Node.js", "Docker", "Git", "FastAPI", "PostgreSQL", "Excel", "Linux"]
DEGREES = ["B.Tech Computer Science", "BCA", "MCA", "B.Sc IT", "M.Tech"]
SCHOOLS = ["IIT Bombay", "NIT Patna", "Delhi University", "Anna University", "VIT Vellore"]


def make_resume() -> dict:
    first, last = fake.first_name(), fake.last_name()
    phone = f"+91 {random.randint(6, 9)}{''.join(random.choices(string.digits, k=4))} {''.join(random.choices(string.digits, k=5))}"
    return {
        "full_name": f"{first} {last}",
        "email": f"{first}.{last}@{random.choice(['gmail.com', 'outlook.com', 'yahoo.com'])}".lower(),
        "phone": phone,
        "location": fake.city(),
        "current_title": random.choice(TITLES),
        "current_company": fake.company(),
        "total_experience_years": float(random.randint(0, 12)),
        "skills": random.sample(SKILLS, random.randint(3, 6)),
        "education": [
            {"degree": random.choice(DEGREES), "institution": random.choice(SCHOOLS),
             "year": str(random.randint(2008, 2023))}
            for _ in range(random.randint(1, 2))
        ],
    }


def draw_pdf(resume: dict, path: Path) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    _, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawString(40, height - 50, resume["full_name"])
    c.setFont("Helvetica", 10)

    lines = [
        f"{resume['email']}  |  {resume['phone']}  |  {resume['location']}",
        "",
        f"{resume['current_title']} at {resume['current_company']}",
        f"Experience: {int(resume['total_experience_years'])} years",
        "",
        "SKILLS",
        ", ".join(resume["skills"]),
        "",
        "EDUCATION",
    ]
    for edu in resume["education"]:
        lines.append(f"{edu['degree']}, {edu['institution']}, {edu['year']}")

    y = height - 80
    for line in lines:
        c.drawString(40, y, line)
        y -= 16
    c.save()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    Faker.seed(args.seed)

    pdfs, truth = OUT / "pdfs", OUT / "ground_truth"
    pdfs.mkdir(parents=True, exist_ok=True)
    truth.mkdir(parents=True, exist_ok=True)

    kinds = ["digital", "scanned", "photo"]
    for n in range(1, args.count + 1):
        kind = kinds[n % 3]
        name = f"res_{n:03d}_{kind}"
        resume = make_resume()
        pdf_path = pdfs / f"{name}.pdf"

        draw_pdf(resume, pdf_path)
        if kind == "scanned":
            make_scanned(pdf_path)
        elif kind == "photo":
            make_photo(pdf_path, pdfs / f"{name}.jpg")
            pdf_path.unlink()

        (truth / f"{name}.json").write_text(json.dumps(resume, indent=2))

    print(f"Made {args.count} resumes in {OUT}")


if __name__ == "__main__":
    main()