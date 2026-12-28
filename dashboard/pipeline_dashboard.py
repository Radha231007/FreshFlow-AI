
import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="FreshFlow AI Dashboard",
    page_icon="🌾",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

HISTORY_FILE = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "pipeline_run_history.csv"
)

RESOURCE_FILE = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "resource_utilization.csv"
)

# --------------------------------------------------
# 2. DASHBOARD HEADER
# --------------------------------------------------

st.title("🌾 FreshFlow AI")
st.subheader("Data Engineering Pipeline Dashboard")

st.caption(
    "Monitor pipeline execution, performance, failures "
    "and system resources."
)

if st.button("🔄 Refresh Dashboard"):
    st.rerun()

st.divider()

# --------------------------------------------------
# 3. LOAD PIPELINE HISTORY
# --------------------------------------------------

if not HISTORY_FILE.exists():
    st.error("Pipeline history file not found.")
    st.stop()

try:
    df = pd.read_csv(HISTORY_FILE)
except Exception as error:
    st.error(f"Unable to load pipeline history: {error}")
    st.stop()

required_columns = [
    "run_id",
    "start_time",
    "end_time",
    "status",
    "duration_seconds",
    "failed_stage"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

df["start_time"] = pd.to_datetime(
    df["start_time"], errors="coerce"
)

df["end_time"] = pd.to_datetime(
    df["end_time"], errors="coerce"
)

df["duration_seconds"] = pd.to_numeric(
    df["duration_seconds"], errors="coerce"
)

df["status"] = (
    df["status"].astype(str).str.upper().str.strip()
)

# --------------------------------------------------
# 4. PIPELINE OVERVIEW
# --------------------------------------------------

st.header("1. Pipeline Overview")

total_runs = len(df)
successful_runs = (df["status"] == "SUCCESS").sum()
failed_runs = (df["status"] == "FAILED").sum()

success_rate = (
    successful_runs / total_runs * 100
    if total_runs else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Runs", total_runs)
col2.metric("Successful Runs", int(successful_runs))
col3.metric("Failed Runs", int(failed_runs))
col4.metric("Success Rate", f"{success_rate:.2f}%")

st.divider()

# --------------------------------------------------
# 5. EXECUTION PERFORMANCE
# --------------------------------------------------

st.header("2. Execution Performance")

valid_durations = df["duration_seconds"].dropna()
valid_durations = valid_durations[valid_durations >= 0]

if not valid_durations.empty:

    average_duration = valid_durations.mean()
    fastest_duration = valid_durations.min()
    slowest_duration = valid_durations.max()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Execution",
        f"{average_duration:.2f} sec"
    )

    col2.metric(
        "Fastest Execution",
        f"{fastest_duration:.2f} sec"
    )

    col3.metric(
        "Slowest Execution",
        f"{slowest_duration:.2f} sec"
    )

    performance_data = df.dropna(
        subset=["start_time", "duration_seconds"]
    ).sort_values("start_time")

    if not performance_data.empty:

        st.subheader("Execution Duration Trend")

        chart_data = performance_data.set_index(
            "start_time"
        )[["duration_seconds"]]

        st.line_chart(chart_data)

else:
    st.info("Execution duration data is not available.")

st.divider()

# --------------------------------------------------
# 6. EXECUTION STATUS
# --------------------------------------------------

st.header("3. Execution Trend")

if not df.empty:

    status_counts = df["status"].value_counts()

    st.subheader("Pipeline Execution Status")

    st.bar_chart(status_counts)

    daily_data = df.dropna(
        subset=["start_time"]
    ).copy()

    if not daily_data.empty:

        daily_data["execution_date"] = (
            daily_data["start_time"].dt.date
        )

        daily_runs = (
            daily_data.groupby("execution_date")
            .size()
            .rename("Total Runs")
        )

        st.subheader("Daily Pipeline Executions")
        st.bar_chart(daily_runs)

st.divider()

# --------------------------------------------------
# 7. FAILURE ANALYSIS
# --------------------------------------------------

st.header("4. Failure Analysis")

failure_df = df[
    df["status"] == "FAILED"
].copy()

failure_rate = (
    len(failure_df) / total_runs * 100
    if total_runs else 0
)

col1, col2 = st.columns(2)

col1.metric("Failed Executions", len(failure_df))
col2.metric("Failure Rate", f"{failure_rate:.2f}%")

if not failure_df.empty:

    failed_stages = (
        failure_df["failed_stage"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    failed_stages = failed_stages[
        failed_stages != ""
    ]

    if not failed_stages.empty:

        st.subheader("Failed Pipeline Stages")

        st.bar_chart(failed_stages.value_counts())

    st.subheader("Failed Execution Records")

    st.dataframe(
        failure_df[
            [
                "run_id",
                "start_time",
                "duration_seconds",
                "failed_stage"
            ]
        ].sort_values(
            "start_time",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

else:
    st.success("No failed pipeline executions found.")

st.divider()

# --------------------------------------------------
# 8. RESOURCE MONITORING
# --------------------------------------------------

st.header("5. Resource Monitoring")

if RESOURCE_FILE.exists():

    try:
        resource_df = pd.read_csv(RESOURCE_FILE)

        required_resource_columns = [
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]

        if all(
            column in resource_df.columns
            for column in required_resource_columns
        ):

            for column in [
                "cpu_percent",
                "memory_percent",
                "process_memory_mb"
            ]:
                resource_df[column] = pd.to_numeric(
                    resource_df[column],
                    errors="coerce"
                )

            resource_df["timestamp"] = pd.to_datetime(
                resource_df["timestamp"],
                errors="coerce"
            )

            resource_df = resource_df.dropna(
                subset=["timestamp"]
            ).sort_values("timestamp")

            if not resource_df.empty:

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Average CPU",
                    f"{resource_df['cpu_percent'].mean():.2f}%"
                )

                col2.metric(
                    "Average System Memory",
                    f"{resource_df['memory_percent'].mean():.2f}%"
                )

                col3.metric(
                    "Average Process Memory",
                    f"{resource_df['process_memory_mb'].mean():.2f} MB"
                )

                st.subheader("CPU and System Memory Trend")

                resource_chart = resource_df.set_index(
                    "timestamp"
                )[
                    ["cpu_percent", "memory_percent"]
                ]

                st.line_chart(resource_chart)

                st.subheader("Process Memory Trend")

                process_chart = resource_df.set_index(
                    "timestamp"
                )[["process_memory_mb"]]

                st.line_chart(process_chart)

            else:
                st.info("No valid resource measurements found.")

        else:
            st.warning("Resource CSV columns are incomplete.")

    except Exception as error:
        st.error(f"Unable to load resource data: {error}")

else:
    st.info("Resource monitoring file not found.")

st.divider()

# --------------------------------------------------
# 9. RECENT EXECUTION HISTORY
# --------------------------------------------------

st.header("Recent Pipeline Execution History")

recent_runs = df.sort_values(
    "start_time",
    ascending=False
).head(10)

st.dataframe(
    recent_runs[
        [
            "run_id",
            "start_time",
            "end_time",
            "status",
            "duration_seconds",
            "failed_stage"
        ]
    ],
    width="stretch",
    hide_index=True
)

st.caption(
    "FreshFlow AI | Data Engineering Pipeline Monitoring"
)
