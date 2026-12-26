
import pandas as pd
from pathlib import Path

# Locate the project folder
PROJECT_FOLDER = Path(__file__).parent

# Locate pipeline history CSV
HISTORY_FILE = (
    PROJECT_FOLDER
    / "data"
    / "pipeline_history"
    / "pipeline_run_history.csv"
)


def view_pipeline_history():

    # Check whether history file exists
    if not HISTORY_FILE.exists():
        print("No pipeline history found.")
        return

    # Read pipeline history
    history = pd.read_csv(HISTORY_FILE)

    # Calculate statistics
    total_runs = len(history)
    successful_runs = (history["status"] == "SUCCESS").sum()
    failed_runs = (history["status"] == "FAILED").sum()

    success_rate = (
        successful_runs / total_runs * 100
        if total_runs > 0
        else 0
    )

    # Display summary
    print("\n===== FRESHFLOW AI PIPELINE HISTORY =====")

    print(f"Total Runs: {total_runs}")
    print(f"Successful Runs: {successful_runs}")
    print(f"Failed Runs: {failed_runs}")
    print(f"Success Rate: {success_rate:.2f}%")

    # Display individual run details
    print("\n===== INDIVIDUAL RUN DETAILS =====")

    print(history.to_string(index=False))


if __name__ == "__main__":
    view_pipeline_history()
