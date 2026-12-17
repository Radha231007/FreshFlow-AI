
import subprocess
import sys
from pathlib import Path

# Locate the project folder
project_folder = Path(__file__).parent

# Define the pipeline stages
pipeline_steps = [
    "inspect_data.py",
    "clean_data.py",
    "validate_data.py",
    "load_data.py",
    "market_insights.py"
]

print("\n===================================")
print("       FRESHFLOW AI PIPELINE")
print("===================================")

# Run each stage one by one
for step in pipeline_steps:

    print(f"\nStarting: {step}")

    result = subprocess.run(
        [sys.executable, str(project_folder / step)],
        cwd=project_folder
    )

    # Stop if any stage fails
    if result.returncode != 0:
        print(f"\nPipeline failed at: {step}")
        sys.exit(result.returncode)

    print(f"Completed: {step}")

print("\n===================================")
print("FRESHFLOW AI PIPELINE COMPLETED!")
print("===================================")
