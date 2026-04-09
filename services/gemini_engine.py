import json
from google import genai
from google.genai import types
from typing import List, Dict
from schemas.job_schemas import JobMatchResponse  # Assuming you created this
from config import settings
from logger_config import logger

# Any message sent through this ai_logger should include the tag ai_engine: True behind the scenes.
ai_logger = logger.bind(ai_engine=True)


class GeminiJobEngine:
    def __init__(self):
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model_id = "gemini-3-flash-preview"
        self.resume_text = self._read_resume_text(settings.resume_path)

    def _read_resume_text(self, text_path: str) -> str:
        resume_text = ""
        try:
            with open(text_path, "r", encoding="utf-8") as f:
                resume_text = f.read()
        except UnicodeDecodeError:
            with open(text_path, "r", encoding="latin-1") as f:
                resume_text = f.read()
        except Exception as e:
            ai_logger.error(f"Failed to read resume text: {e}")
        return resume_text

    async def get_job_matches(
        self, resume_text: str, jobs: List[Dict]
    ) -> List[JobMatchResponse]:
        if not jobs:
            return []
        """
        Sends a batch of jobs to Gemini to score them against your resume.
        """
        # Use a system_instruction for consistent behavior
        system_instruction = (
            "You are a technical recruiter. Compare the provided resume against a list of jobs. "
            "Score each job 0-100. Return ONLY a JSON list of objects."
        )

        # Craft a system prompt that forces a JSON response
        prompt = f"""
        You are an expert SDE Career Coach. I will provide my resume and a list of job descriptions.
        Your goal is to score each job from 0-100 based on my technical stack, experience level, and interests.

        RESUME:
        {resume_text}

        JOBS TO EVALUATE:
        {json.dumps(jobs)}

        RETURN DATA ONLY IN THIS JSON FORMAT:
        [
            {{
                "job_title": "string",
                "match_score": integer,
                "vibe_check": "1-sentence summary of why it matches or fails",
                "job_url": "job posting URL",
                "missing_skills": ["skill1", "skill2"],
            }}
        ]
        """

        try:
            # Using generation_config to ensure we get valid JSON back
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    # Temperature 0.0 for consistent, objective scoring
                    temperature=0.0,
                    response_schema={
                        "type": "ARRAY",
                        "items": JobMatchResponse.model_json_schema(),
                    },
                ),
            )

            # Parse the string response into Python objects
            results_raw = []
            if response and response.text:
                results_raw = json.loads(response.text)
                # If Gemini still returns a single dict instead of a list, wrap it
                if isinstance(results_raw, dict):
                    results_raw = [results_raw]
            else:
                # Log the failure so you know why you got 0 results
                ai_logger.warning("Gemini returned an empty response or None.")

                # Filter out any non-dictionary items before unpacking to avoid TypeError
                return [
                    JobMatchResponse(**res)
                    for res in results_raw
                    if isinstance(res, dict)
                ]

        except Exception as e:
            ai_logger.error(f"Gemini API Error: {e}")
            return []
