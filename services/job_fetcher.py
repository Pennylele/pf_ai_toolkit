import csv
from jobspy import scrape_jobs
from datetime import datetime
from services.jobs_seen import get_new_jobs
from typing import List, Dict
from logger_config import logger
from utils import serialize_dates

job_fetch_logger = logger.bind(ai_engine=True)


def fetch_jobs() -> List[Dict]:
    jobs = scrape_jobs(
        site_name=[
            "indeed",
            "linkedin",
            # "glassdoor", # not working
            # "google", # not working
        ],
        search_term="software engineer",
        google_search_term="software engineer in Seattle, WA",
        location="Seattle",
        results_wanted=20,
        hours_old=24,
        country_indeed="USA",
    )
    job_fetch_logger.info(f"Found {len(jobs)} jobs before filtering.")
    # pre-filter jobs
    selected_columns = [
        "id",
        "title",
        "company",
        "location",
        "job_type",
        "job_url",
        "date_posted",
        "min_amount",
        "max_amount",
        "description",
    ]

    # Ensure we only select columns that actually exist in the results
    existing_columns = [col for col in selected_columns if col in jobs.columns]
    jobs_minimal = jobs[existing_columns]

    filename = f"jobs_{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"
    jobs_minimal.to_csv(
        filename, quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False
    )
    # pre-filter jobs that don't fit me
    exclude_keywords = ["staff", "principle", "principal", "lead", "manager"]
    pattern = "|".join(exclude_keywords)
    jobs_filtered = jobs_minimal[
        ~jobs_minimal["title"].str.contains(pattern, case=False, na=False)
    ]
    jobs_for_gemini = get_new_jobs(jobs_filtered.to_dict(orient="records"))
    jobs_for_gemini_clean = serialize_dates(jobs_for_gemini)
    job_fetch_logger.info(f"Found {len(jobs_for_gemini_clean)} jobs after filtering.")

    return jobs_for_gemini
