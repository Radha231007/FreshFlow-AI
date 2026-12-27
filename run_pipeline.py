
import subprocess
import sys
import logging
import time
import csv
import threading
import psutil

from pathlib import Path
from datetime import datetime


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

project_folder = Path(__file__).parent

resource_log_folder = (
    project_folder / "data" / "pipeline_history"
)

resource_log_folder.mkdir(
    parents=True,
    exist_ok=True
)

resource_log_file = (
    resource_log_folder / "resource_utilization.csv"
)


# --------------------------------------------------
# RESOURCE MONITORING FUNCTION
# --------------------------------------------------

def monitor_resources(stop_event, resource_data):

    process = psutil.Process()

    # Initialize CPU measurement
    psutil.cpu_percent(interval=None)

    while not stop_event.is_set():

        try:
            cpu_usage = psutil.cpu_percent(interval=1)

            memory_usage = (
                psutil.virtual_memory().percent
            )

            process_memory = (
                process.memory_info().rss / (1024 * 1024)
            )

            resource_data.append({
                "timestamp": datetime.now().isoformat(),
                "cpu_percent": cpu_usage,
                "memory_percent": memory_usage,
                "process_memory_mb": process_memory
            })

        except Exception as error:

            logging.error(
                f"Resource monitoring error: {error}"
            )


# --------------------------------------------------
# SAVE RESOURCE MEASUREMENTS
# --------------------------------------------------

def save_resource_data(resource_data):

    if not resource_data:

        print("No resource measurements collected.")
        return

    file_exists = resource_log_file.exists()

    with open(
        resource_log_file,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "timestamp",
                "cpu_percent",
                "memory_percent",
                "process_memory_mb"
            ]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerows(resource_data)

    print(
        f"Resource measurements saved: "
        f"{resource_log_file}"
    )


# --------------------------------------------------
# PIPELINE LOGGING CONFIGURATION
# --------------------------------------------------

log_folder = project_folder / "logs"

log_folder.mkdir(
    parents=True,
    exist_ok=True
)

log_file = log_folder / "pipeline.log"

logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


# --------------------------------------------------
# DEFINE PIPELINE STAGES
# --------------------------------------------------

pipeline_steps = [
    "inspect_data.py",
    "clean_data.py",
    "validate_data.py",
    "load_data.py",
    "market_insights.py",
    "data_quality_monitor.py"
]


# --------------------------------------------------
# PIPELINE START
# --------------------------------------------------

pipeline_start = time.time()

start_datetime = datetime.now()

print("\n===================================")
print("       FRESHFLOW AI PIPELINE")
print("===================================")

print(f"Pipeline started: {start_datetime}")

logging.info("FreshFlow AI pipeline started")


# --------------------------------------------------
# START RESOURCE MONITORING
# --------------------------------------------------

resource_data = []

stop_monitoring = threading.Event()

monitor_thread = threading.Thread(
    target=monitor_resources,
    args=(stop_monitoring, resource_data),
    daemon=True
)

monitor_thread.start()

print("\nResource monitoring started.")

logging.info("Resource monitoring started")


# --------------------------------------------------
# RUN PIPELINE STAGES
# --------------------------------------------------

for step in pipeline_steps:

    print(f"\nStarting: {step}")

    logging.info(
        f"Starting pipeline stage: {step}"
    )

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

        pipeline_duration = (
            time.time() - pipeline_start
        )

        print(
            f"Total execution time: "
            f"{pipeline_duration:.2f} seconds"
        )

        logging.error(
            f"Pipeline failed. Total execution time: "
            f"{pipeline_duration:.2f} seconds"
        )

        logging.error(
            f"Pipeline finished with FAILED status at "
            f"{datetime.now()}"
        )

        # Stop and save resource monitoring
        stop_monitoring.set()
        monitor_thread.join()

        save_resource_data(resource_data)

        logging.info(
            "Resource monitoring stopped after pipeline failure"
        )

        sys.exit(result.returncode)

    print(f"Completed: {step}")

    print(
        f"Stage execution time: "
        f"{stage_duration:.2f} seconds"
    )

    logging.info(
        f"Completed pipeline stage: {step}. "
        f"Execution time: {stage_duration:.2f} seconds"
    )


# --------------------------------------------------
# STOP RESOURCE MONITORING
# --------------------------------------------------

stop_monitoring.set()

monitor_thread.join()

save_resource_data(resource_data)

logging.info("Resource monitoring completed")


# --------------------------------------------------
# PIPELINE COMPLETION
# --------------------------------------------------

pipeline_duration = time.time() - pipeline_start

finish_datetime = datetime.now()

print("\n===================================")
print("FRESHFLOW AI PIPELINE COMPLETED!")
print("===================================")

print(
    f"Total execution time: "
    f"{pipeline_duration:.2f} seconds"
)

print(f"Pipeline finished: {finish_datetime}")

print("Final status: SUCCESS")

logging.info(
    f"FreshFlow AI pipeline completed successfully. "
    f"Total execution time: {pipeline_duration:.2f} seconds"
)

logging.info(
    f"Pipeline finished with SUCCESS status at "
    f"{finish_datetime}"
)
