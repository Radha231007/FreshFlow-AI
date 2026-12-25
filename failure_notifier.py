
import logging
from pathlib import Path
from datetime import datetime

# Locate the project folder
PROJECT_FOLDER = Path(__file__).parent

# Create logs folder
LOG_FOLDER = PROJECT_FOLDER / "logs"
LOG_FOLDER.mkdir(parents=True, exist_ok=True)

# Failure notification log file
FAILURE_LOG = LOG_FOLDER / "pipeline_failures.log"

# Configure failure logging
logging.basicConfig(
    filename=FAILURE_LOG,
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


def notify_failure(stage, error):

    failure_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    message = (
        f"PIPELINE FAILURE | "
        f"Stage: {stage} | "
        f"Time: {failure_time} | "
        f"Error: {error}"
    )

    logging.error(message)

    print("\n===== FRESHFLOW AI FAILURE NOTIFICATION =====")
    print(message)
    print("Failure details saved in:", FAILURE_LOG)
