from prefect.schedules import Cron
import subprocess
import sys
from pathlib import Path
from prefect import flow, task

# Project folder
PROJECT_FOLDER = Path(__file__).parent

@task(name="Run FreshFlow AI Pipeline")
def run_freshflow_pipeline():

    print("\n===== PREFECT: FRESHFLOW AI =====")

    result = subprocess.run(
        [sys.executable, str(PROJECT_FOLDER / "run_pipeline.py")],
        cwd=PROJECT_FOLDER
    )

    if result.returncode != 0:
        raise RuntimeError("FreshFlow AI pipeline failed!")

    print("\nFreshFlow AI pipeline completed successfully!")

@flow(name="FreshFlow AI Automated Data Pipeline")
def freshflow_ai_flow():

    run_freshflow_pipeline()

if __name__ == "__main__":
    freshflow_ai_flow.serve(
        name="FreshFlow AI Daily Schedule",
        schedule=Cron(
            "0 8 * * *",
            timezone="Asia/Kolkata"
        )
    )