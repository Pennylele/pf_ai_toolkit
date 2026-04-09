from loguru import logger
import sys

# Clear default handler
logger.remove()

# log to console (pretty colors)
logger.add(sys.stderr, level="INFO")

# log errors to a file with roatation
logger.add(
    "logs/errors.log",
    rotation="10 MB",
    retention="10 days",
    level="ERROR",
    backtrace=True,
    diagnose=True,
)

# specific file for AI tasks
logger.add("logs/ai_engine.log", filter=lambda record: "ai_engine" in record["extra"])
logger.add("logs/job_fetch.log", filter=lambda record: "job_fetch" in record["extra"])
