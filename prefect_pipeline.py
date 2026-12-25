
import sys
from pathlib import Path
from prefect import flow, task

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

    import subprocess

    print(f"\nStarting: {step}")

    result = subprocess.run(
        [sys.executable, str(PROJECT_FOLDER / step)],
        cwd=PROJECT_FOLDER
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Pipeline failed at {step}. "
            f"Exit code: {result.returncode}"
        )

    print(f"Completed: {step}")


@flow(name="FreshFlow AI Automated Data Pipeline")
def freshflow_ai_flow():

    print("\n===== FRESHFLOW AI PREFECT PIPELINE =====")

    for step in PIPELINE_STEPS:
        run_pipeline_stage(step)

    print("\n===== FRESHFLOW AI PIPELINE COMPLETED =====")


if __name__ == "__main__":

    from prefect.schedules import Cron

    freshflow_ai_flow.serve(
        name="FreshFlow AI Daily Schedule",
        schedule=Cron(
            "0 8 * * *",
            timezone="Asia/Kolkata"
        )
    )