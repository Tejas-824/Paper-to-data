from pydantic import BaseModel


class Education(BaseModel):
    degree: str | None = None
    institution: str | None = None
    year: str | None = None


class ResumeData(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    current_title: str | None = None
    current_company: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = []
    education: list[Education] = []