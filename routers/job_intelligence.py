from fastapi import APIRouter
from services.gemini_engine import GeminiJobEngine
from services.job_fetcher import fetch_jobs
from config import settings

router = APIRouter()


@router.get("/match")
async def list_jobs():
    engine = GeminiJobEngine()
    jobs_to_gemini = fetch_jobs()

    all_matches = []
    # To avoid hitting Gemini's max output token
    chunk_size = 50
    for i in range(0, len(jobs_to_gemini), chunk_size):
        batch = jobs_to_gemini[i : i + chunk_size]
        matches = await engine.get_job_matches(engine.resume_text, batch)
        all_matches.extend(matches)
    # Filter for your > 70 score
    gold_tier_jobs = [m for m in all_matches if m.match_score >= 60]
    gold_tier_jobs.sort(key=lambda x: x.match_score, reverse=True)

    return gold_tier_jobs
