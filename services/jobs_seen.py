# Filter jobs that have been found before
import json
import os
from typing import List, Dict
from logger_config import logger

job_fetch_logger = logger.bind(ai_engine=True)

CACHE_FILE = "seen_jobs.json"


def get_new_jobs(all_scraped_jobs: List[Dict]) -> List[Dict]:
    # 1. Load what we've seen before
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                seen_ids = set(json.load(f))
        except Exception as e:
            logger.error(f"Error opening the cache file: {e}")
    else:
        seen_ids = set()
        return all_scraped_jobs

    # 2. Filter out the duplicates
    new_jobs = [job for job in all_scraped_jobs if job["id"] not in seen_ids]

    # 3. Update the cache for next time
    updated_ids = list(seen_ids.union([job["id"] for job in new_jobs]))
    with open(CACHE_FILE, "w") as f:
        json.dump(updated_ids, f)

    return new_jobs
