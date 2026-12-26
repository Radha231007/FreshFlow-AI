
import csv
import uuid
from pathlib import Path
from datetime import datetime

# Locate the project folder
PROJECT_FOLDER = Path(__file__).parent

# Define pipeline history folder
HISTORY_FOLDER = PROJECT_FOLDER / "data" / "pipeline_history"

# Create folder if it does not exist
HISTORY_FOLDER.mkdir(parents=True, exist_ok=True)

# Define CSV history file
HISTORY_FILE = HISTORY_FOLDER / "pipeline_run_history.csv"

# Define CSV columns
FIELDNAMES = [
    "run_id",
    "start_time",
    "end_time",
    "status",
    "duration_seconds",
    "failed_stage"
]


def record_pipeline_run(
    start_time,
    end_time,
    status,
    duration_seconds,
    failed_stage=""
):

    # Generate a unique ID for each pipeline run
    run_id = str(uuid.uuid4())

    # Check whether the history file already exists
    file_exists = HISTORY_FILE.exists()

    # Open the CSV file in append mode
    with open(
        HISTORY_FILE,
        mode="a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )

        # Add column headings for a new file
        if not file_exists:
            writer.writeheader()

        # Save pipeline execution details
        writer.writerow({
            "run_id": run_id,
            "start_time": start_time,
            "end_time": end_time,
            "status": status,
            "duration_seconds": round(duration_seconds, 2),
            "failed_stage": failed_stage
        })

    print(f"Pipeline run history saved: {run_id}")
