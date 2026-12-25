
import sys
import time
import subprocess
from pathlib import Path
from prefect import flow, task
from failure_notifier import notify_failure

# Locate the project folder
PROJECT_FOLDER = Path(__file__).parent

# Define all pipeline stages
PIPELINE_STEPS = [
    "inspect_data.py",
    "clean_data.py",
    "validate_data.py",
    "load_data.py",
    "market_insights.py",
    "data_quality_monitor.py"
]


@task(name="Run Pipeline Stage", retries=0)
def run_pipeline_stage(step):

    start_time = time.time()

    print(f"\nStarting: {step}")
    print(f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    result = subprocess.run(
        [sys.executable, str(PROJECT_FOLDER / step)],
        cwd=PROJECT_FOLDER
    )

   
    execution_time = time.time() - start_time

    if result.returncode != 0:
        print(f"Failed stage: {step}")
        print(f"Execution time: {execution_time:.2f} seconds")

        error_message = (
            f"Pipeline failed at {step}. "
            f"Exit code: {result.returncode}"
        )

        notify_failure(step, error_message)

        raise RuntimeError(error_message)

    print(f"Completed: {step}")
    print(f"Execution time: {execution_time:.2f} seconds")



@flow(name="FreshFlow AI Automated Data Pipeline")
def freshflow_ai_flow():

    start_time = time.time()

    print("\n===== FRESHFLOW AI PREFECT PIPELINE =====")

    for step in PIPELINE_STEPS:
        run_pipeline_stage(step)

    print("\n===== FRESHFLOW AI PIPELINE COMPLETED =====")

    total_time = time.time() - start_time

    print(f"\nTotal Pipeline Execution Time: {total_time:.2f} seconds")


if __name__ == "__main__":

    from prefect.schedules import Cron

    freshflow_ai_flow.serve(
        name="FreshFlow AI Daily Schedule",
        schedule=Cron(
            "0 8 * * *",
            timezone="Asia/Kolkata"
        )
    )
