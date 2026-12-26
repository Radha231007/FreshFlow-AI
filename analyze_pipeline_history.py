
import pandas as pd
import matplotlib.pyplot as plt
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


def analyze_pipeline_history():

    # Check whether history file exists
    if not HISTORY_FILE.exists():
        print("No pipeline history found.")
        return

    # Read pipeline history
    history = pd.read_csv(HISTORY_FILE)

    if history.empty:
        print("Pipeline history is empty.")
        return

    # Calculate execution statistics
    total_runs = len(history)

    successful_runs = (
        history["status"] == "SUCCESS"
    ).sum()

    failed_runs = (
        history["status"] == "FAILED"
    ).sum()

    average_duration = (
        history["duration_seconds"].mean()
    )

    fastest_run = (
        history["duration_seconds"].min()
    )

    slowest_run = (
        history["duration_seconds"].max()
    )

    success_rate = (
        successful_runs / total_runs * 100
    )

    failure_rate = (
        failed_runs / total_runs * 100
    )

    # Display analysis
    print("\n===== FRESHFLOW AI PIPELINE ANALYSIS =====")

    print(f"Total Pipeline Runs: {total_runs}")
    print(f"Successful Runs: {successful_runs}")
    print(f"Failed Runs: {failed_runs}")

    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Failure Rate: {failure_rate:.2f}%")

    print(
        f"Average Execution Time: "
        f"{average_duration:.2f} seconds"
    )

    print(
        f"Fastest Execution: "
        f"{fastest_run:.2f} seconds"
    )

    print(
        f"Slowest Execution: "
        f"{slowest_run:.2f} seconds"
    )

    # Convert start_time into date format
    history["start_time"] = pd.to_datetime(
        history["start_time"]
    )

    # Extract execution date
    history["run_date"] = (
        history["start_time"].dt.date
    )

    # Group pipeline runs by date
    daily_summary = history.groupby("run_date").agg(
        total_runs=("run_id", "count"),
        successful_runs=(
            "status",
            lambda x: (x == "SUCCESS").sum()
        ),
        failed_runs=(
            "status",
            lambda x: (x == "FAILED").sum()
        ),
        average_duration=(
            "duration_seconds",
            "mean"
        )
    ).reset_index()

    # Display daily trend summary
    print("\n===== DAILY PIPELINE PERFORMANCE =====")

    print(daily_summary.to_string(index=False))

    # Create execution trend chart
    plt.figure(figsize=(10, 5))

    plt.plot(
        daily_summary["run_date"].astype(str),
        daily_summary["average_duration"],
        marker="o",
        label="Average Execution Time"
    )

    plt.title(
        "FreshFlow AI Daily Pipeline Execution Trend"
    )

    plt.xlabel("Run Date")
    plt.ylabel("Execution Time (Seconds)")

    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    # Save execution trend chart
    chart_path = (
        PROJECT_FOLDER
        / "data"
        / "pipeline_history"
        / "pipeline_execution_trend.png"
    )

    plt.savefig(chart_path)

    print(f"\nTrend chart saved: {chart_path}")

    plt.show()
    plt.close()

    # Create success and failure trend chart
    plt.figure(figsize=(10, 5))

    plt.plot(
        daily_summary["run_date"].astype(str),
        daily_summary["successful_runs"],
        marker="o",
        label="Successful Runs"
    )

    plt.plot(
        daily_summary["run_date"].astype(str),
        daily_summary["failed_runs"],
        marker="o",
        label="Failed Runs"
    )

    plt.title(
        "FreshFlow AI Daily Pipeline Success and Failure Trend"
    )

    plt.xlabel("Run Date")
    plt.ylabel("Number of Runs")

    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    # Save success and failure chart
    status_chart_path = (
        PROJECT_FOLDER
        / "data"
        / "pipeline_history"
        / "pipeline_run_status_trend.png"
    )

    plt.savefig(status_chart_path)

    print(
        f"\nStatus trend chart saved: "
        f"{status_chart_path}"
    )

    plt.show()
    plt.close()

    # Generate pipeline performance report
    report_path = (
        PROJECT_FOLDER
        / "data"
        / "pipeline_history"
        / "pipeline_performance_report.txt"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as report:

        report.write(
            "===== FRESHFLOW AI PIPELINE PERFORMANCE REPORT =====\n\n"
        )

        report.write(f"Total Pipeline Runs: {total_runs}\n")
        report.write(f"Successful Runs: {successful_runs}\n")
        report.write(f"Failed Runs: {failed_runs}\n")

        report.write(f"Success Rate: {success_rate:.2f}%\n")
        report.write(f"Failure Rate: {failure_rate:.2f}%\n")

        report.write(
            f"Average Execution Time: "
            f"{average_duration:.2f} seconds\n"
        )

        report.write(
            f"Fastest Execution: {fastest_run:.2f} seconds\n"
        )

        report.write(
            f"Slowest Execution: {slowest_run:.2f} seconds\n\n"
        )

        report.write(
            "===== DAILY PIPELINE PERFORMANCE =====\n\n"
        )

        report.write(
            daily_summary.to_string(index=False)
        )

    print(f"\nPerformance report saved: {report_path}")


if __name__ == "__main__":
    analyze_pipeline_history()
