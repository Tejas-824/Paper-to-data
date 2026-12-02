import re
from datetime import date

from app.schemas.resume import ResumeData

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


def check_resume(resume: ResumeData) -> list[dict]:
    issues = []

    if resume.email and not EMAIL_PATTERN.match(resume.email.strip()):
        issues.append({"fields": ["email"], "message": "Email does not look valid"})

    if resume.phone:
        digits = re.sub(r"\D", "", resume.phone)
        # 10 digits, optionally with a country code, and Indian mobiles start with 6 to 9
        if len(digits) < 10 or len(digits) > 13 or digits[-10] not in "6789":
            issues.append({"fields": ["phone"], "message": "Phone number does not look like an Indian mobile number"})

    years = resume.total_experience_years
    if years is not None and not 0 <= years <= 50:
        issues.append({"fields": ["total_experience_years"], "message": "Experience years look wrong"})

    for edu in resume.education:
        if edu.year and edu.year.isdigit():
            if not 1960 <= int(edu.year) <= date.today().year + 6:
                issues.append({"fields": ["education"], "message": f"Education year {edu.year} looks wrong"})

    return issues