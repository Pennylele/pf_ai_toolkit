from pydantic import BaseModel, ConfigDict, Field, EmailStr, BeforeValidator
from datetime import datetime


class JobMatchResponse(BaseModel):
    job_title: str
    match_score: int
    vibe_check: str
    job_url: str
    missing_skills: list[str]
