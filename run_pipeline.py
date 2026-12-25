
import subprocess
import sys
import logging
import time
from pathlib import Path
from datetime import datetime

# Locate the project folder
project_folder = Path(__file__).parent

# Configure pipeline logging
log_folder = project_folder / "logs"
log_folder.mkdir(parents=True, exist_ok=True)

log_file = log_folder / "pipeline.log"

logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

# Define the pipeline stages
pipeline_steps = [
    "inspect_data.py",
    "clean_data.py",
    "validate_data.py",
    "load_data.py",
    "market_insights.py",
    "data_quality_monitor.py"
]

# Record pipeline start time
pipeline_start = time.time()
start_datetime = datetime.now()

print("\n===================================")
print("       FRESHFLOW AI PIPELINE")
print("===================================")

print(f"Pipeline started: {start_datetime}")

logging.info("FreshFlow AI pipeline started")

# Run each stage one by one
for step in pipeline_steps:

    print(f"\nStarting: {step}")
    logging.info(f"Starting pipeline stage: {step}")

    stage_start = time.time()

    result = subprocess.run(
        [sys.executable, str(project_folder / step)],
        cwd=project_folder
    )

    stage_duration = time.time() - stage_start

    if result.returncode != 0:

        print(f"\nPipeline failed at: {step}")

        logging.error(
            f"Pipeline failed at: {step}. "
            f"Exit code: {result.returncode}"
        )

        pipeline_duration = time.time() - pipeline_start

        print(f"Total execution time: {pipeline_duration:.2f} seconds")

        logging.error(
            f"Pipeline failed. Total execution time: "
            f"{pipeline_duration:.2f} seconds"
        )

        logging.error(
            f"Pipeline finished with FAILED status at "
            f"{datetime.now()}"
        )

        sys.exit(result.returncode)

    print(f"Completed: {step}")
    print(f"Stage execution time: {stage_duration:.2f} seconds")

    logging.info(
        f"Completed pipeline stage: {step}. "
        f"Execution time: {stage_duration:.2f} seconds"
    )

# Calculate total execution time
pipeline_duration = time.time() - pipeline_start
finish_datetime = datetime.now()

print("\n===================================")
print("FRESHFLOW AI PIPELINE COMPLETED!")
print("===================================")

print(f"Total execution time: {pipeline_duration:.2f} seconds")
print(f"Pipeline finished: {finish_datetime}")
print("Final status: SUCCESS")

logging.info(
    f"FreshFlow AI pipeline completed successfully. "
    f"Total execution time: {pipeline_duration:.2f} seconds"
)

logging.info(f"Pipeline finished with SUCCESS status at {finish_datetime}")
