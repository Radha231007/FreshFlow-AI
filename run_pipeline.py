
import subprocess
import sys
import logging
from pathlib import Path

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

print("\n===================================")
print("       FRESHFLOW AI PIPELINE")
print("===================================")
logging.info("FreshFlow AI pipeline started")

# Run each stage one by one
for step in pipeline_steps:

    print(f"\nStarting: {step}")
    logging.info(f"Starting pipeline stage: {step}")

    result = subprocess.run(
        [sys.executable, str(project_folder / step)],
        cwd=project_folder
    )

        # Stop if any stage fails
    if result.returncode != 0:
        print(f"\nPipeline failed at: {step}")

        logging.error(
            f"Pipeline failed at: {step}. "
            f"Exit code: {result.returncode}"
        )

        sys.exit(result.returncode)

    print(f"Completed: {step}")
    logging.info(f"Completed pipeline stage: {step}")

print("\n===================================")
print("FRESHFLOW AI PIPELINE COMPLETED!")
print("===================================")

logging.info("FreshFlow AI pipeline completed successfully")