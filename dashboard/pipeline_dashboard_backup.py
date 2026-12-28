
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="FreshFlow AI - Pipeline Monitoring",
    page_icon="🌾",
    layout="wide"
)

# --------------------------------------------------
# 2. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

HISTORY_FILE = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "pipeline_run_history.csv"
)

REPORT_FILE = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "pipeline_performance_report.txt"
)

EXECUTION_CHART = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "pipeline_execution_trend.png"
)

STATUS_CHART = (
    PROJECT_ROOT / "data" / "pipeline_history"
    / "pipeline_run_status_trend.png"
)

# --------------------------------------------------
# 3. DASHBOARD HEADER
# --------------------------------------------------

st.title("🌾 FreshFlow AI")
st.subheader("Pipeline Monitoring Dashboard")

st.caption(
    "Monitor pipeline executions, performance, "
    "success rates and failures."
)

st.divider()

# --------------------------------------------------
# 4. LOAD PIPELINE HISTORY
# --------------------------------------------------

if not HISTORY_FILE.exists():
    st.error("Pipeline history CSV file not found.")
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

df["duration_seconds"] = pd.to_numeric(
    df["duration_seconds"],
    errors="coerce"
)

df["start_time"] = pd.to_datetime(
    df["start_time"],
    errors="coerce"
)

df["end_time"] = pd.to_datetime(
    df["end_time"],
    errors="coerce"
)

df["status"] = df["status"].astype(str).str.upper()

# --------------------------------------------------
# 5. CALCULATE METRICS
# --------------------------------------------------

total_runs = len(df)

successful_runs = (
    df["status"] == "SUCCESS"
).sum()

failed_runs = (
    df["status"] == "FAILED"
).sum()

success_rate = (
    successful_runs / total_runs * 100
    if total_runs > 0 else 0
)

average_duration = (
    df["duration_seconds"].mean()
    if not df.empty else 0
)

# --------------------------------------------------
# 6. DISPLAY KPI CARDS
# --------------------------------------------------

st.header("Pipeline Performance Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Runs", total_runs)
col2.metric("Successful Runs", int(successful_runs))
col3.metric("Failed Runs", int(failed_runs))
col4.metric("Success Rate", f"{success_rate:.2f}%")
col5.metric("Average Duration", f"{average_duration:.2f} sec")

st.divider()

# --------------------------------------------------
# 7. PIPELINE STATUS CHART
# --------------------------------------------------

st.header("Pipeline Execution Status")

if total_runs > 0:

    status_counts = df["status"].value_counts()

    fig, ax = plt.subplots(figsize=(7, 4))

    status_counts.plot(kind="bar", ax=ax)

    ax.set_title("Pipeline Execution Status")
    ax.set_xlabel("Status")
    ax.set_ylabel("Number of Runs")

    st.pyplot(fig)
    plt.close(fig)

else:
    st.info("No pipeline execution records available.")



# --------------------------------------------------
# 8. EXECUTION HISTORY WITH STATUS AND DATE FILTERS
# --------------------------------------------------

st.header("Pipeline Execution History")

# Status filter
status_filter = st.selectbox(
    "Filter Pipeline Runs by Status",
    options=["ALL", "SUCCESS", "FAILED"],
    index=0
)

# Date filter
valid_dates = df["start_time"].dropna()

if not valid_dates.empty:

    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    date_range = st.date_input(
        "Select Execution Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    filtered_df = df.copy()

    # Apply status filter
    if status_filter != "ALL":
        filtered_df = filtered_df[
            filtered_df["status"] == status_filter
        ]

    # Apply date filter
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            filtered_df["start_time"].dt.date.between(
                start_date,
                end_date
            )
        ]

    else:
        filtered_df = filtered_df.iloc[0:0]

else:
    filtered_df = df.copy()
    st.info("No valid execution dates available.")

# Display filtered records
display_columns = [
    "run_id",
    "start_time",
    "end_time",
    "status",
    "duration_seconds",
    "failed_stage"
]

filtered_df = filtered_df.sort_values(
    "start_time",
    ascending=False
)

st.write(
    f"Showing {len(filtered_df)} pipeline runs."
)

st.dataframe(
    filtered_df[display_columns],
    width="stretch",
    hide_index=True
)


# --------------------------------------------------
# 8.5 PIPELINE FAILURE ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Failure Analysis")

# Identify failed executions
failure_df = df[
    df["status"] == "FAILED"
].copy()

# Calculate failure metrics
failure_count = len(failure_df)

failure_rate = (
    failure_count / total_runs * 100
    if total_runs > 0 else 0
)

# Display failure KPIs
failure_col1, failure_col2 = st.columns(2)

failure_col1.metric(
    "Total Failed Executions",
    failure_count
)

failure_col2.metric(
    "Failure Rate",
    f"{failure_rate:.2f}%"
)

# Identify most frequently failed stage
valid_failed_stages = (
    failure_df["failed_stage"]
    .dropna()
    .astype(str)
    .str.strip()
)

valid_failed_stages = valid_failed_stages[
    valid_failed_stages != ""
]

if not valid_failed_stages.empty:

    stage_counts = valid_failed_stages.value_counts()

    most_failed_stage = stage_counts.index[0]

    st.subheader("Most Frequently Failed Stage")

    st.metric(
        "Stage",
        most_failed_stage,
        f"{stage_counts.iloc[0]} failures"
    )

    st.bar_chart(stage_counts)

else:
    st.info("No failed pipeline stages recorded.")

# Display failed execution records
st.subheader("Failed Execution Records")

if not failure_df.empty:

    failure_display = failure_df[
        [
            "run_id",
            "start_time",
            "end_time",
            "duration_seconds",
            "failed_stage"
        ]
    ].sort_values(
        "start_time",
        ascending=False
    )

    st.dataframe(
        failure_display,
        width="stretch",
        hide_index=True
    )

else:
    st.success("No failed pipeline executions found.")

# --------------------------------------------------
# 8.6 PIPELINE PERFORMANCE COMPARISON
# --------------------------------------------------

st.divider()

st.header("Pipeline Performance Comparison")

# Calculate average duration by status
performance_data = df.dropna(
    subset=["duration_seconds"]
)

if not performance_data.empty:

    average_by_status = (
        performance_data.groupby("status")[
            "duration_seconds"
        ].mean()
    )

    success_avg = average_by_status.get(
        "SUCCESS", 0
    )

    failed_avg = average_by_status.get(
        "FAILED", 0
    )

    fastest_run = performance_data.loc[
        performance_data["duration_seconds"].idxmin()
    ]

    slowest_run = performance_data.loc[
        performance_data["duration_seconds"].idxmax()
    ]

    # Display comparison metrics
    col1, col2 = st.columns(2)

    col1.metric(
        "Average Successful Run",
        f"{success_avg:.2f} sec"
    )

    col2.metric(
        "Average Failed Run",
        f"{failed_avg:.2f} sec"
    )

    st.subheader("Fastest Execution")

    st.write(
        f"Run ID: {fastest_run['run_id']}"
    )

    st.write(
        f"Duration: {fastest_run['duration_seconds']:.2f} sec"
    )

    st.subheader("Slowest Execution")

    st.write(
        f"Run ID: {slowest_run['run_id']}"
    )

    st.write(
        f"Duration: {slowest_run['duration_seconds']:.2f} sec"
    )

    # Performance comparison chart
    st.subheader("Average Duration by Status")

    st.bar_chart(average_by_status)

else:
    st.info("No execution duration data available.")

# --------------------------------------------------
# 8.7 PIPELINE EXECUTION SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Summary")

if not df.empty:

    # Calculate execution status distribution
    execution_summary = (
        df["status"]
        .value_counts()
        .reset_index()
    )

    execution_summary.columns = [
        "Status",
        "Number of Executions"
    ]

    # Display summary metrics
    summary_col1, summary_col2, summary_col3 = st.columns(3)

    summary_col1.metric(
        "Total Executions",
        total_runs
    )

    summary_col2.metric(
        "Successful Executions",
        int(successful_runs)
    )

    summary_col3.metric(
        "Failed Executions",
        int(failed_runs)
    )

    # Display status distribution
    st.subheader("Execution Status Distribution")

    st.bar_chart(
        execution_summary.set_index("Status")
    )

    # Display detailed summary
    st.subheader("Execution Summary Table")

    st.dataframe(
        execution_summary,
        width="stretch",
        hide_index=True
    )

else:
    st.info("No pipeline execution summary available.")

# --------------------------------------------------
# 8.8 PIPELINE RELIABILITY MONITORING
# --------------------------------------------------

st.divider()

st.header("Pipeline Reliability Monitoring")

reliability_data = df.dropna(
    subset=["start_time"]
).copy()

if not reliability_data.empty:

    # Extract execution date
    reliability_data["execution_date"] = (
        reliability_data["start_time"].dt.date
    )

    # Calculate daily execution statistics
    daily_reliability = (
        reliability_data.groupby("execution_date")
        .agg(
            total_runs=("run_id", "count"),
            successful_runs=(
                "status",
                lambda x: (x == "SUCCESS").sum()
            ),
            failed_runs=(
                "status",
                lambda x: (x == "FAILED").sum()
            )
        )
        .reset_index()
    )

    # Calculate daily success rate
    daily_reliability["success_rate"] = (
        daily_reliability["successful_runs"]
        / daily_reliability["total_runs"]
        * 100
    )

    # Display latest reliability metrics
    latest_reliability = daily_reliability.iloc[-1]

    reliability_col1, reliability_col2, reliability_col3 = (
        st.columns(3)
    )

    reliability_col1.metric(
        "Latest Daily Success Rate",
        f"{latest_reliability['success_rate']:.2f}%"
    )

    reliability_col2.metric(
        "Latest Daily Successful Runs",
        int(latest_reliability["successful_runs"])
    )

    reliability_col3.metric(
        "Latest Daily Failed Runs",
        int(latest_reliability["failed_runs"])
    )

    # Display reliability trend
    st.subheader("Daily Pipeline Success Rate Trend")

    chart_data = daily_reliability.set_index(
        "execution_date"
    )[["success_rate"]]

    st.line_chart(chart_data)

    # Display daily execution summary
    st.subheader("Daily Reliability Summary")

    st.dataframe(
        daily_reliability.sort_values(
            "execution_date",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

else:
    st.info("No execution date data available.")

# --------------------------------------------------
# 8.9 PIPELINE HEALTH SCORE
# --------------------------------------------------

st.divider()

st.header("Pipeline Health Score")

if total_runs > 0:

    # Calculate overall health score
    health_score = success_rate

    # Determine health status
    if health_score >= 95:
        health_status = "Healthy"
        health_message = "Pipeline performance is stable."

    elif health_score >= 80:
        health_status = "Needs Attention"
        health_message = "Some pipeline executions have failed."

    else:
        health_status = "Critical"
        health_message = "Pipeline reliability requires investigation."

    # Display health score
    health_col1, health_col2 = st.columns(2)

    health_col1.metric(
        "Overall Pipeline Health",
        f"{health_score:.2f}%"
    )

    health_col2.metric(
        "Health Status",
        health_status
    )

    # Display progress indicator
    st.progress(
        min(max(health_score / 100, 0.0), 1.0)
    )

    st.info(health_message)

    # Display supporting information
    st.write(f"Total Executions: {total_runs}")
    st.write(f"Successful Executions: {successful_runs}")
    st.write(f"Failed Executions: {failed_runs}")

else:
    st.warning(
        "Health score cannot be calculated because "
        "no pipeline executions are available."
    )

# --------------------------------------------------
# 8.10 PIPELINE ALERT AND WARNING SYSTEM
# --------------------------------------------------

st.divider()

st.header("Pipeline Alerts and Warnings")

if not df.empty:

    # Alert 1: Failed executions
    if failed_runs > 0:

        st.error(
            f"ALERT: {failed_runs} failed pipeline "
            "execution(s) detected."
        )

    else:

        st.success(
            "No failed pipeline executions detected."
        )

    # Alert 2: Repeated failures
    if failed_runs >= 3:

        st.warning(
            "WARNING: Three or more failed executions "
            "have been recorded."
        )

    # Alert 3: Long-running executions
    valid_durations = df["duration_seconds"].dropna()

    if not valid_durations.empty:

        average_time = valid_durations.mean()

        long_running = df[
            df["duration_seconds"] > average_time * 2
        ]

        if not long_running.empty:

            st.warning(
                f"{len(long_running)} execution(s) took "
                "more than twice the average duration."
            )

        else:

            st.success(
                "No unusually long executions detected."
            )

    else:

        st.info("Execution duration information unavailable.")

else:

    st.info("No pipeline records available for alert analysis.")
    # --------------------------------------------------
# 8.11 EXECUTION DURATION INSIGHTS
# --------------------------------------------------

st.divider()

st.header("Execution Duration Insights")

duration_insights = df.dropna(
    subset=["duration_seconds"]
).copy()

# Remove invalid negative durations
duration_insights = duration_insights[
    duration_insights["duration_seconds"] >= 0
]

if not duration_insights.empty:

    durations = duration_insights["duration_seconds"]

    # Calculate execution statistics
    fastest_duration = durations.min()
    slowest_duration = durations.max()
    median_duration = durations.median()
    percentile_90 = durations.quantile(0.90)

    # Identify unusually slow executions
    unusually_slow = duration_insights[
        duration_insights["duration_seconds"] > percentile_90
    ]

    # Display metrics
    insight_col1, insight_col2 = st.columns(2)

    insight_col1.metric(
        "Fastest Execution",
        f"{fastest_duration:.2f} sec"
    )

    insight_col2.metric(
        "Slowest Execution",
        f"{slowest_duration:.2f} sec"
    )

    insight_col3, insight_col4 = st.columns(2)

    insight_col3.metric(
        "Median Execution Time",
        f"{median_duration:.2f} sec"
    )

    insight_col4.metric(
        "90th Percentile Duration",
        f"{percentile_90:.2f} sec"
    )

    st.metric(
        "Unusually Slow Runs",
        len(unusually_slow)
    )

    # Display unusually slow execution records
    st.subheader("Unusually Slow Pipeline Executions")

    if not unusually_slow.empty:

        st.dataframe(
            unusually_slow[
                [
                    "run_id",
                    "start_time",
                    "status",
                    "duration_seconds"
                ]
            ].sort_values(
                "duration_seconds",
                ascending=False
            ),
            width="stretch",
            hide_index=True
        )

    else:
        st.success("No unusually slow executions detected.")

else:

    st.info("No valid execution duration records available.")
    # --------------------------------------------------
# 8.12 PIPELINE EXECUTION DISTRIBUTION ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Distribution Analysis")

distribution_data = df.dropna(
    subset=["duration_seconds"]
).copy()

distribution_data = distribution_data[
    distribution_data["duration_seconds"] >= 0
]

if not distribution_data.empty:

    # Calculate execution duration thresholds
    durations = distribution_data["duration_seconds"]

    fast_threshold = durations.quantile(0.33)
    medium_threshold = durations.quantile(0.66)

    # Categorize executions
    def categorize_duration(duration):

        if duration <= fast_threshold:
            return "Fast"

        elif duration <= medium_threshold:
            return "Medium"

        else:
            return "Slow"

    distribution_data["execution_category"] = (
        distribution_data["duration_seconds"]
        .apply(categorize_duration)
    )

    # Calculate category counts
    category_counts = (
        distribution_data["execution_category"]
        .value_counts()
        .reindex(
            ["Fast", "Medium", "Slow"],
            fill_value=0
        )
    )

    # Calculate category percentages
    category_percentages = (
        category_counts / len(distribution_data) * 100
    )

    # Display category metrics
    st.subheader("Execution Category Summary")

    dist_col1, dist_col2, dist_col3 = st.columns(3)

    dist_col1.metric(
        "Fast Executions",
        int(category_counts["Fast"]),
        f"{category_percentages['Fast']:.2f}%"
    )

    dist_col2.metric(
        "Medium Executions",
        int(category_counts["Medium"]),
        f"{category_percentages['Medium']:.2f}%"
    )

    dist_col3.metric(
        "Slow Executions",
        int(category_counts["Slow"]),
        f"{category_percentages['Slow']:.2f}%"
    )

    # Display distribution chart
    st.subheader("Execution Duration Distribution")

    st.bar_chart(category_counts)

    # Display percentage chart
    st.subheader("Execution Percentage Distribution")

    st.bar_chart(category_percentages)

    # Display detailed execution records
    st.subheader("Categorized Pipeline Executions")

    st.dataframe(
        distribution_data[
            [
                "run_id",
                "status",
                "duration_seconds",
                "execution_category"
            ]
        ].sort_values(
            "duration_seconds",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No valid execution duration records available."
    )
    # --------------------------------------------------
# 8.13 PIPELINE EXECUTION TIME COMPARISON
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Time Comparison")

comparison_data = df.dropna(
    subset=["duration_seconds"]
).copy()

comparison_data = comparison_data[
    comparison_data["duration_seconds"] >= 0
]

comparison_data = comparison_data[
    comparison_data["status"].isin(["SUCCESS", "FAILED"])
]

if not comparison_data.empty:

    # Calculate duration statistics by status
    time_comparison = (
        comparison_data.groupby("status")["duration_seconds"]
        .agg(["min", "mean", "max", "count"])
        .round(2)
    )

    time_comparison.columns = [
        "Minimum Duration (sec)",
        "Average Duration (sec)",
        "Maximum Duration (sec)",
        "Number of Runs"
    ]

    # Display comparison chart
    st.subheader("Average Execution Time by Status")

    average_comparison = (
        comparison_data.groupby("status")["duration_seconds"]
        .mean()
    )

    st.bar_chart(average_comparison)

    # Display minimum, average and maximum comparison
    st.subheader("Execution Time Statistics")

    statistics_comparison = (
        comparison_data.groupby("status")["duration_seconds"]
        .agg(["min", "mean", "max"])
    )

    statistics_comparison.columns = [
        "Minimum",
        "Average",
        "Maximum"
    ]

    st.bar_chart(statistics_comparison)

    # Display detailed comparison table
    st.subheader("Successful vs Failed Execution Details")

    st.dataframe(
        time_comparison,
        width="stretch"
    )

    # Display total records by status
    st.write(
        f"Total executions compared: {len(comparison_data)}"
    )

else:

    st.info(
        "Not enough valid execution records for comparison."
    )

     # --------------------------------------------------
# 8.14 PIPELINE EXECUTION PERFORMANCE RANKING
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Performance Ranking")

ranking_data = df.dropna(
    subset=["duration_seconds"]
).copy()

ranking_data = ranking_data[
    ranking_data["duration_seconds"] >= 0
]

if not ranking_data.empty:

    # Top 5 fastest executions
    fastest_executions = ranking_data.nsmallest(
        5,
        "duration_seconds"
    ).copy()

    fastest_executions.insert(
        0,
        "Rank",
        range(1, len(fastest_executions) + 1)
    )

    # Top 5 slowest executions
    slowest_executions = ranking_data.nlargest(
        5,
        "duration_seconds"
    ).copy()

    slowest_executions.insert(
        0,
        "Rank",
        range(1, len(slowest_executions) + 1)
    )

    # Display fastest executions
    st.subheader("Top 5 Fastest Executions")

    st.dataframe(
        fastest_executions[
            ["Rank", "run_id", "status", "duration_seconds"]
        ],
        width="stretch",
        hide_index=True
    )

    # Display slowest executions
    st.subheader("Top 5 Slowest Executions")

    st.dataframe(
        slowest_executions[
            ["Rank", "run_id", "status", "duration_seconds"]
        ],
        width="stretch",
        hide_index=True
    )

    # Compare execution rankings
    st.subheader("Execution Performance Ranking Chart")

    ranking_chart_data = pd.DataFrame({
        "Fastest 5": fastest_executions[
            "duration_seconds"
        ].reset_index(drop=True),

        "Slowest 5": slowest_executions[
            "duration_seconds"
        ].reset_index(drop=True)
    })

    ranking_chart_data.index = [
        f"Rank {i}" for i in range(1, len(ranking_chart_data) + 1)
    ]

    st.bar_chart(ranking_chart_data)

    st.success(
        f"Performance ranking completed for "
        f"{len(ranking_data)} pipeline executions."
    )

else:

    st.info(
        "No valid execution records available for ranking."
    )
    # --------------------------------------------------
# 8.15 PIPELINE EXECUTION STABILITY ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Stability Analysis")

stability_data = df.dropna(
    subset=["duration_seconds"]
).copy()

stability_data = stability_data[
    stability_data["duration_seconds"] >= 0
].sort_values("start_time")

if len(stability_data) >= 2:

    durations = stability_data["duration_seconds"]

    # Calculate execution stability metrics
    average_time = durations.mean()
    standard_deviation = durations.std(ddof=0)

    variability = (
        standard_deviation / average_time * 100
        if average_time > 0 else 0
    )

    # Classify pipeline stability
    if variability <= 10:
        stability_status = "Stable"

    elif variability <= 25:
        stability_status = "Moderately Stable"

    else:
        stability_status = "Unstable"

    # Display stability metrics
    stability_col1, stability_col2 = st.columns(2)

    stability_col1.metric(
        "Average Execution Time",
        f"{average_time:.2f} sec"
    )

    stability_col2.metric(
        "Standard Deviation",
        f"{standard_deviation:.2f} sec"
    )

    stability_col3, stability_col4 = st.columns(2)

    stability_col3.metric(
        "Execution Time Variability",
        f"{variability:.2f}%"
    )

    stability_col4.metric(
        "Pipeline Stability",
        stability_status
    )

    # Explain the result
    st.info(
        "Stability is estimated using the coefficient of "
        "variation. Lower variability means more consistent "
        "execution durations."
    )

    st.caption(
        "Classification: Stable = 10% or less; "
        "Moderately Stable = above 10% to 25%; "
        "Unstable = above 25%. These are project-defined thresholds."
    )

    # Prepare duration trend chart
    stability_chart = stability_data[
        ["duration_seconds"]
    ].reset_index(drop=True)

    stability_chart.index = [
        f"Run {i}"
        for i in range(1, len(stability_chart) + 1)
    ]

    stability_chart["Average Duration"] = average_time

    # Display stability chart
    st.subheader("Execution Duration Consistency Trend")

    st.line_chart(stability_chart)

else:

    st.info(
        "At least two valid execution records are required "
        "for stability analysis."
    )
    # --------------------------------------------------
# 8.16 PIPELINE EXECUTION CAPACITY ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Capacity Analysis")

capacity_data = df.dropna(
    subset=["start_time"]
).copy()

if not capacity_data.empty:

    # Calculate total execution capacity
    total_capacity = len(capacity_data)

    successful_capacity = (
        capacity_data["status"] == "SUCCESS"
    ).sum()

    failed_capacity = (
        capacity_data["status"] == "FAILED"
    ).sum()

    failed_percentage = (
        failed_capacity / total_capacity * 100
        if total_capacity > 0 else 0
    )

    # Display capacity metrics
    capacity_col1, capacity_col2 = st.columns(2)

    capacity_col1.metric(
        "Total Pipeline Executions",
        int(total_capacity)
    )

    capacity_col2.metric(
        "Successful Executions",
        int(successful_capacity)
    )

    capacity_col3, capacity_col4 = st.columns(2)

    capacity_col3.metric(
        "Failed Executions",
        int(failed_capacity)
    )

    capacity_col4.metric(
        "Failure Percentage",
        f"{failed_percentage:.2f}%"
    )

    # Calculate daily execution volume
    capacity_data["execution_date"] = (
        capacity_data["start_time"].dt.date
    )

    daily_capacity = (
        capacity_data.groupby("execution_date")
        .size()
        .reset_index(name="total_executions")
        .sort_values("execution_date")
    )

    # Display daily workload chart
    st.subheader("Daily Pipeline Workload")

    workload_chart = daily_capacity.set_index(
        "execution_date"
    )

    st.bar_chart(workload_chart)

    # Display daily execution table
    st.subheader("Daily Execution Capacity Summary")

    st.dataframe(
        daily_capacity.sort_values(
            "execution_date",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

    # Calculate average daily executions
    average_daily_executions = (
        daily_capacity["total_executions"].mean()
    )

    st.metric(
        "Average Daily Executions",
        f"{average_daily_executions:.2f}"
    )

else:

    st.info(
        "No valid pipeline execution records available."
    )
# --------------------------------------------------
# 8.17 PIPELINE EXECUTION DURATION SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Duration Summary")

duration_data = df.dropna(
    subset=["duration_seconds"]
).copy()

if not duration_data.empty:

    total_duration = (
        duration_data["duration_seconds"].sum()
    )

    average_duration = (
        duration_data["duration_seconds"].mean()
    )

    minimum_duration = (
        duration_data["duration_seconds"].min()
    )

    maximum_duration = (
        duration_data["duration_seconds"].max()
    )

    duration_col1, duration_col2 = st.columns(2)

    duration_col1.metric(
        "Total Execution Time",
        f"{total_duration:.2f} seconds"
    )

    duration_col2.metric(
        "Average Execution Time",
        f"{average_duration:.2f} seconds"
    )

    duration_col3, duration_col4 = st.columns(2)

    duration_col3.metric(
        "Fastest Execution",
        f"{minimum_duration:.2f} seconds"
    )

    duration_col4.metric(
        "Longest Execution",
        f"{maximum_duration:.2f} seconds"
    )

else:

    st.info(
        "No valid execution duration records available."
    )






# --------------------------------------------------
# 9. EXECUTION DURATION TREND
# --------------------------------------------------

st.header("Pipeline Execution Duration Trend")

duration_data = df.dropna(
    subset=["start_time", "duration_seconds"]
).sort_values("start_time")

if not duration_data.empty:

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        duration_data["start_time"],
        duration_data["duration_seconds"],
        marker="o"
    )

    ax.set_title("Execution Duration Over Time")
    ax.set_xlabel("Execution Time")
    ax.set_ylabel("Duration (Seconds)")

    fig.autofmt_xdate()

    st.pyplot(fig)
    plt.close(fig)

else:
    st.info("No duration data available.")

# --------------------------------------------------
# 10. EXISTING MONITORING CHARTS
# --------------------------------------------------

st.header("Generated Monitoring Reports")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    st.subheader("Execution Trend")

    if EXECUTION_CHART.exists():
        st.image(
            str(EXECUTION_CHART),
            width="stretch"
        )
    else:
        st.info("Execution trend image not found.")

with chart_col2:

    st.subheader("Status Trend")

    if STATUS_CHART.exists():
        st.image(
            str(STATUS_CHART),
            width="stretch"
        )
    else:
        st.info("Status trend image not found.")

# --------------------------------------------------
# 11. PERFORMANCE REPORT
# --------------------------------------------------

st.header("Pipeline Performance Report")

if REPORT_FILE.exists():

    report_text = REPORT_FILE.read_text(
        encoding="utf-8"
    )

    st.text(report_text)

else:
    st.warning("Performance report not found.")

# --------------------------------------------------
# 11.5 PIPELINE RUN DETAILS
# --------------------------------------------------

st.divider()

st.header("Pipeline Run Details")

if not df.empty:

    run_options = df["run_id"].dropna().astype(str).tolist()

    selected_run = st.selectbox(
        "Select a Pipeline Run",
        options=run_options
    )

    selected_details = df[
        df["run_id"].astype(str) == selected_run
    ]

    if not selected_details.empty:

        run = selected_details.iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Run Status",
            run["status"]
        )

        col2.metric(
            "Duration",
            f"{run['duration_seconds']:.2f} sec"
            if pd.notna(run["duration_seconds"])
            else "N/A"
        )

        col3.metric(
            "Failed Stage",
            str(run["failed_stage"])
            if pd.notna(run["failed_stage"])
            and str(run["failed_stage"]).strip()
            else "None"
        )

        st.write("**Run ID:**", run["run_id"])
        st.write("**Start Time:**", run["start_time"])
        st.write("**End Time:**", run["end_time"])

else:
    st.info("No pipeline run details available.")
    # --------------------------------------------------
# 11.6 PIPELINE EXECUTION PERFORMANCE ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Performance Analysis")

performance_data = df.dropna(
    subset=["duration_seconds"]
).copy()

if not performance_data.empty:

    # Calculate execution performance
    average_performance = (
        performance_data["duration_seconds"].mean()
    )

    median_performance = (
        performance_data["duration_seconds"].median()
    )

    fastest_performance = (
        performance_data["duration_seconds"].min()
    )

    slowest_performance = (
        performance_data["duration_seconds"].max()
    )

    # Display performance metrics
    perf_col1, perf_col2 = st.columns(2)

    perf_col1.metric(
        "Average Duration",
        f"{average_performance:.2f} sec"
    )

    perf_col2.metric(
        "Median Duration",
        f"{median_performance:.2f} sec"
    )

    perf_col3, perf_col4 = st.columns(2)

    perf_col3.metric(
        "Fastest Run",
        f"{fastest_performance:.2f} sec"
    )

    perf_col4.metric(
        "Slowest Run",
        f"{slowest_performance:.2f} sec"
    )

    # Display execution duration comparison
    st.subheader("Execution Duration Comparison")

    performance_chart = performance_data[
        ["duration_seconds"]
    ].reset_index(drop=True)

    performance_chart.index = [
        f"Run {i}"
        for i in range(1, len(performance_chart) + 1)
    ]

    st.bar_chart(performance_chart)

else:

    st.info(
        "No valid execution duration data available "
        "for performance analysis."
    )
    # --------------------------------------------------
# 11.7 PIPELINE EXECUTION STATUS DISTRIBUTION
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Status Distribution")

if not df.empty:

    # Calculate execution status counts
    status_summary = (
        df["status"]
        .value_counts()
        .reset_index()
    )

    status_summary.columns = [
        "Execution Status",
        "Total Executions"
    ]

    total_status_runs = status_summary[
        "Total Executions"
    ].sum()

    successful_runs = (
        df["status"] == "SUCCESS"
    ).sum()

    failed_runs = (
        df["status"] == "FAILED"
    ).sum()

    success_percentage = (
        successful_runs / total_status_runs * 100
        if total_status_runs > 0 else 0
    )

    # Display status metrics
    status_col1, status_col2 = st.columns(2)

    status_col1.metric(
        "Successful Executions",
        int(successful_runs)
    )

    status_col2.metric(
        "Failed Executions",
        int(failed_runs)
    )

    st.metric(
        "Success Percentage",
        f"{success_percentage:.2f}%"
    )

    # Display status distribution chart
    st.subheader("Pipeline Status Distribution")

    st.bar_chart(
        status_summary.set_index("Execution Status")
    )

    # Display execution status table
    st.subheader("Execution Status Summary")

    st.dataframe(
        status_summary,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No pipeline execution records available "
        "for status distribution analysis."
    )
# --------------------------------------------------
# 11.8 PIPELINE SUCCESS AND FAILURE TREND ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Success and Failure Trend Analysis")

trend_data = df.dropna(
    subset=["start_time"]
).copy()

if not trend_data.empty:

    # Extract execution date
    trend_data["execution_date"] = (
        trend_data["start_time"].dt.date
    )

    # Calculate daily success and failure counts
    daily_status_trend = (
        trend_data.groupby(
            ["execution_date", "status"]
        )
        .size()
        .unstack(fill_value=0)
    )

    # Ensure both status columns exist
    for status in ["SUCCESS", "FAILED"]:
        if status not in daily_status_trend.columns:
            daily_status_trend[status] = 0

    daily_status_trend = daily_status_trend[
        ["SUCCESS", "FAILED"]
    ]

    # Display daily success trend
    st.subheader("Daily Successful Execution Trend")

    st.line_chart(
        daily_status_trend[["SUCCESS"]]
    )

    # Display daily failure trend
    st.subheader("Daily Failed Execution Trend")

    st.line_chart(
        daily_status_trend[["FAILED"]]
    )

    # Display comparison chart
    st.subheader("Success vs Failure Comparison")

    st.bar_chart(daily_status_trend)

    # Calculate reliability
    total_trend_runs = (
        daily_status_trend["SUCCESS"].sum()
        + daily_status_trend["FAILED"].sum()
    )

    reliability_percentage = (
        daily_status_trend["SUCCESS"].sum()
        / total_trend_runs * 100
        if total_trend_runs > 0 else 0
    )

    st.metric(
        "Overall Execution Reliability",
        f"{reliability_percentage:.2f}%"
    )

    # Display summary table
    st.subheader("Daily Success and Failure Summary")

    st.dataframe(
        daily_status_trend.reset_index(),
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No execution records available for trend analysis."
    )
# --------------------------------------------------
# 11.9 PIPELINE EXECUTION RELIABILITY ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Reliability Analysis")

reliability_data = df[
    df["status"].isin(["SUCCESS", "FAILED"])
].copy()

if not reliability_data.empty:

    # Calculate execution counts
    total_reliability_runs = len(reliability_data)

    successful_reliability_runs = (
        reliability_data["status"] == "SUCCESS"
    ).sum()

    failed_reliability_runs = (
        reliability_data["status"] == "FAILED"
    ).sum()

    # Calculate reliability percentages
    reliability_rate = (
        successful_reliability_runs
        / total_reliability_runs * 100
    )

    failure_rate = (
        failed_reliability_runs
        / total_reliability_runs * 100
    )

    # Classify reliability
    if reliability_rate >= 95:
        reliability_status = "Excellent"

    elif reliability_rate >= 85:
        reliability_status = "Good"

    elif reliability_rate >= 70:
        reliability_status = "Moderate"

    else:
        reliability_status = "Needs Improvement"

    # Display reliability metrics
    reliability_col1, reliability_col2 = st.columns(2)

    reliability_col1.metric(
        "Overall Pipeline Reliability",
        f"{reliability_rate:.2f}%"
    )

    reliability_col2.metric(
        "Successful Execution Rate",
        f"{reliability_rate:.2f}%"
    )

    reliability_col3, reliability_col4 = st.columns(2)

    reliability_col3.metric(
        "Failed Execution Rate",
        f"{failure_rate:.2f}%"
    )

    reliability_col4.metric(
        "Reliability Status",
        reliability_status
    )

    # Create reliability summary
    reliability_summary = pd.DataFrame({
        "Metric": [
            "Total Executions",
            "Successful Executions",
            "Failed Executions",
            "Success Rate",
            "Failure Rate",
            "Reliability Status"
        ],
        "Value": [
            total_reliability_runs,
            successful_reliability_runs,
            failed_reliability_runs,
            f"{reliability_rate:.2f}%",
            f"{failure_rate:.2f}%",
            reliability_status
        ]
    })

    st.subheader("Pipeline Reliability Summary")

    st.dataframe(
        reliability_summary,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No successful or failed execution records "
        "available for reliability analysis."
    )
    # --------------------------------------------------
# 11.10 PIPELINE EXECUTION EFFICIENCY ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Efficiency Analysis")

efficiency_data = df.dropna(
    subset=["duration_seconds"]
).copy()

efficiency_data = efficiency_data[
    efficiency_data["duration_seconds"] >= 0
]

if not efficiency_data.empty:

    # Calculate execution statistics
    average_efficiency = (
        efficiency_data["duration_seconds"].mean()
    )

    median_efficiency = (
        efficiency_data["duration_seconds"].median()
    )

    fastest_efficiency = (
        efficiency_data["duration_seconds"].min()
    )

    slowest_efficiency = (
        efficiency_data["duration_seconds"].max()
    )

    # Classify execution efficiency
    if average_efficiency <= 10:
        efficiency_status = "Highly Efficient"

    elif average_efficiency <= 30:
        efficiency_status = "Efficient"

    elif average_efficiency <= 60:
        efficiency_status = "Moderate"

    else:
        efficiency_status = "Needs Optimization"

    # Display efficiency metrics
    efficiency_col1, efficiency_col2 = st.columns(2)

    efficiency_col1.metric(
        "Average Execution Duration",
        f"{average_efficiency:.2f} sec"
    )

    efficiency_col2.metric(
        "Median Execution Duration",
        f"{median_efficiency:.2f} sec"
    )

    efficiency_col3, efficiency_col4 = st.columns(2)

    efficiency_col3.metric(
        "Fastest Execution",
        f"{fastest_efficiency:.2f} sec"
    )

    efficiency_col4.metric(
        "Slowest Execution",
        f"{slowest_efficiency:.2f} sec"
    )

    st.metric(
        "Execution Efficiency Status",
        efficiency_status
    )

    # Display execution comparison chart
    st.subheader("Execution Efficiency Comparison")

    efficiency_chart = efficiency_data[
        ["duration_seconds"]
    ].reset_index(drop=True)

    efficiency_chart.index = [
        f"Run {i}"
        for i in range(1, len(efficiency_chart) + 1)
    ]

    st.line_chart(efficiency_chart)

    # Create efficiency summary
    efficiency_summary = pd.DataFrame({
        "Metric": [
            "Average Duration",
            "Median Duration",
            "Fastest Duration",
            "Slowest Duration",
            "Efficiency Status"
        ],
        "Value": [
            f"{average_efficiency:.2f} sec",
            f"{median_efficiency:.2f} sec",
            f"{fastest_efficiency:.2f} sec",
            f"{slowest_efficiency:.2f} sec",
            efficiency_status
        ]
    })

    st.subheader("Execution Efficiency Summary")

    st.dataframe(
        efficiency_summary,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No valid execution duration records available "
        "for efficiency analysis."
    )
    
# --------------------------------------------------
# 11.11 PIPELINE EXECUTION RESOURCE UTILIZATION ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Execution Resource Utilization Analysis")

# Locate resource monitoring CSV
resource_file = (
    PROJECT_ROOT
    / "data"
    / "pipeline_history"
    / "resource_utilization.csv"
)

if resource_file.exists():

    resource_data = pd.read_csv(resource_file)

    if not resource_data.empty:

        st.subheader("Resource Utilization Metrics")

        average_cpu = resource_data["cpu_percent"].mean()
        average_memory = resource_data["memory_percent"].mean()
        average_process_memory = resource_data["process_memory_mb"].mean()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average CPU Utilization",
            f"{average_cpu:.2f}%"
        )

        col2.metric(
            "Average System Memory",
            f"{average_memory:.2f}%"
        )

        col3.metric(
            "Average Runner Memory",
            f"{average_process_memory:.2f} MB"
        )

        st.subheader("CPU Utilization Trend")

        st.line_chart(
            resource_data.set_index("timestamp")["cpu_percent"]
        )

        st.subheader("System Memory Utilization Trend")

        st.line_chart(
            resource_data.set_index("timestamp")["memory_percent"]
        )

        st.subheader("Runner Process Memory Trend")

        st.line_chart(
            resource_data.set_index("timestamp")["process_memory_mb"]
        )

        st.subheader("Resource Monitoring Records")

        st.dataframe(
            resource_data,
            width="stretch"
        )

    else:

        st.info("Resource monitoring file contains no measurements.")

else:

    st.warning("Resource monitoring CSV file was not found.")
    # --------------------------------------------------
# 11.12 PIPELINE RESOURCE UTILIZATION PERFORMANCE ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Utilization Performance Analysis")

if resource_file.exists() and not resource_data.empty:

    st.subheader("CPU Performance Analysis")

    peak_cpu = resource_data["cpu_percent"].max()
    minimum_cpu = resource_data["cpu_percent"].min()

    cpu_col1, cpu_col2 = st.columns(2)

    cpu_col1.metric(
        "Peak CPU Utilization",
        f"{peak_cpu:.2f}%"
    )

    cpu_col2.metric(
        "Minimum CPU Utilization",
        f"{minimum_cpu:.2f}%"
    )

    st.subheader("System Memory Performance Analysis")

    peak_memory = resource_data["memory_percent"].max()
    minimum_memory = resource_data["memory_percent"].min()

    memory_col1, memory_col2 = st.columns(2)

    memory_col1.metric(
        "Peak System Memory",
        f"{peak_memory:.2f}%"
    )

    memory_col2.metric(
        "Minimum System Memory",
        f"{minimum_memory:.2f}%"
    )

    st.subheader("Runner Process Memory Analysis")

    peak_process_memory = resource_data[
        "process_memory_mb"
    ].max()

    minimum_process_memory = resource_data[
        "process_memory_mb"
    ].min()

    process_col1, process_col2 = st.columns(2)

    process_col1.metric(
        "Peak Runner Memory",
        f"{peak_process_memory:.2f} MB"
    )

    process_col2.metric(
        "Minimum Runner Memory",
        f"{minimum_process_memory:.2f} MB"
    )

    st.subheader("Resource Performance Summary")

    performance_summary = pd.DataFrame({
        "Resource": [
            "CPU Utilization",
            "System Memory",
            "Runner Process Memory"
        ],
        "Average": [
            resource_data["cpu_percent"].mean(),
            resource_data["memory_percent"].mean(),
            resource_data["process_memory_mb"].mean()
        ],
        "Maximum": [
            peak_cpu,
            peak_memory,
            peak_process_memory
        ],
        "Minimum": [
            minimum_cpu,
            minimum_memory,
            minimum_process_memory
        ]
    })

    st.dataframe(
        performance_summary.round(2),
        width="stretch"
    )

else:

    st.info(
        "Resource performance data is not available."
    )

# --------------------------------------------------
# 11.13 PIPELINE RESOURCE EFFICIENCY ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Efficiency Analysis")

if resource_file.exists() and not resource_data.empty:

    # Calculate average resource utilization
    avg_cpu = resource_data["cpu_percent"].mean()
    avg_memory = resource_data["memory_percent"].mean()
    avg_process_memory = resource_data["process_memory_mb"].mean()

    st.subheader("Average Resource Consumption")

    efficiency_col1, efficiency_col2, efficiency_col3 = st.columns(3)

    efficiency_col1.metric(
        "Average CPU Usage",
        f"{avg_cpu:.2f}%"
    )

    efficiency_col2.metric(
        "Average System Memory Usage",
        f"{avg_memory:.2f}%"
    )

    efficiency_col3.metric(
        "Average Runner Memory",
        f"{avg_process_memory:.2f} MB"
    )

    # Classify observed system resource pressure
    if avg_cpu < 50 and avg_memory < 80:
        resource_status = "Low Resource Pressure"

    elif avg_cpu < 80 and avg_memory < 90:
        resource_status = "Moderate Resource Pressure"

    else:
        resource_status = "High Resource Pressure"

    st.subheader("Resource Utilization Status")

    st.info(
        f"Observed System Resource Status: {resource_status}"
    )

    st.subheader("Resource Consumption Comparison")

    efficiency_summary = pd.DataFrame({
        "Resource": [
            "CPU Usage",
            "System Memory Usage",
            "Runner Process Memory"
        ],
        "Average Usage": [
            avg_cpu,
            avg_memory,
            avg_process_memory
        ],
        "Unit": [
            "%",
            "%",
            "MB"
        ]
    })

    st.dataframe(
        efficiency_summary.round(2),
        width="stretch"
    )

    st.caption(
        "Resource pressure classification uses system-wide CPU "
        "and memory measurements. It is an indicator of overall "
        "system usage, not a direct measurement of pipeline efficiency."
    )

else:

    st.info(
        "Resource utilization data is not available."
    )

# --------------------------------------------------
# 11.14 PIPELINE RESOURCE USAGE TREND ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Usage Trend Analysis")

if resource_file.exists() and not resource_data.empty:

    # Convert timestamps into datetime values
    trend_data = resource_data.copy()

    trend_data["timestamp"] = pd.to_datetime(
        trend_data["timestamp"],
        errors="coerce"
    )

    trend_data = trend_data.dropna(
        subset=["timestamp"]
    ).sort_values("timestamp")

    if not trend_data.empty:

        st.subheader("CPU Usage Over Time")

        st.line_chart(
            trend_data.set_index("timestamp")["cpu_percent"]
        )

        st.subheader("System Memory Usage Over Time")

        st.line_chart(
            trend_data.set_index("timestamp")["memory_percent"]
        )

        st.subheader("Runner Process Memory Over Time")

        st.line_chart(
            trend_data.set_index("timestamp")["process_memory_mb"]
        )

        st.subheader("Resource Usage Trend Comparison")

        comparison_data = trend_data[
            [
                "timestamp",
                "cpu_percent",
                "memory_percent"
            ]
        ].set_index("timestamp")

        st.line_chart(comparison_data)

        st.subheader("Resource Trend Summary")

        trend_summary = pd.DataFrame({
            "Resource": [
                "CPU Utilization",
                "System Memory",
                "Runner Process Memory"
            ],
            "First Measurement": [
                trend_data["cpu_percent"].iloc[0],
                trend_data["memory_percent"].iloc[0],
                trend_data["process_memory_mb"].iloc[0]
            ],
            "Latest Measurement": [
                trend_data["cpu_percent"].iloc[-1],
                trend_data["memory_percent"].iloc[-1],
                trend_data["process_memory_mb"].iloc[-1]
            ],
            "Change": [
                trend_data["cpu_percent"].iloc[-1] - trend_data["cpu_percent"].iloc[0],
                trend_data["memory_percent"].iloc[-1] - trend_data["memory_percent"].iloc[0],
                trend_data["process_memory_mb"].iloc[-1] - trend_data["process_memory_mb"].iloc[0]
            ]
        })

        st.dataframe(
            trend_summary.round(2),
            width="stretch"
        )

    else:

        st.info("No valid timestamps are available for trend analysis.")

else:

    st.info("Resource monitoring data is not available.")

# --------------------------------------------------
# 11.15 PIPELINE RESOURCE USAGE ALERTS AND THRESHOLD MONITORING
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Usage Alerts and Threshold Monitoring")

if resource_file.exists() and not resource_data.empty:

    # Configurable monitoring thresholds
    CPU_THRESHOLD = 80.0
    MEMORY_THRESHOLD = 90.0
    PROCESS_MEMORY_THRESHOLD = 500.0

    # Get the latest resource measurements
    alert_data = resource_data.copy()

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        alert_data[column] = pd.to_numeric(
            alert_data[column],
            errors="coerce"
        )

    alert_data = alert_data.dropna(
        subset=[
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    )

    if not alert_data.empty:

        latest = alert_data.iloc[-1]

        current_cpu = latest["cpu_percent"]
        current_memory = latest["memory_percent"]
        current_process_memory = latest["process_memory_mb"]

        st.subheader("Latest Resource Measurements")

        alert_col1, alert_col2, alert_col3 = st.columns(3)

        alert_col1.metric(
            "Latest CPU Usage",
            f"{current_cpu:.2f}%"
        )

        alert_col2.metric(
            "Latest System Memory",
            f"{current_memory:.2f}%"
        )

        alert_col3.metric(
            "Latest Runner Memory",
            f"{current_process_memory:.2f} MB"
        )

        st.subheader("Resource Threshold Alerts")

        alerts = []

        if current_cpu >= CPU_THRESHOLD:
            alerts.append(
                f"CPU usage is high: {current_cpu:.2f}%"
            )

        if current_memory >= MEMORY_THRESHOLD:
            alerts.append(
                f"System memory usage is high: {current_memory:.2f}%"
            )

        if current_process_memory >= PROCESS_MEMORY_THRESHOLD:
            alerts.append(
                f"Runner process memory is high: "
                f"{current_process_memory:.2f} MB"
            )

        if alerts:

            for alert in alerts:
                st.warning(f"Resource Alert: {alert}")

            st.error("Resource monitoring detected threshold alerts.")

        else:

            st.success(
                "All latest resource measurements are within "
                "the configured thresholds."
            )

        st.subheader("Configured Resource Thresholds")

        threshold_summary = pd.DataFrame({
            "Resource": [
                "CPU Usage",
                "System Memory",
                "Runner Process Memory"
            ],
            "Current Usage": [
                current_cpu,
                current_memory,
                current_process_memory
            ],
            "Alert Threshold": [
                CPU_THRESHOLD,
                MEMORY_THRESHOLD,
                PROCESS_MEMORY_THRESHOLD
            ],
            "Unit": [
                "%",
                "%",
                "MB"
            ]
        })

        st.dataframe(
            threshold_summary.round(2),
            width="stretch"
        )

    else:

        st.info(
            "No valid resource measurements are available "
            "for alert monitoring."
        )

else:

    st.info(
        "Resource monitoring data is not available."
    )

# --------------------------------------------------
# 11.16 PIPELINE RESOURCE HEALTH STATUS DASHBOARD
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Status Dashboard")

if resource_file.exists() and not resource_data.empty:

    health_data = resource_data.copy()

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        health_data[column] = pd.to_numeric(
            health_data[column],
            errors="coerce"
        )

    health_data = health_data.dropna(
        subset=[
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    )

    if not health_data.empty:

        latest = health_data.iloc[-1]

        cpu = latest["cpu_percent"]
        memory = latest["memory_percent"]
        process_memory = latest["process_memory_mb"]

        # Health classification
        def get_resource_health(value, warning_limit, critical_limit):

            if value >= critical_limit:
                return "Critical"

            elif value >= warning_limit:
                return "Warning"

            return "Healthy"

        cpu_health = get_resource_health(
            cpu, 60, 80
        )

        memory_health = get_resource_health(
            memory, 80, 90
        )

        process_health = get_resource_health(
            process_memory, 400, 500
        )

        health_values = [
            cpu_health,
            memory_health,
            process_health
        ]

        if "Critical" in health_values:
            overall_health = "Critical"

        elif "Warning" in health_values:
            overall_health = "Warning"

        else:
            overall_health = "Healthy"

        st.subheader("Overall Resource Health")

        if overall_health == "Critical":
            st.error(f"Overall Resource Health: {overall_health}")

        elif overall_health == "Warning":
            st.warning(f"Overall Resource Health: {overall_health}")

        else:
            st.success(f"Overall Resource Health: {overall_health}")

        st.subheader("Individual Resource Health")

        health_col1, health_col2, health_col3 = st.columns(3)

        health_col1.metric(
            "CPU Health",
            cpu_health,
            f"{cpu:.2f}%"
        )

        health_col2.metric(
            "System Memory Health",
            memory_health,
            f"{memory:.2f}%"
        )

        health_col3.metric(
            "Runner Memory Health",
            process_health,
            f"{process_memory:.2f} MB"
        )

        st.subheader("Resource Health Summary")

        health_summary = pd.DataFrame({
            "Resource": [
                "CPU",
                "System Memory",
                "Runner Process Memory"
            ],
            "Current Usage": [
                cpu,
                memory,
                process_memory
            ],
            "Health Status": [
                cpu_health,
                memory_health,
                process_health
            ]
        })

        st.dataframe(
            health_summary.round(2),
            width="stretch"
        )

    else:

        st.info("No valid measurements available for health analysis.")

else:

    st.info("Resource monitoring data is not available.")
# --------------------------------------------------
# 11.17 PIPELINE RESOURCE HEALTH TREND ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Trend Analysis")

if resource_file.exists() and not resource_data.empty:

    trend_data = resource_data.copy()

    trend_data["timestamp"] = pd.to_datetime(
        trend_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        trend_data[column] = pd.to_numeric(
            trend_data[column],
            errors="coerce"
        )

    trend_data = trend_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not trend_data.empty:

        # Calculate resource health for every measurement

        trend_data["CPU Health"] = trend_data[
            "cpu_percent"
        ].apply(
            lambda value:
                "Critical" if value >= 80
                else "Warning" if value >= 60
                else "Healthy"
        )

        trend_data["Memory Health"] = trend_data[
            "memory_percent"
        ].apply(
            lambda value:
                "Critical" if value >= 90
                else "Warning" if value >= 80
                else "Healthy"
        )

        trend_data["Runner Memory Health"] = trend_data[
            "process_memory_mb"
        ].apply(
            lambda value:
                "Critical" if value >= 500
                else "Warning" if value >= 400
                else "Healthy"
        )

        # Resource health trend charts

        st.subheader("CPU Health Trend")

        st.line_chart(
            trend_data.set_index("timestamp")[
                "cpu_percent"
            ]
        )

        st.subheader("System Memory Health Trend")

        st.line_chart(
            trend_data.set_index("timestamp")[
                "memory_percent"
            ]
        )

        st.subheader("Runner Process Memory Health Trend")

        st.line_chart(
            trend_data.set_index("timestamp")[
                "process_memory_mb"
            ]
        )

        # Health status distribution

        st.subheader("Resource Health Status Distribution")

        health_counts = pd.DataFrame({
            "Health Status": [
                "Healthy",
                "Warning",
                "Critical"
            ],
            "CPU": [
                (trend_data["CPU Health"] == "Healthy").sum(),
                (trend_data["CPU Health"] == "Warning").sum(),
                (trend_data["CPU Health"] == "Critical").sum()
            ],
            "System Memory": [
                (trend_data["Memory Health"] == "Healthy").sum(),
                (trend_data["Memory Health"] == "Warning").sum(),
                (trend_data["Memory Health"] == "Critical").sum()
            ],
            "Runner Memory": [
                (trend_data["Runner Memory Health"] == "Healthy").sum(),
                (trend_data["Runner Memory Health"] == "Warning").sum(),
                (trend_data["Runner Memory Health"] == "Critical").sum()
            ]
        })

        st.dataframe(
            health_counts,
            hide_index=True,
            width="stretch"
        )

        # Latest resource health summary

        st.subheader("Latest Resource Health Status")

        latest_health = trend_data.iloc[-1]

        latest_summary = pd.DataFrame({
            "Resource": [
                "CPU",
                "System Memory",
                "Runner Process Memory"
            ],
            "Latest Usage": [
                f"{latest_health['cpu_percent']:.2f}%",
                f"{latest_health['memory_percent']:.2f}%",
                f"{latest_health['process_memory_mb']:.2f} MB"
            ],
            "Health Status": [
                latest_health["CPU Health"],
                latest_health["Memory Health"],
                latest_health["Runner Memory Health"]
            ]
        })

        st.dataframe(
            latest_summary,
            hide_index=True,
            width="stretch"
        )

    else:

        st.info("No valid resource health trend data available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.18 PIPELINE RESOURCE HEALTH SCORE ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Score Analysis")

if resource_file.exists() and not resource_data.empty:

    score_data = resource_data.copy()

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        score_data[column] = pd.to_numeric(
            score_data[column],
            errors="coerce"
        )

    score_data = score_data.dropna(
        subset=[
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    )

    if not score_data.empty:

        latest_score = score_data.iloc[-1]

        # Calculate individual resource scores.
        # A higher score indicates lower resource usage.

        cpu_score = max(
            0,
            100 - latest_score["cpu_percent"]
        )

        memory_score = max(
            0,
            100 - latest_score["memory_percent"]
        )

        runner_memory_score = max(
            0,
            100 - (
                latest_score["process_memory_mb"] / 500 * 100
            )
        )

        overall_score = (
            cpu_score + memory_score + runner_memory_score
        ) / 3

        if overall_score >= 70:
            score_status = "Good"

        elif overall_score >= 40:
            score_status = "Moderate"

        else:
            score_status = "Needs Attention"

        st.subheader("Overall Resource Health Score")

        st.metric(
            "Resource Health Score",
            f"{overall_score:.2f}/100",
            score_status
        )

        st.progress(
            min(max(overall_score / 100, 0.0), 1.0)
        )

        st.subheader("Individual Resource Scores")

        score_col1, score_col2, score_col3 = st.columns(3)

        score_col1.metric(
            "CPU Score",
            f"{cpu_score:.2f}/100"
        )

        score_col2.metric(
            "System Memory Score",
            f"{memory_score:.2f}/100"
        )

        score_col3.metric(
            "Runner Memory Score",
            f"{runner_memory_score:.2f}/100"
        )

        st.subheader("Resource Health Score Summary")

        score_summary = pd.DataFrame({
            "Resource": [
                "CPU",
                "System Memory",
                "Runner Process Memory"
            ],
            "Usage": [
                f"{latest_score['cpu_percent']:.2f}%",
                f"{latest_score['memory_percent']:.2f}%",
                f"{latest_score['process_memory_mb']:.2f} MB"
            ],
            "Health Score": [
                cpu_score,
                memory_score,
                runner_memory_score
            ]
        })

        st.dataframe(
            score_summary.round(2),
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Scores are indicative resource-usage indicators, "
            "not validated measures of pipeline performance. "
            "The runner memory score uses a 500 MB reference limit."
        )

    else:

        st.info("No valid resource measurements available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.19 PIPELINE RESOURCE HEALTH SCORE TREND ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Score Trend Analysis")

if resource_file.exists() and not resource_data.empty:

    score_trend_data = resource_data.copy()

    score_trend_data["timestamp"] = pd.to_datetime(
        score_trend_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        score_trend_data[column] = pd.to_numeric(
            score_trend_data[column],
            errors="coerce"
        )

    score_trend_data = score_trend_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not score_trend_data.empty:

        # Calculate individual resource health scores

        score_trend_data["CPU Score"] = (
            100 - score_trend_data["cpu_percent"]
        ).clip(lower=0, upper=100)

        score_trend_data["Memory Score"] = (
            100 - score_trend_data["memory_percent"]
        ).clip(lower=0, upper=100)

        score_trend_data["Runner Memory Score"] = (
            100 - (
                score_trend_data["process_memory_mb"]
                / 500 * 100
            )
        ).clip(lower=0, upper=100)

        # Calculate overall resource health score

        score_trend_data["Overall Health Score"] = (
            score_trend_data["CPU Score"]
            + score_trend_data["Memory Score"]
            + score_trend_data["Runner Memory Score"]
        ) / 3

        # Overall score trend

        st.subheader("Overall Resource Health Score Trend")

        st.line_chart(
            score_trend_data.set_index("timestamp")[
                "Overall Health Score"
            ]
        )

        # Individual score trends

        st.subheader("Individual Resource Health Score Trends")

        st.line_chart(
            score_trend_data.set_index("timestamp")[
                ["CPU Score", "Memory Score", "Runner Memory Score"]
            ]
        )

        # Score statistics

        st.subheader("Resource Health Score Statistics")

        score_col1, score_col2, score_col3 = st.columns(3)

        score_col1.metric(
            "Average Health Score",
            f"{score_trend_data['Overall Health Score'].mean():.2f}"
        )

        score_col2.metric(
            "Highest Health Score",
            f"{score_trend_data['Overall Health Score'].max():.2f}"
        )

        score_col3.metric(
            "Lowest Health Score",
            f"{score_trend_data['Overall Health Score'].min():.2f}"
        )

        # Latest versus earliest score

        st.subheader("Health Score Change Analysis")

        first_score = score_trend_data[
            "Overall Health Score"
        ].iloc[0]

        latest_score = score_trend_data[
            "Overall Health Score"
        ].iloc[-1]

        score_change = latest_score - first_score

        change_col1, change_col2, change_col3 = st.columns(3)

        change_col1.metric(
            "First Recorded Score",
            f"{first_score:.2f}"
        )

        change_col2.metric(
            "Latest Recorded Score",
            f"{latest_score:.2f}"
        )

        change_col3.metric(
            "Score Change",
            f"{score_change:+.2f}"
        )

        # Detailed score history

        st.subheader("Resource Health Score History")

        st.dataframe(
            score_trend_data[
                [
                    "timestamp",
                    "CPU Score",
                    "Memory Score",
                    "Runner Memory Score",
                    "Overall Health Score"
                ]
            ].round(2),
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Health scores are indicative resource-usage indicators. "
            "They are not direct measures of pipeline accuracy or reliability."
        )

    else:

        st.info("No valid resource score trend data available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.20 PIPELINE RESOURCE HEALTH RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Recommendations")

if resource_file.exists() and not resource_data.empty:

    recommendation_data = resource_data.copy()

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        recommendation_data[column] = pd.to_numeric(
            recommendation_data[column],
            errors="coerce"
        )

    recommendation_data = recommendation_data.dropna(
        subset=[
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    )

    if not recommendation_data.empty:

        latest_resource = recommendation_data.iloc[-1]

        cpu = latest_resource["cpu_percent"]
        memory = latest_resource["memory_percent"]
        process_memory = latest_resource["process_memory_mb"]

        recommendations = []

        # CPU recommendations

        if cpu >= 80:
            recommendations.append({
                "Resource": "CPU",
                "Status": "Critical",
                "Recommendation": (
                    "Review CPU-intensive tasks and consider "
                    "optimizing processing operations."
                )
            })

        elif cpu >= 60:
            recommendations.append({
                "Resource": "CPU",
                "Status": "Warning",
                "Recommendation": (
                    "Monitor CPU usage and review processing "
                    "workloads for possible optimization."
                )
            })

        else:
            recommendations.append({
                "Resource": "CPU",
                "Status": "Healthy",
                "Recommendation": (
                    "CPU usage is within the configured healthy range."
                )
            })

        # System memory recommendations

        if memory >= 90:
            recommendations.append({
                "Resource": "System Memory",
                "Status": "Critical",
                "Recommendation": (
                    "Review memory-intensive applications and "
                    "reduce unnecessary system memory usage."
                )
            })

        elif memory >= 80:
            recommendations.append({
                "Resource": "System Memory",
                "Status": "Warning",
                "Recommendation": (
                    "Monitor available memory and review "
                    "applications using significant memory."
                )
            })

        else:
            recommendations.append({
                "Resource": "System Memory",
                "Status": "Healthy",
                "Recommendation": (
                    "System memory usage is within the configured "
                    "healthy range."
                )
            })

        # Runner process memory recommendations

        if process_memory >= 500:
            recommendations.append({
                "Resource": "Runner Process Memory",
                "Status": "Critical",
                "Recommendation": (
                    "Investigate runner memory consumption and "
                    "review data processing operations."
                )
            })

        elif process_memory >= 400:
            recommendations.append({
                "Resource": "Runner Process Memory",
                "Status": "Warning",
                "Recommendation": (
                    "Monitor runner memory usage and review "
                    "memory-intensive processing steps."
                )
            })

        else:
            recommendations.append({
                "Resource": "Runner Process Memory",
                "Status": "Healthy",
                "Recommendation": (
                    "Runner process memory is within the configured "
                    "healthy range."
                )
            })

        recommendation_df = pd.DataFrame(recommendations)

        # Overall recommendation status

        st.subheader("Current Resource Condition")

        if "Critical" in recommendation_df["Status"].values:

            st.error(
                "Critical resource condition detected. "
                "Review the recommendations below."
            )

        elif "Warning" in recommendation_df["Status"].values:

            st.warning(
                "Resource usage requires monitoring. "
                "Review the recommendations below."
            )

        else:

            st.success(
                "All monitored resources are within their "
                "configured healthy ranges."
            )

        # Current resource metrics

        st.subheader("Latest Resource Measurements")

        rec_col1, rec_col2, rec_col3 = st.columns(3)

        rec_col1.metric(
            "CPU Usage",
            f"{cpu:.2f}%"
        )

        rec_col2.metric(
            "System Memory",
            f"{memory:.2f}%"
        )

        rec_col3.metric(
            "Runner Memory",
            f"{process_memory:.2f} MB"
        )

        # Recommendations table

        st.subheader("Resource Improvement Recommendations")

        st.dataframe(
            recommendation_df,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Recommendations are generated from the latest resource "
            "measurements using configured thresholds. CPU and system "
            "memory measurements are system-wide; runner memory "
            "measures the main pipeline process."
        )

    else:

        st.info("No valid resource measurements available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.21 PIPELINE RESOURCE HEALTH RECOMMENDATION HISTORY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Recommendation History")

if resource_file.exists() and not resource_data.empty:

    history_data = resource_data.copy()

    history_data["timestamp"] = pd.to_datetime(
        history_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        history_data[column] = pd.to_numeric(
            history_data[column],
            errors="coerce"
        )

    history_data = history_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not history_data.empty:

        # Determine historical health status

        def classify_resource(value, warning_limit, critical_limit):

            if value >= critical_limit:
                return "Critical"

            elif value >= warning_limit:
                return "Warning"

            return "Healthy"

        history_data["CPU Status"] = history_data[
            "cpu_percent"
        ].apply(
            lambda value: classify_resource(value, 60, 80)
        )

        history_data["Memory Status"] = history_data[
            "memory_percent"
        ].apply(
            lambda value: classify_resource(value, 80, 90)
        )

        history_data["Runner Memory Status"] = history_data[
            "process_memory_mb"
        ].apply(
            lambda value: classify_resource(value, 400, 500)
        )

        # Overall status for each measurement

        def overall_resource_status(row):

            statuses = [
                row["CPU Status"],
                row["Memory Status"],
                row["Runner Memory Status"]
            ]

            if "Critical" in statuses:
                return "Critical"

            elif "Warning" in statuses:
                return "Warning"

            return "Healthy"

        history_data["Overall Status"] = history_data.apply(
            overall_resource_status,
            axis=1
        )

        st.subheader("Historical Resource Health Status")

        st.line_chart(
            history_data.set_index("timestamp")[
                ["cpu_percent", "memory_percent"]
            ]
        )

        st.subheader("Historical Runner Memory Usage")

        st.line_chart(
            history_data.set_index("timestamp")[
                "process_memory_mb"
            ]
        )

        # Status counts

        st.subheader("Historical Health Status Distribution")

        status_summary = pd.DataFrame({
            "Status": [
                "Healthy",
                "Warning",
                "Critical"
            ],
            "Measurements": [
                (history_data["Overall Status"] == "Healthy").sum(),
                (history_data["Overall Status"] == "Warning").sum(),
                (history_data["Overall Status"] == "Critical").sum()
            ]
        })

        st.dataframe(
            status_summary,
            hide_index=True,
            width="stretch"
        )

        # Historical recommendation generation

        def generate_history_recommendation(row):

            recommendations = []

            if row["CPU Status"] == "Critical":
                recommendations.append(
                    "Review CPU-intensive processing"
                )

            elif row["CPU Status"] == "Warning":
                recommendations.append(
                    "Monitor CPU usage"
                )

            if row["Memory Status"] == "Critical":
                recommendations.append(
                    "Review system memory usage"
                )

            elif row["Memory Status"] == "Warning":
                recommendations.append(
                    "Monitor system memory"
                )

            if row["Runner Memory Status"] == "Critical":
                recommendations.append(
                    "Investigate runner memory consumption"
                )

            elif row["Runner Memory Status"] == "Warning":
                recommendations.append(
                    "Monitor runner memory usage"
                )

            if not recommendations:
                recommendations.append(
                    "No immediate resource action required"
                )

            return "; ".join(recommendations)

        history_data["Recommendations"] = history_data.apply(
            generate_history_recommendation,
            axis=1
        )

        st.subheader("Resource Recommendation History")

        st.dataframe(
            history_data[
                [
                    "timestamp",
                    "CPU Status",
                    "Memory Status",
                    "Runner Memory Status",
                    "Overall Status",
                    "Recommendations"
                ]
            ],
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Historical recommendations are generated from recorded "
            "resource measurements and configured thresholds. "
            "They do not represent actions that were automatically executed."
        )

    else:

        st.info("No valid resource recommendation history available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.22 PIPELINE RESOURCE HEALTH EXECUTIVE SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Executive Summary")

if resource_file.exists() and not resource_data.empty:

    executive_data = resource_data.copy()

    executive_data["timestamp"] = pd.to_datetime(
        executive_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        executive_data[column] = pd.to_numeric(
            executive_data[column],
            errors="coerce"
        )

    executive_data = executive_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not executive_data.empty:

        latest = executive_data.iloc[-1]

        # Latest resource measurements

        cpu = latest["cpu_percent"]
        memory = latest["memory_percent"]
        runner_memory = latest["process_memory_mb"]

        # Calculate current resource health

        def executive_health(value, warning_limit, critical_limit):

            if value >= critical_limit:
                return "Critical"

            elif value >= warning_limit:
                return "Warning"

            return "Healthy"

        cpu_status = executive_health(cpu, 60, 80)

        memory_status = executive_health(
            memory, 80, 90
        )

        runner_status = executive_health(
            runner_memory, 400, 500
        )

        statuses = [
            cpu_status,
            memory_status,
            runner_status
        ]

        if "Critical" in statuses:
            overall_status = "Critical"

        elif "Warning" in statuses:
            overall_status = "Warning"

        else:
            overall_status = "Healthy"

        # Executive overview

        st.subheader("Executive Resource Overview")

        if overall_status == "Critical":
            st.error(
                "Resource health requires immediate review."
            )

        elif overall_status == "Warning":
            st.warning(
                "Some resource measurements require monitoring."
            )

        else:
            st.success(
                "All monitored resources are within healthy ranges."
            )

        # Key performance indicators

        exec_col1, exec_col2, exec_col3, exec_col4 = st.columns(4)

        exec_col1.metric(
            "Total Measurements",
            len(executive_data)
        )

        exec_col2.metric(
            "Current CPU Usage",
            f"{cpu:.2f}%"
        )

        exec_col3.metric(
            "Current System Memory",
            f"{memory:.2f}%"
        )

        exec_col4.metric(
            "Current Runner Memory",
            f"{runner_memory:.2f} MB"
        )

        # Resource health summary

        st.subheader("Executive Health Summary")

        executive_summary = pd.DataFrame({
            "Resource": [
                "CPU",
                "System Memory",
                "Runner Process Memory"
            ],
            "Current Usage": [
                f"{cpu:.2f}%",
                f"{memory:.2f}%",
                f"{runner_memory:.2f} MB"
            ],
            "Health Status": [
                cpu_status,
                memory_status,
                runner_status
            ]
        })

        st.dataframe(
            executive_summary,
            hide_index=True,
            width="stretch"
        )

        # Historical average measurements

        st.subheader("Historical Resource Overview")

        historical_col1, historical_col2, historical_col3 = st.columns(3)

        historical_col1.metric(
            "Average CPU",
            f"{executive_data['cpu_percent'].mean():.2f}%"
        )

        historical_col2.metric(
            "Average System Memory",
            f"{executive_data['memory_percent'].mean():.2f}%"
        )

        historical_col3.metric(
            "Average Runner Memory",
            f"{executive_data['process_memory_mb'].mean():.2f} MB"
        )

        # Executive recommendations

        st.subheader("Executive Action Summary")

        if overall_status == "Critical":

            st.error(
                "Priority: Review critical resource usage "
                "and investigate the affected resource."
            )

        elif overall_status == "Warning":

            st.warning(
                "Priority: Monitor resource trends and "
                "review potential optimization opportunities."
            )

        else:

            st.success(
                "Priority: Continue regular resource monitoring "
                "and maintain current operating conditions."
            )

        st.caption(
            "This executive summary uses the latest recorded "
            "measurements. CPU and system memory are system-wide "
            "metrics, while runner memory tracks the main pipeline "
            "process. Historical averages describe recorded samples."
        )

    else:

        st.info("No valid resource measurements available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.23 PIPELINE RESOURCE HEALTH REPORT GENERATION
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Report Generation")

if resource_file.exists() and not resource_data.empty:

    report_data = resource_data.copy()

    report_data["timestamp"] = pd.to_datetime(
        report_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        report_data[column] = pd.to_numeric(
            report_data[column],
            errors="coerce"
        )

    report_data = report_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not report_data.empty:

        latest = report_data.iloc[-1]

        cpu = latest["cpu_percent"]
        memory = latest["memory_percent"]
        runner_memory = latest["process_memory_mb"]

        def report_health(value, warning_limit, critical_limit):

            if value >= critical_limit:
                return "Critical"

            elif value >= warning_limit:
                return "Warning"

            return "Healthy"

        cpu_status = report_health(cpu, 60, 80)
        memory_status = report_health(memory, 80, 90)
        runner_status = report_health(runner_memory, 400, 500)

        statuses = [
            cpu_status,
            memory_status,
            runner_status
        ]

        if "Critical" in statuses:
            overall_status = "Critical"
        elif "Warning" in statuses:
            overall_status = "Warning"
        else:
            overall_status = "Healthy"

        # Build report summary

        st.subheader("Resource Health Report Overview")

        report_col1, report_col2, report_col3 = st.columns(3)

        report_col1.metric(
            "Overall Health",
            overall_status
        )

        report_col2.metric(
            "Total Measurements",
            len(report_data)
        )

        report_col3.metric(
            "Latest Measurement",
            latest["timestamp"].strftime("%d-%m-%Y %H:%M:%S")
        )

        # Create report content

        report_lines = [
            "FRESHFLOW AI - PIPELINE RESOURCE HEALTH REPORT",
            "=" * 55,
            "",
            f"Report Generated: {pd.Timestamp.now()}",
            f"Total Measurements: {len(report_data)}",
            f"First Measurement: {report_data['timestamp'].iloc[0]}",
            f"Latest Measurement: {latest['timestamp']}",
            "",
            "OVERALL RESOURCE HEALTH",
            "-" * 30,
            f"Overall Status: {overall_status}",
            "",
            "LATEST RESOURCE MEASUREMENTS",
            "-" * 30,
            f"CPU Usage: {cpu:.2f}% - {cpu_status}",
            f"System Memory: {memory:.2f}% - {memory_status}",
            f"Runner Process Memory: {runner_memory:.2f} MB - {runner_status}",
            "",
            "HISTORICAL RESOURCE AVERAGES",
            "-" * 30,
            f"Average CPU: {report_data['cpu_percent'].mean():.2f}%",
            f"Average System Memory: {report_data['memory_percent'].mean():.2f}%",
            f"Average Runner Memory: {report_data['process_memory_mb'].mean():.2f} MB",
            "",
            "HEALTH THRESHOLDS",
            "-" * 30,
            "CPU: Warning at 60%, Critical at 80%",
            "System Memory: Warning at 80%, Critical at 90%",
            "Runner Memory: Warning at 400 MB, Critical at 500 MB",
            "",
            "RESOURCE RECOMMENDATIONS",
            "-" * 30
        ]

        if cpu_status == "Critical":
            report_lines.append("CPU: Review CPU-intensive processing.")
        elif cpu_status == "Warning":
            report_lines.append("CPU: Monitor CPU usage.")
        else:
            report_lines.append("CPU: Usage is within the healthy range.")

        if memory_status == "Critical":
            report_lines.append("System Memory: Review memory-intensive applications.")
        elif memory_status == "Warning":
            report_lines.append("System Memory: Monitor available system memory.")
        else:
            report_lines.append("System Memory: Usage is within the healthy range.")

        if runner_status == "Critical":
            report_lines.append("Runner Memory: Investigate runner memory consumption.")
        elif runner_status == "Warning":
            report_lines.append("Runner Memory: Monitor runner memory usage.")
        else:
            report_lines.append("Runner Memory: Usage is within the healthy range.")

        report_lines.extend([
            "",
            "NOTE",
            "-" * 30,
            "CPU and system memory are system-wide measurements.",
            "Runner memory measures the main pipeline process.",
            "This report is based on recorded resource measurements.",
            ""
        ])

        resource_report = "\n".join(report_lines)

        # Display report

        st.subheader("Generated Resource Health Report")

        st.text_area(
            "Report Preview",
            resource_report,
            height=450
        )

        # Download report

        st.download_button(
            label="Download Resource Health Report",
            data=resource_report,
            file_name="freshflow_resource_health_report.txt",
            mime="text/plain"
        )

    else:

        st.info("No valid resource measurements available for report generation.")

else:

    st.info("Resource monitoring data is not available.")
# --------------------------------------------------
# 11.24 PIPELINE RESOURCE HEALTH REPORT HISTORY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Report History")

if resource_file.exists() and not resource_data.empty:

    report_history = resource_data.copy()

    report_history["timestamp"] = pd.to_datetime(
        report_history["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        report_history[column] = pd.to_numeric(
            report_history[column],
            errors="coerce"
        )

    report_history = report_history.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not report_history.empty:

        # Classify historical resource health

        def classify_report_health(value, warning, critical):

            if value >= critical:
                return "Critical"

            elif value >= warning:
                return "Warning"

            return "Healthy"

        report_history["CPU Status"] = report_history[
            "cpu_percent"
        ].apply(
            lambda value: classify_report_health(value, 60, 80)
        )

        report_history["Memory Status"] = report_history[
            "memory_percent"
        ].apply(
            lambda value: classify_report_health(value, 80, 90)
        )

        report_history["Runner Memory Status"] = report_history[
            "process_memory_mb"
        ].apply(
            lambda value: classify_report_health(value, 400, 500)
        )

        # Overall health status

        def get_report_overall_status(row):

            statuses = [
                row["CPU Status"],
                row["Memory Status"],
                row["Runner Memory Status"]
            ]

            if "Critical" in statuses:
                return "Critical"

            elif "Warning" in statuses:
                return "Warning"

            return "Healthy"

        report_history["Overall Status"] = report_history.apply(
            get_report_overall_status,
            axis=1
        )

        # Historical report metrics

        st.subheader("Report History Overview")

        history_col1, history_col2, history_col3 = st.columns(3)

        history_col1.metric(
            "Total Recorded Measurements",
            len(report_history)
        )

        history_col2.metric(
            "Critical Measurements",
            int(
                (report_history["Overall Status"] == "Critical").sum()
            )
        )

        history_col3.metric(
            "Healthy Measurements",
            int(
                (report_history["Overall Status"] == "Healthy").sum()
            )
        )

        # Historical health status trend

        st.subheader("Historical Overall Resource Health")

        status_trend = report_history[
            "Overall Status"
        ].value_counts()

        st.bar_chart(status_trend)

        # Historical resource measurements

        st.subheader("Historical Resource Measurement Trends")

        st.line_chart(
            report_history.set_index("timestamp")[
                ["cpu_percent", "memory_percent"]
            ]
        )

        st.line_chart(
            report_history.set_index("timestamp")[
                "process_memory_mb"
            ]
        )

        # Report history table

        st.subheader("Resource Health Report History Table")

        report_history_table = report_history[
            [
                "timestamp",
                "cpu_percent",
                "memory_percent",
                "process_memory_mb",
                "CPU Status",
                "Memory Status",
                "Runner Memory Status",
                "Overall Status"
            ]
        ].copy()

        st.dataframe(
            report_history_table.round(2),
            hide_index=True,
            width="stretch"
        )

        # Download historical report

        history_csv = report_history_table.to_csv(
            index=False
        )

        st.download_button(
            label="Download Resource Health Report History",
            data=history_csv,
            file_name="freshflow_resource_health_report_history.csv",
            mime="text/csv"
        )

        st.caption(
            "This history is calculated from recorded resource "
            "measurements. It is not a history of previously generated "
            "report files."
        )

    else:

        st.info("No valid resource report history available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.25 PIPELINE RESOURCE HEALTH REPORT ANALYTICS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Report Analytics")

if resource_file.exists() and not resource_data.empty:

    analytics_data = resource_data.copy()

    analytics_data["timestamp"] = pd.to_datetime(
        analytics_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        analytics_data[column] = pd.to_numeric(
            analytics_data[column],
            errors="coerce"
        )

    analytics_data = analytics_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not analytics_data.empty:

        st.subheader("Resource Health Analytics Overview")

        analytics_col1, analytics_col2, analytics_col3 = st.columns(3)

        analytics_col1.metric(
            "Average CPU Usage",
            f"{analytics_data['cpu_percent'].mean():.2f}%"
        )

        analytics_col2.metric(
            "Average System Memory Usage",
            f"{analytics_data['memory_percent'].mean():.2f}%"
        )

        analytics_col3.metric(
            "Average Runner Memory",
            f"{analytics_data['process_memory_mb'].mean():.2f} MB"
        )

        st.subheader("Resource Usage Statistics")

        analytics_summary = analytics_data[
            [
                "cpu_percent",
                "memory_percent",
                "process_memory_mb"
            ]
        ].agg(["mean", "min", "max", "median", "std"]).round(2)

        st.dataframe(
            analytics_summary,
            width="stretch"
        )

        st.subheader("Resource Usage Distribution")

        distribution_col1, distribution_col2 = st.columns(2)

        with distribution_col1:

            st.write("CPU Usage Distribution")

            st.bar_chart(
                analytics_data["cpu_percent"].value_counts(
                    bins=10
                ).sort_index()
            )

        with distribution_col2:

            st.write("System Memory Distribution")

            st.bar_chart(
                analytics_data["memory_percent"].value_counts(
                    bins=10
                ).sort_index()
            )

        st.subheader("Resource Usage Correlation")

        correlation_data = analytics_data[
            [
                "cpu_percent",
                "memory_percent",
                "process_memory_mb"
            ]
        ].corr().round(3)

        st.dataframe(
            correlation_data,
            width="stretch"
        )

        st.caption(
            "Analytics are calculated from recorded resource measurements. "
            "CPU and system memory are system-wide measurements, while "
            "runner memory represents the pipeline runner process."
        )

    else:

        st.info("No valid resource analytics data available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.26 PIPELINE RESOURCE HEALTH ANALYTICS INSIGHTS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Insights")

if resource_file.exists() and not resource_data.empty:

    insights_data = resource_data.copy()

    insights_data["timestamp"] = pd.to_datetime(
        insights_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        insights_data[column] = pd.to_numeric(
            insights_data[column],
            errors="coerce"
        )

    insights_data = insights_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not insights_data.empty:

        # Calculate average resource usage

        avg_cpu = insights_data["cpu_percent"].mean()
        avg_memory = insights_data["memory_percent"].mean()
        avg_runner_memory = insights_data["process_memory_mb"].mean()

        # Identify peak resource usage

        peak_cpu = insights_data["cpu_percent"].max()
        peak_memory = insights_data["memory_percent"].max()
        peak_runner_memory = insights_data["process_memory_mb"].max()

        # Identify lowest resource usage

        lowest_cpu = insights_data["cpu_percent"].min()
        lowest_memory = insights_data["memory_percent"].min()
        lowest_runner_memory = insights_data["process_memory_mb"].min()

        st.subheader("Key Resource Health Insights")

        insight_col1, insight_col2, insight_col3 = st.columns(3)

        insight_col1.metric(
            "Peak CPU Usage",
            f"{peak_cpu:.2f}%"
        )

        insight_col2.metric(
            "Peak System Memory",
            f"{peak_memory:.2f}%"
        )

        insight_col3.metric(
            "Peak Runner Memory",
            f"{peak_runner_memory:.2f} MB"
        )

        st.subheader("Resource Usage Interpretation")

        if avg_cpu >= 80:
            st.warning("Average CPU usage is high. Review CPU-intensive pipeline operations.")
        elif avg_cpu >= 60:
            st.info("Average CPU usage is elevated. Continue monitoring CPU consumption.")
        else:
            st.success("Average CPU usage is within the configured healthy range.")

        if avg_memory >= 90:
            st.warning("Average system memory usage is critical. Review overall system memory availability.")
        elif avg_memory >= 80:
            st.warning("Average system memory usage is elevated. Monitor memory availability.")
        else:
            st.success("Average system memory usage is within the configured healthy range.")

        if avg_runner_memory >= 500:
            st.warning("Average pipeline runner memory usage is high.")
        elif avg_runner_memory >= 400:
            st.info("Average pipeline runner memory usage is elevated.")
        else:
            st.success("Average pipeline runner memory usage is within the configured healthy range.")

        st.subheader("Resource Usage Range Analysis")

        range_data = pd.DataFrame({
            "Resource": [
                "CPU Usage",
                "System Memory Usage",
                "Runner Memory"
            ],
            "Average": [
                avg_cpu,
                avg_memory,
                avg_runner_memory
            ],
            "Minimum": [
                lowest_cpu,
                lowest_memory,
                lowest_runner_memory
            ],
            "Maximum": [
                peak_cpu,
                peak_memory,
                peak_runner_memory
            ]
        })

        st.dataframe(
            range_data.round(2),
            hide_index=True,
            width="stretch"
        )

        st.subheader("Automated Resource Health Recommendations")

        recommendations = []

        if peak_cpu >= 80:
            recommendations.append(
                "Investigate high CPU usage during pipeline execution."
            )

        if peak_memory >= 90:
            recommendations.append(
                "Review system memory availability and competing processes."
            )

        if peak_runner_memory >= 500:
            recommendations.append(
                "Investigate pipeline runner memory consumption."
            )

        if not recommendations:
            recommendations.append(
                "No critical resource peaks detected in the recorded measurements. Continue routine monitoring."
            )

        for recommendation in recommendations:
            st.write(f"- {recommendation}")

        st.caption(
            "Insights are based on recorded measurements and configured "
            "thresholds. System CPU and memory are not pipeline-process-only metrics."
        )

    else:
        st.info("No valid resource health insights available.")

else:
    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.27 PIPELINE RESOURCE HEALTH ANALYTICS SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Summary")

if resource_file.exists() and not resource_data.empty:

    summary_data = resource_data.copy()

    summary_data["timestamp"] = pd.to_datetime(
        summary_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        summary_data[column] = pd.to_numeric(
            summary_data[column],
            errors="coerce"
        )

    summary_data = summary_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not summary_data.empty:

        # Calculate summary metrics

        total_measurements = len(summary_data)

        avg_cpu = summary_data["cpu_percent"].mean()
        avg_memory = summary_data["memory_percent"].mean()
        avg_runner_memory = summary_data["process_memory_mb"].mean()

        peak_cpu = summary_data["cpu_percent"].max()
        peak_memory = summary_data["memory_percent"].max()
        peak_runner_memory = summary_data["process_memory_mb"].max()

        st.subheader("Overall Analytics Summary")

        summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)

        summary_col1.metric(
            "Total Measurements",
            total_measurements
        )

        summary_col2.metric(
            "Average CPU Usage",
            f"{avg_cpu:.2f}%"
        )

        summary_col3.metric(
            "Average System Memory",
            f"{avg_memory:.2f}%"
        )

        summary_col4.metric(
            "Average Runner Memory",
            f"{avg_runner_memory:.2f} MB"
        )

        st.subheader("Resource Health Summary Table")

        resource_summary_table = pd.DataFrame({
            "Metric": [
                "CPU Usage",
                "System Memory Usage",
                "Runner Memory"
            ],
            "Average": [
                avg_cpu,
                avg_memory,
                avg_runner_memory
            ],
            "Peak": [
                peak_cpu,
                peak_memory,
                peak_runner_memory
            ],
            "Measurements": [
                total_measurements,
                total_measurements,
                total_measurements
            ]
        })

        st.dataframe(
            resource_summary_table.round(2),
            hide_index=True,
            width="stretch"
        )

        st.subheader("Overall Resource Health Assessment")

        if avg_cpu >= 80 or avg_memory >= 90 or avg_runner_memory >= 500:
            st.error(
                "Overall resource health requires attention. "
                "One or more average resource measurements exceed critical thresholds."
            )

        elif avg_cpu >= 60 or avg_memory >= 80 or avg_runner_memory >= 400:
            st.warning(
                "Overall resource health is under observation. "
                "One or more average resource measurements exceed warning thresholds."
            )

        else:
            st.success(
                "Overall resource health is within the configured healthy ranges."
            )

        st.subheader("Analytics Summary Report")

        summary_report = (
            f"FreshFlow AI - Resource Health Analytics Summary\n\n"
            f"Total Measurements: {total_measurements}\n"
            f"Average CPU Usage: {avg_cpu:.2f}%\n"
            f"Average System Memory Usage: {avg_memory:.2f}%\n"
            f"Average Runner Memory: {avg_runner_memory:.2f} MB\n"
            f"Peak CPU Usage: {peak_cpu:.2f}%\n"
            f"Peak System Memory Usage: {peak_memory:.2f}%\n"
            f"Peak Runner Memory: {peak_runner_memory:.2f} MB\n"
        )

        st.download_button(
            label="Download Resource Health Analytics Summary",
            data=summary_report,
            file_name="freshflow_resource_health_analytics_summary.txt",
            mime="text/plain"
        )

        st.caption(
            "This summary is calculated from recorded resource measurements. "
            "CPU and system memory are system-wide metrics; runner memory "
            "represents the pipeline runner process."
        )

    else:
        st.info("No valid resource analytics summary data available.")

else:
    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.28 PIPELINE RESOURCE HEALTH ANALYTICS TRENDS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Trends")

if resource_file.exists() and not resource_data.empty:

    trends_data = resource_data.copy()

    trends_data["timestamp"] = pd.to_datetime(
        trends_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        trends_data[column] = pd.to_numeric(
            trends_data[column],
            errors="coerce"
        )

    trends_data = trends_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not trends_data.empty:

        # Resource usage trends

        st.subheader("CPU and System Memory Trends")

        st.line_chart(
            trends_data.set_index("timestamp")[
                ["cpu_percent", "memory_percent"]
            ]
        )

        st.subheader("Pipeline Runner Memory Trend")

        st.line_chart(
            trends_data.set_index("timestamp")[
                ["process_memory_mb"]
            ]
        )

        # Calculate changes between measurements

        trends_data["CPU Change"] = trends_data[
            "cpu_percent"
        ].diff()

        trends_data["System Memory Change"] = trends_data[
            "memory_percent"
        ].diff()

        trends_data["Runner Memory Change"] = trends_data[
            "process_memory_mb"
        ].diff()

        st.subheader("Resource Usage Change Analysis")

        change_col1, change_col2, change_col3 = st.columns(3)

        change_col1.metric(
            "Latest CPU Change",
            f"{trends_data['CPU Change'].iloc[-1]:+.2f} percentage points"
        )

        change_col2.metric(
            "Latest System Memory Change",
            f"{trends_data['System Memory Change'].iloc[-1]:+.2f} percentage points"
        )

        change_col3.metric(
            "Latest Runner Memory Change",
            f"{trends_data['Runner Memory Change'].iloc[-1]:+.2f} MB"
        )

        # Trend summary

        st.subheader("Resource Trend Summary")

        trend_summary = pd.DataFrame({
            "Resource": [
                "CPU Usage",
                "System Memory Usage",
                "Runner Memory"
            ],
            "First Measurement": [
                trends_data["cpu_percent"].iloc[0],
                trends_data["memory_percent"].iloc[0],
                trends_data["process_memory_mb"].iloc[0]
            ],
            "Latest Measurement": [
                trends_data["cpu_percent"].iloc[-1],
                trends_data["memory_percent"].iloc[-1],
                trends_data["process_memory_mb"].iloc[-1]
            ],
            "Overall Change": [
                trends_data["cpu_percent"].iloc[-1] - trends_data["cpu_percent"].iloc[0],
                trends_data["memory_percent"].iloc[-1] - trends_data["memory_percent"].iloc[0],
                trends_data["process_memory_mb"].iloc[-1] - trends_data["process_memory_mb"].iloc[0]
            ]
        })

        st.dataframe(
            trend_summary.round(2),
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Changes compare the latest and previous recorded measurements. "
            "CPU and system memory are system-wide metrics; runner memory "
            "represents the pipeline runner process."
        )

    else:
        st.info("No valid resource trend data available.")

else:
    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.29 PIPELINE RESOURCE HEALTH ANALYTICS ALERTS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Alerts")

if resource_file.exists() and not resource_data.empty:

    alerts_data = resource_data.copy()

    alerts_data["timestamp"] = pd.to_datetime(
        alerts_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        alerts_data[column] = pd.to_numeric(
            alerts_data[column],
            errors="coerce"
        )

    alerts_data = alerts_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not alerts_data.empty:

        # Define resource warning and critical thresholds

        cpu_warning = 60
        cpu_critical = 80

        memory_warning = 80
        memory_critical = 90

        runner_warning = 400
        runner_critical = 500

        # Get latest measurements

        latest = alerts_data.iloc[-1]

        st.subheader("Latest Resource Health Measurements")

        alert_col1, alert_col2, alert_col3 = st.columns(3)

        alert_col1.metric(
            "Latest CPU Usage",
            f"{latest['cpu_percent']:.2f}%"
        )

        alert_col2.metric(
            "Latest System Memory",
            f"{latest['memory_percent']:.2f}%"
        )

        alert_col3.metric(
            "Latest Runner Memory",
            f"{latest['process_memory_mb']:.2f} MB"
        )

        # Evaluate resource conditions

        resource_alerts = []

        def evaluate_resource_alert(
            resource_name,
            value,
            warning,
            critical,
            unit
        ):

            if value >= critical:

                resource_alerts.append({
                    "Resource": resource_name,
                    "Value": f"{value:.2f} {unit}",
                    "Status": "Critical",
                    "Threshold": f"{critical} {unit}"
                })

            elif value >= warning:

                resource_alerts.append({
                    "Resource": resource_name,
                    "Value": f"{value:.2f} {unit}",
                    "Status": "Warning",
                    "Threshold": f"{warning} {unit}"
                })

            else:

                resource_alerts.append({
                    "Resource": resource_name,
                    "Value": f"{value:.2f} {unit}",
                    "Status": "Healthy",
                    "Threshold": f"{warning} {unit}"
                })

        evaluate_resource_alert(
            "CPU Usage",
            latest["cpu_percent"],
            cpu_warning,
            cpu_critical,
            "%"
        )

        evaluate_resource_alert(
            "System Memory Usage",
            latest["memory_percent"],
            memory_warning,
            memory_critical,
            "%"
        )

        evaluate_resource_alert(
            "Runner Memory",
            latest["process_memory_mb"],
            runner_warning,
            runner_critical,
            "MB"
        )

        alert_results = pd.DataFrame(resource_alerts)

        st.subheader("Resource Alert Status")

        st.dataframe(
            alert_results,
            hide_index=True,
            width="stretch"
        )

        # Display alert notifications

        st.subheader("Resource Health Notifications")

        critical_count = sum(
            1 for alert in resource_alerts
            if alert["Status"] == "Critical"
        )

        warning_count = sum(
            1 for alert in resource_alerts
            if alert["Status"] == "Warning"
        )

        healthy_count = sum(
            1 for alert in resource_alerts
            if alert["Status"] == "Healthy"
        )

        if critical_count > 0:

            st.error(
                f"{critical_count} critical resource condition(s) detected."
            )

        if warning_count > 0:

            st.warning(
                f"{warning_count} resource warning(s) detected."
            )

        if critical_count == 0 and warning_count == 0:

            st.success(
                "All monitored resources are within configured thresholds."
            )

        notification_summary = pd.DataFrame({
            "Alert Category": [
                "Critical",
                "Warning",
                "Healthy"
            ],
            "Count": [
                critical_count,
                warning_count,
                healthy_count
            ]
        })

        st.subheader("Alert Summary")

        st.dataframe(
            notification_summary,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Alerts evaluate the latest recorded measurement. "
            "CPU and system memory are system-wide metrics, while "
            "runner memory represents the pipeline runner process. "
            "These are dashboard alerts, not external notifications."
        )

    else:

        st.info("No valid resource alert data available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.30 PIPELINE RESOURCE HEALTH ANALYTICS MONITORING
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Monitoring")

if resource_file.exists() and not resource_data.empty:

    monitoring_data = resource_data.copy()

    monitoring_data["timestamp"] = pd.to_datetime(
        monitoring_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        monitoring_data[column] = pd.to_numeric(
            monitoring_data[column],
            errors="coerce"
        )

    monitoring_data = monitoring_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not monitoring_data.empty:

        latest = monitoring_data.iloc[-1]

        st.subheader("Monitoring Overview")

        monitor_col1, monitor_col2, monitor_col3 = st.columns(3)

        monitor_col1.metric(
            "Recorded Measurements",
            len(monitoring_data)
        )

        monitor_col2.metric(
            "Monitoring Start",
            monitoring_data["timestamp"].iloc[0].strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        )

        monitor_col3.metric(
            "Latest Measurement",
            latest["timestamp"].strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        )

        st.subheader("Latest Resource Monitoring Status")

        latest_monitoring = pd.DataFrame({
            "Resource": [
                "CPU Usage",
                "System Memory Usage",
                "Runner Memory"
            ],
            "Latest Value": [
                f"{latest['cpu_percent']:.2f}%",
                f"{latest['memory_percent']:.2f}%",
                f"{latest['process_memory_mb']:.2f} MB"
            ],
            "Status": [
                "Critical" if latest["cpu_percent"] >= 80
                else "Warning" if latest["cpu_percent"] >= 60
                else "Healthy",

                "Critical" if latest["memory_percent"] >= 90
                else "Warning" if latest["memory_percent"] >= 80
                else "Healthy",

                "Critical" if latest["process_memory_mb"] >= 500
                else "Warning" if latest["process_memory_mb"] >= 400
                else "Healthy"
            ]
        })

        st.dataframe(
            latest_monitoring,
            hide_index=True,
            width="stretch"
        )

        st.subheader("Continuous Resource Monitoring Trends")

        st.line_chart(
            monitoring_data.set_index("timestamp")[
                ["cpu_percent", "memory_percent"]
            ]
        )

        st.line_chart(
            monitoring_data.set_index("timestamp")[
                ["process_memory_mb"]
            ]
        )

        st.subheader("Monitoring Data Quality")

        monitoring_col1, monitoring_col2 = st.columns(2)

        monitoring_col1.metric(
            "Valid Measurements",
            len(monitoring_data)
        )

        monitoring_col2.metric(
            "Invalid or Missing Measurements",
            len(resource_data) - len(monitoring_data)
        )

        st.caption(
            "This dashboard monitors the recorded resource measurements "
            "when the dashboard refreshes. It does not independently "
            "collect live metrics. CPU and system memory are system-wide "
            "metrics; runner memory represents the pipeline runner process."
        )

    else:

        st.info("No valid resource monitoring measurements available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.31 PIPELINE RESOURCE HEALTH ANALYTICS DASHBOARD SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Dashboard Summary")

if resource_file.exists() and not resource_data.empty:

    dashboard_summary_data = resource_data.copy()

    dashboard_summary_data["timestamp"] = pd.to_datetime(
        dashboard_summary_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        dashboard_summary_data[column] = pd.to_numeric(
            dashboard_summary_data[column],
            errors="coerce"
        )

    dashboard_summary_data = dashboard_summary_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not dashboard_summary_data.empty:

        total_records = len(dashboard_summary_data)

        avg_cpu = dashboard_summary_data["cpu_percent"].mean()
        avg_memory = dashboard_summary_data["memory_percent"].mean()
        avg_runner = dashboard_summary_data["process_memory_mb"].mean()

        latest_record = dashboard_summary_data.iloc[-1]

        st.subheader("Dashboard Summary Overview")

        dashboard_col1, dashboard_col2, dashboard_col3, dashboard_col4 = st.columns(4)

        dashboard_col1.metric(
            "Total Measurements",
            total_records
        )

        dashboard_col2.metric(
            "Average CPU Usage",
            f"{avg_cpu:.2f}%"
        )

        dashboard_col3.metric(
            "Average System Memory",
            f"{avg_memory:.2f}%"
        )

        dashboard_col4.metric(
            "Average Runner Memory",
            f"{avg_runner:.2f} MB"
        )

        st.subheader("Latest Resource Measurements")

        latest_col1, latest_col2, latest_col3 = st.columns(3)

        latest_col1.metric(
            "Latest CPU",
            f"{latest_record['cpu_percent']:.2f}%"
        )

        latest_col2.metric(
            "Latest System Memory",
            f"{latest_record['memory_percent']:.2f}%"
        )

        latest_col3.metric(
            "Latest Runner Memory",
            f"{latest_record['process_memory_mb']:.2f} MB"
        )

        st.subheader("Resource Health Dashboard Charts")

        st.line_chart(
            dashboard_summary_data.set_index("timestamp")[
                ["cpu_percent", "memory_percent"]
            ]
        )

        st.line_chart(
            dashboard_summary_data.set_index("timestamp")[
                ["process_memory_mb"]
            ]
        )

        st.subheader("Resource Health Dashboard Summary Table")

        dashboard_summary_table = pd.DataFrame({
            "Resource": [
                "CPU Usage",
                "System Memory Usage",
                "Runner Memory"
            ],
            "Average": [
                avg_cpu,
                avg_memory,
                avg_runner
            ],
            "Latest": [
                latest_record["cpu_percent"],
                latest_record["memory_percent"],
                latest_record["process_memory_mb"]
            ],
            "Peak": [
                dashboard_summary_data["cpu_percent"].max(),
                dashboard_summary_data["memory_percent"].max(),
                dashboard_summary_data["process_memory_mb"].max()
            ]
        })

        st.dataframe(
            dashboard_summary_table.round(2),
            hide_index=True,
            width="stretch"
        )

        st.subheader("Dashboard Health Assessment")

        if (
            avg_cpu >= 80
            or avg_memory >= 90
            or avg_runner >= 500
        ):
            st.error(
                "Resource health requires attention. "
                "At least one average measurement is at a critical level."
            )

        elif (
            avg_cpu >= 60
            or avg_memory >= 80
            or avg_runner >= 400
        ):
            st.warning(
                "Resource health requires monitoring. "
                "At least one average measurement is at a warning level."
            )

        else:
            st.success(
                "Average resource measurements are within configured healthy ranges."
            )

        st.caption(
            "This dashboard summary uses recorded resource measurements. "
            "CPU and system memory are system-wide metrics; runner memory "
            "represents the pipeline runner process."
        )

    else:

        st.info("No valid dashboard summary measurements available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.32 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export")

if resource_file.exists() and not resource_data.empty:

    export_data = resource_data.copy()

    export_data["timestamp"] = pd.to_datetime(
        export_data["timestamp"],
        errors="coerce"
    )

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        export_data[column] = pd.to_numeric(
            export_data[column],
            errors="coerce"
        )

    export_data = export_data.dropna(
        subset=[
            "timestamp",
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    ).sort_values("timestamp")

    if not export_data.empty:

        st.subheader("Export Overview")

        st.metric(
            "Available Records for Export",
            len(export_data)
        )

        # Prepare detailed resource analytics

        export_data["CPU Status"] = export_data[
            "cpu_percent"
        ].apply(
            lambda value: (
                "Critical" if value >= 80
                else "Warning" if value >= 60
                else "Healthy"
            )
        )

        export_data["System Memory Status"] = export_data[
            "memory_percent"
        ].apply(
            lambda value: (
                "Critical" if value >= 90
                else "Warning" if value >= 80
                else "Healthy"
            )
        )

        export_data["Runner Memory Status"] = export_data[
            "process_memory_mb"
        ].apply(
            lambda value: (
                "Critical" if value >= 500
                else "Warning" if value >= 400
                else "Healthy"
            )
        )

        st.subheader("Export Preview")

        st.dataframe(
            export_data,
            hide_index=True,
            width="stretch"
        )

        # CSV export

        csv_export = export_data.to_csv(index=False)

        st.download_button(
            label="Download Complete Resource Analytics CSV",
            data=csv_export,
            file_name="freshflow_resource_health_analytics.csv",
            mime="text/csv"
        )

        # Summary export

        export_summary = export_data[
            [
                "cpu_percent",
                "memory_percent",
                "process_memory_mb"
            ]
        ].agg(
            ["mean", "min", "max", "median", "std"]
        ).round(2)

        summary_csv = export_summary.to_csv()

        st.download_button(
            label="Download Resource Analytics Summary CSV",
            data=summary_csv,
            file_name="freshflow_resource_analytics_summary.csv",
            mime="text/csv"
        )

        # Text report export

        export_report = (
            "FRESHFLOW AI - RESOURCE HEALTH ANALYTICS REPORT\n\n"
            f"Total Measurements: {len(export_data)}\n"
            f"Average CPU Usage: {export_data['cpu_percent'].mean():.2f}%\n"
            f"Average System Memory: {export_data['memory_percent'].mean():.2f}%\n"
            f"Average Runner Memory: {export_data['process_memory_mb'].mean():.2f} MB\n"
            f"Peak CPU Usage: {export_data['cpu_percent'].max():.2f}%\n"
            f"Peak System Memory: {export_data['memory_percent'].max():.2f}%\n"
            f"Peak Runner Memory: {export_data['process_memory_mb'].max():.2f} MB\n"
        )

        st.download_button(
            label="Download Resource Health Text Report",
            data=export_report,
            file_name="freshflow_resource_health_report.txt",
            mime="text/plain"
        )

        st.caption(
            "Exports contain recorded resource measurements and calculated "
            "health classifications. CPU and system memory are system-wide "
            "metrics; runner memory represents the pipeline runner process."
        )

    else:

        st.info("No valid resource analytics records available for export.")

else:

    st.info("Resource monitoring data is not available for export.")
    # --------------------------------------------------
# 11.33 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export History")

resource_export_history_file = (
    Path("data/pipeline_history/resource_export_history.csv")
)

if resource_file.exists() and not resource_data.empty:

    history_data = resource_data.copy()

    for column in [
        "cpu_percent",
        "memory_percent",
        "process_memory_mb"
    ]:
        history_data[column] = pd.to_numeric(
            history_data[column],
            errors="coerce"
        )

    history_data = history_data.dropna(
        subset=[
            "cpu_percent",
            "memory_percent",
            "process_memory_mb"
        ]
    )

    if not history_data.empty:

        history_record = {
            "export_timestamp": pd.Timestamp.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "total_records": len(history_data),
            "average_cpu_percent": round(
                history_data["cpu_percent"].mean(), 2
            ),
            "average_system_memory_percent": round(
                history_data["memory_percent"].mean(), 2
            ),
            "average_runner_memory_mb": round(
                history_data["process_memory_mb"].mean(), 2
            )
        }

        st.subheader("Record Export History")

        st.write(
            "Save a summary of the current resource analytics "
            "export to the export history."
        )

        if st.button("Save Current Export to History"):

            resource_export_history_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            new_history = pd.DataFrame([history_record])

            if resource_export_history_file.exists():

                previous_history = pd.read_csv(
                    resource_export_history_file
                )

                updated_history = pd.concat(
                    [previous_history, new_history],
                    ignore_index=True
                )

            else:

                updated_history = new_history

            updated_history.to_csv(
                resource_export_history_file,
                index=False
            )

            st.success("Export history record saved successfully.")

        st.subheader("Export History Records")

        if resource_export_history_file.exists():

            export_history = pd.read_csv(
                resource_export_history_file
            )

            st.metric(
                "Total Saved Export Records",
                len(export_history)
            )

            st.dataframe(
                export_history,
                hide_index=True,
                width="stretch"
            )

        else:

            st.info(
                "No export history records saved yet. "
                "Click the button above to create the first record."
            )

    else:

        st.info("No valid resource measurements are available.")

else:

    st.info("Resource monitoring data is not available.")
    # --------------------------------------------------
# 11.34 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY TRENDS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export History Trends")

if resource_export_history_file.exists():

    trend_history = pd.read_csv(
        resource_export_history_file
    )

    if not trend_history.empty:

        trend_history["export_timestamp"] = pd.to_datetime(
            trend_history["export_timestamp"],
            errors="coerce"
        )

        trend_history = trend_history.dropna(
            subset=["export_timestamp"]
        ).sort_values("export_timestamp")

        st.subheader("Export History Trend Overview")

        st.metric(
            "Total Historical Exports",
            len(trend_history)
        )

        st.metric(
            "Latest Export Date",
            trend_history["export_timestamp"].max().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )

        st.subheader("Resource Analytics Export Trends")

        st.line_chart(
            trend_history.set_index("export_timestamp")[
                [
                    "average_cpu_percent",
                    "average_system_memory_percent"
                ]
            ],
            width="stretch"
        )

        st.subheader("Runner Memory Export Trend")

        st.line_chart(
            trend_history.set_index("export_timestamp")[
                ["average_runner_memory_mb"]
            ],
            width="stretch"
        )

        st.subheader("Export Record Count Trend")

        st.line_chart(
            trend_history.set_index("export_timestamp")[
                ["total_records"]
            ],
            width="stretch"
        )

        st.subheader("Historical Export Trend Table")

        st.dataframe(
            trend_history,
            hide_index=True,
            width="stretch"
        )

    else:

        st.info("No export history records available for trend analysis.")

else:

    st.info("Save at least one export history record to view trends.")
    # --------------------------------------------------
# 11.35 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY SUMMARY
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export History Summary")

if resource_export_history_file.exists():

    summary_history = pd.read_csv(
        resource_export_history_file
    )

    if not summary_history.empty:

        st.subheader("Export History Summary Metrics")

        summary_col1, summary_col2 = st.columns(2)

        summary_col1.metric(
            "Total Exports",
            len(summary_history)
        )

        summary_col2.metric(
            "Total Measurement Records",
            int(summary_history["total_records"].sum())
        )

        summary_col3, summary_col4 = st.columns(2)

        summary_col3.metric(
            "Average CPU Usage Across Exports",
            f"{summary_history['average_cpu_percent'].mean():.2f}%"
        )

        summary_col4.metric(
            "Average System Memory Across Exports",
            f"{summary_history['average_system_memory_percent'].mean():.2f}%"
        )

        summary_col5, summary_col6 = st.columns(2)

        summary_col5.metric(
            "Average Runner Memory Across Exports",
            f"{summary_history['average_runner_memory_mb'].mean():.2f} MB"
        )

        summary_col6.metric(
            "Highest Measurement Count",
            int(summary_history["total_records"].max())
        )

        st.subheader("Export History Summary Statistics")

        numeric_summary = summary_history[
            [
                "total_records",
                "average_cpu_percent",
                "average_system_memory_percent",
                "average_runner_memory_mb"
            ]
        ].agg(
            ["mean", "min", "max", "median"]
        ).round(2)

        st.dataframe(
            numeric_summary,
            width="stretch"
        )

        st.caption(
            "Summary metrics describe saved export records. "
            "CPU and system memory are system-wide measurements, "
            "while runner memory refers to the pipeline runner process."
        )

    else:

        st.info("No export history records available for summary.")

else:

    st.info("Save an export history record to generate the summary.")
    # --------------------------------------------------
# 11.36 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY ALERTS
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export History Alerts")

if resource_export_history_file.exists():

    alert_history = pd.read_csv(
        resource_export_history_file
    )

    if not alert_history.empty:

        st.subheader("Export History Alert Monitoring")

        alert_history["average_cpu_percent"] = pd.to_numeric(
            alert_history["average_cpu_percent"],
            errors="coerce"
        )

        alert_history["average_system_memory_percent"] = pd.to_numeric(
            alert_history["average_system_memory_percent"],
            errors="coerce"
        )

        alert_history["average_runner_memory_mb"] = pd.to_numeric(
            alert_history["average_runner_memory_mb"],
            errors="coerce"
        )

        alert_history = alert_history.dropna(
            subset=[
                "average_cpu_percent",
                "average_system_memory_percent",
                "average_runner_memory_mb"
            ]
        )

        if not alert_history.empty:

            latest_export = alert_history.iloc[-1]

            cpu_value = latest_export["average_cpu_percent"]
            memory_value = latest_export["average_system_memory_percent"]
            runner_memory_value = latest_export["average_runner_memory_mb"]

            alerts = []

            if cpu_value >= 80:
                alerts.append(
                    ("Critical", "Average CPU usage is at or above 80%.")
                )
            elif cpu_value >= 60:
                alerts.append(
                    ("Warning", "Average CPU usage is at or above 60%.")
                )

            if memory_value >= 90:
                alerts.append(
                    ("Critical", "Average system memory usage is at or above 90%.")
                )
            elif memory_value >= 80:
                alerts.append(
                    ("Warning", "Average system memory usage is at or above 80%.")
                )

            if runner_memory_value >= 500:
                alerts.append(
                    ("Critical", "Average runner memory is at or above 500 MB.")
                )
            elif runner_memory_value >= 400:
                alerts.append(
                    ("Warning", "Average runner memory is at or above 400 MB.")
                )

            st.metric(
                "Latest Export Records Checked",
                len(alert_history)
            )

            if alerts:

                st.warning(
                    f"{len(alerts)} resource health alert(s) detected "
                    "in the latest saved export."
                )

                for severity, message in alerts:

                    if severity == "Critical":
                        st.error(f"{severity}: {message}")
                    else:
                        st.warning(f"{severity}: {message}")

            else:

                st.success(
                    "No resource health alerts detected in the latest saved export."
                )

            st.subheader("Latest Export Resource Values")

            alert_col1, alert_col2, alert_col3 = st.columns(3)

            alert_col1.metric(
                "Average CPU",
                f"{cpu_value:.2f}%"
            )

            alert_col2.metric(
                "Average System Memory",
                f"{memory_value:.2f}%"
            )

            alert_col3.metric(
                "Average Runner Memory",
                f"{runner_memory_value:.2f} MB"
            )

            st.caption(
                "These are dashboard threshold alerts based on the latest "
                "saved export record. They do not send external notifications. "
                "System memory is system-wide; runner memory represents "
                "the pipeline runner process."
            )

        else:

            st.info("No valid resource export measurements available for alerts.")

    else:

        st.info("No export history records available for alert monitoring.")

else:

    st.info("Save an export history record to enable alert monitoring.")
    # --------------------------------------------------
# 11.37 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY MONITORING
# --------------------------------------------------

st.divider()

st.header("Pipeline Resource Health Analytics Export History Monitoring")

if resource_export_history_file.exists():

    monitoring_history = pd.read_csv(
        resource_export_history_file
    )

    if not monitoring_history.empty:

        monitoring_history["export_timestamp"] = pd.to_datetime(
            monitoring_history["export_timestamp"],
            errors="coerce"
        )

        monitoring_history = monitoring_history.dropna(
            subset=["export_timestamp"]
        ).sort_values("export_timestamp")

        monitoring_col1, monitoring_col2, monitoring_col3 = st.columns(3)

        monitoring_col1.metric(
            "Total Export Events",
            len(monitoring_history)
        )

        monitoring_col2.metric(
            "First Recorded Export",
            monitoring_history["export_timestamp"].min().strftime(
                "%Y-%m-%d"
            )
        )

        monitoring_col3.metric(
            "Most Recent Export",
            monitoring_history["export_timestamp"].max().strftime(
                "%Y-%m-%d"
            )
        )

        st.subheader("Export History Activity Monitoring")

        monitoring_history["export_date"] = (
            monitoring_history["export_timestamp"].dt.date
        )

        daily_exports = (
            monitoring_history.groupby("export_date")
            .size()
            .reset_index(name="export_count")
        )

        st.bar_chart(
            daily_exports.set_index("export_date"),
            width="stretch"
        )

        st.subheader("Latest Export Monitoring Details")

        latest_monitoring = monitoring_history.iloc[-1]

        st.write(
            "Latest export timestamp:",
            latest_monitoring["export_timestamp"].strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )

        st.write(
            "Measurement records in latest export:",
            int(latest_monitoring["total_records"])
        )

        st.write(
            "Average CPU usage:",
            f"{latest_monitoring['average_cpu_percent']:.2f}%"
        )

        st.write(
            "Average system memory usage:",
            f"{latest_monitoring['average_system_memory_percent']:.2f}%"
        )

        st.write(
            "Average runner memory:",
            f"{latest_monitoring['average_runner_memory_mb']:.2f} MB"
        )

        st.subheader("Complete Export Monitoring History")

        st.dataframe(
            monitoring_history.drop(columns=["export_date"]),
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "This section monitors saved export events and their recorded "
            "resource summaries. It does not independently collect live "
            "resource measurements."
        )

    else:

        st.info("No export history events available for monitoring.")

else:

    st.info("Save an export history record to enable monitoring.")
    # --------------------------------------------------
# 11.38 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY EXECUTIVE SUMMARY
# --------------------------------------------------

st.divider()

st.header(
    "Pipeline Resource Health Analytics Export History Executive Summary"
)

if resource_export_history_file.exists():

    executive_history = pd.read_csv(
        resource_export_history_file
    )

    if not executive_history.empty:

        executive_history["export_timestamp"] = pd.to_datetime(
            executive_history["export_timestamp"],
            errors="coerce"
        )

        executive_history = executive_history.dropna(
            subset=["export_timestamp"]
        ).sort_values("export_timestamp")

        executive_history["average_cpu_percent"] = pd.to_numeric(
            executive_history["average_cpu_percent"],
            errors="coerce"
        )

        executive_history["average_system_memory_percent"] = pd.to_numeric(
            executive_history["average_system_memory_percent"],
            errors="coerce"
        )

        executive_history["average_runner_memory_mb"] = pd.to_numeric(
            executive_history["average_runner_memory_mb"],
            errors="coerce"
        )

        executive_history = executive_history.dropna(
            subset=[
                "average_cpu_percent",
                "average_system_memory_percent",
                "average_runner_memory_mb"
            ]
        )

        if not executive_history.empty:

            latest_executive = executive_history.iloc[-1]

            st.subheader("Executive Overview")

            st.write(
                "This summary provides a high-level overview of saved "
                "pipeline resource analytics export records."
            )

            executive_col1, executive_col2, executive_col3 = st.columns(3)

            executive_col1.metric(
                "Total Export Events",
                len(executive_history)
            )

            executive_col2.metric(
                "Total Measurement Records",
                int(executive_history["total_records"].sum())
            )

            executive_col3.metric(
                "Latest Export Date",
                latest_executive["export_timestamp"].strftime(
                    "%Y-%m-%d"
                )
            )

            st.subheader("Latest Resource Performance")

            performance_col1, performance_col2, performance_col3 = (
                st.columns(3)
            )

            performance_col1.metric(
                "Average CPU Usage",
                f"{latest_executive['average_cpu_percent']:.2f}%"
            )

            performance_col2.metric(
                "Average System Memory",
                f"{latest_executive['average_system_memory_percent']:.2f}%"
            )

            performance_col3.metric(
                "Average Runner Memory",
                f"{latest_executive['average_runner_memory_mb']:.2f} MB"
            )

            st.subheader("Historical Resource Overview")

            st.write(
                "Highest recorded average CPU usage:",
                f"{executive_history['average_cpu_percent'].max():.2f}%"
            )

            st.write(
                "Highest recorded average system memory usage:",
                f"{executive_history['average_system_memory_percent'].max():.2f}%"
            )

            st.write(
                "Highest recorded average runner memory:",
                f"{executive_history['average_runner_memory_mb'].max():.2f} MB"
            )

            st.subheader("Executive Summary Table")

            executive_summary_table = executive_history[
                [
                    "export_timestamp",
                    "total_records",
                    "average_cpu_percent",
                    "average_system_memory_percent",
                    "average_runner_memory_mb"
                ]
            ]

            st.dataframe(
                executive_summary_table,
                hide_index=True,
                width="stretch"
            )

            st.caption(
                "This executive summary uses saved export history records. "
                "CPU and system memory are system-wide measurements; "
                "runner memory represents the pipeline runner process."
            )

        else:

            st.info(
                "No valid resource export history measurements available."
            )

    else:

        st.info("No export history records available for the executive summary.")

else:

    st.info("Save an export history record to generate the executive summary.")
    # --------------------------------------------------
# 11.39 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY REPORT GENERATION
# --------------------------------------------------

st.divider()

st.header(
    "Pipeline Resource Health Analytics Export History Report Generation"
)

if resource_export_history_file.exists():

    report_history = pd.read_csv(
        resource_export_history_file
    )

    if not report_history.empty:

        report_history["export_timestamp"] = pd.to_datetime(
            report_history["export_timestamp"],
            errors="coerce"
        )

        report_history = report_history.dropna(
            subset=["export_timestamp"]
        ).sort_values("export_timestamp")

        for column in [
                       
            "total_records",
            "average_cpu_percent",
            "average_system_memory_percent",
            "average_runner_memory_mb"
        ]:
            report_history[column] = pd.to_numeric(
                report_history[column],
                errors="coerce"
            )

        report_history = report_history.dropna(
            subset=[
                "total_records",
                "average_cpu_percent",
                "average_system_memory_percent",
                "average_runner_memory_mb"
            ]
        )

        if not report_history.empty:

            st.subheader("Report Generation Overview")

            st.metric(
                "Available Export History Records",
                len(report_history)
            )

            latest_report = report_history.iloc[-1]

            report_text = (
                "FRESHFLOW AI\n"
                "RESOURCE HEALTH ANALYTICS EXPORT HISTORY REPORT\n"
                "================================================\n\n"
                f"Report Generated: {pd.Timestamp.now()}\n"
                f"Total Export Events: {len(report_history)}\n"
                f"Total Measurement Records: "
                f"{int(report_history['total_records'].sum())}\n\n"
                "LATEST EXPORT DETAILS\n"
                "---------------------\n"
                f"Export Timestamp: {latest_report['export_timestamp']}\n"
                f"Measurement Records: {int(latest_report['total_records'])}\n"
                f"Average CPU Usage: "
                f"{latest_report['average_cpu_percent']:.2f}%\n"
                f"Average System Memory: "
                f"{latest_report['average_system_memory_percent']:.2f}%\n"
                f"Average Runner Memory: "
                f"{latest_report['average_runner_memory_mb']:.2f} MB\n\n"
                "HISTORICAL RESOURCE SUMMARY\n"
                "---------------------------\n"
                f"Highest Average CPU: "
                f"{report_history['average_cpu_percent'].max():.2f}%\n"
                f"Highest Average System Memory: "
                f"{report_history['average_system_memory_percent'].max():.2f}%\n"
                f"Highest Average Runner Memory: "
                f"{report_history['average_runner_memory_mb'].max():.2f} MB\n\n"
                "REPORT NOTES\n"
                "------------\n"
                "CPU and system memory are system-wide measurements.\n"
                "Runner memory represents the pipeline runner process.\n"
                "This report uses saved export history records and does "
                "not collect live measurements.\n"
            )

            st.subheader("Generated Report Preview")

            st.text(report_text)

            st.download_button(
                label="Download Export History Analytics Report",
                data=report_text,
                file_name="freshflow_export_history_analytics_report.txt",
                mime="text/plain"
            )

            st.success("Export history analytics report is ready.")

        else:

            st.info("No valid export history records available for reporting.")

    else:

        st.info("No export history records available for report generation.")

else:

    st.info("Save an export history record to generate a report.")
    # --------------------------------------------------
# 11.40 PIPELINE RESOURCE HEALTH ANALYTICS EXPORT HISTORY REPORT HISTORY
# --------------------------------------------------

st.divider()

st.header(
    "Pipeline Resource Health Analytics Export History Report History"
)

report_archive_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if resource_export_history_file.exists():

    saved_report_history = pd.read_csv(
        resource_export_history_file
    )

    if not saved_report_history.empty:

        st.subheader("Report History Management")

        st.write(
            "Save a record whenever an export history analytics report "
            "is generated and downloaded."
        )

        if st.button("Save Report Generation History"):

            report_record = pd.DataFrame([{
                "report_timestamp": pd.Timestamp.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "report_name": "FreshFlow Resource Export History Analytics Report",
                "total_export_events": len(saved_report_history),
                "total_measurement_records": int(
                    pd.to_numeric(
                        saved_report_history["total_records"],
                        errors="coerce"
                    ).fillna(0).sum()
                ),
                "report_file_name": (
                    "freshflow_export_history_analytics_report.txt"
                )
            }])

            report_archive_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            if report_archive_file.exists():

                previous_reports = pd.read_csv(
                    report_archive_file
                )

                updated_reports = pd.concat(
                    [previous_reports, report_record],
                    ignore_index=True
                )

            else:

                updated_reports = report_record

            updated_reports.to_csv(
                report_archive_file,
                index=False
            )

            st.success(
                "Report generation history saved successfully."
            )

        st.subheader("Saved Report History")

        if report_archive_file.exists():

            report_archive = pd.read_csv(
                report_archive_file
            )

            st.metric(
                "Total Report History Records",
                len(report_archive)
            )

            st.dataframe(
                report_archive,
                hide_index=True,
                width="stretch"
            )

        else:

            st.info(
                "No report history records saved yet. "
                "Click the button above to create the first record."
            )

    else:

        st.info("No export history records are available.")

else:

    st.info("Export history data is not available.")
    # --------------------------------------------------
# 11.41 EXPORT HISTORY REPORT SUMMARY
# --------------------------------------------------

st.divider()

st.header(
    "Export History Report Summary"
)

summary_history_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if summary_history_file.exists():

    summary_history = pd.read_csv(
        summary_history_file
    )

    if not summary_history.empty:

        summary_history["report_timestamp"] = pd.to_datetime(
            summary_history["report_timestamp"],
            errors="coerce"
        )

        summary_history["total_export_events"] = pd.to_numeric(
            summary_history["total_export_events"],
            errors="coerce"
        ).fillna(0)

        summary_history["total_measurement_records"] = pd.to_numeric(
            summary_history["total_measurement_records"],
            errors="coerce"
        ).fillna(0)

        summary_history = summary_history.dropna(
            subset=["report_timestamp"]
        ).sort_values("report_timestamp")

        st.subheader("Report Summary Metrics")

        summary_col1, summary_col2, summary_col3 = st.columns(3)

        summary_col1.metric(
            "Total Generated Reports",
            len(summary_history)
        )

        summary_col2.metric(
            "Total Export Events",
            int(summary_history["total_export_events"].sum())
        )

        summary_col3.metric(
            "Total Measurement Records",
            int(summary_history["total_measurement_records"].sum())
        )

        st.subheader("Report Generation Trends")

        daily_report_summary = (
            summary_history
            .assign(
                report_date=summary_history[
                    "report_timestamp"
                ].dt.date
            )
            .groupby("report_date")
            .agg(
                total_reports=("report_name", "count"),
                measurement_records=(
                    "total_measurement_records",
                    "sum"
                )
            )
            .reset_index()
        )

        st.write("Daily Report Generation Trend")

        st.line_chart(
            daily_report_summary.set_index("report_date")[
                "total_reports"
            ]
        )

        st.write("Daily Measurement Records Trend")

        st.line_chart(
            daily_report_summary.set_index("report_date")[
                "measurement_records"
            ]
        )

        st.subheader("Export History Report Summary Table")

        st.dataframe(
            summary_history,
            hide_index=True,
            width="stretch"
        )

    else:

        st.info("No report summary records available.")

else:

    st.info("Generate a report history record to view summary trends.")
# --------------------------------------------------
# 11.42 EXPORT HISTORY REPORT COMPARISON ANALYTICS
# --------------------------------------------------

st.divider()

st.header(
    "Export History Report Comparison Analytics"
)

comparison_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if comparison_file.exists():

    comparison_data = pd.read_csv(
        comparison_file
    )

    if not comparison_data.empty:

        comparison_data["report_timestamp"] = pd.to_datetime(
            comparison_data["report_timestamp"],
            errors="coerce"
        )

        comparison_data["total_export_events"] = pd.to_numeric(
            comparison_data["total_export_events"],
            errors="coerce"
        ).fillna(0)

        comparison_data["total_measurement_records"] = pd.to_numeric(
            comparison_data["total_measurement_records"],
            errors="coerce"
        ).fillna(0)

        comparison_data = comparison_data.dropna(
            subset=["report_timestamp"]
        ).sort_values("report_timestamp")

        st.subheader("Report Comparison Overview")

        st.metric(
            "Available Reports for Comparison",
            len(comparison_data)
        )

        if len(comparison_data) >= 2:

            previous_report = comparison_data.iloc[-2]
            latest_report = comparison_data.iloc[-1]

            export_difference = (
                latest_report["total_export_events"]
                - previous_report["total_export_events"]
            )

            measurement_difference = (
                latest_report["total_measurement_records"]
                - previous_report["total_measurement_records"]
            )

            comparison_col1, comparison_col2 = st.columns(2)

            comparison_col1.metric(
                "Export Events Difference",
                int(export_difference),
                delta=int(export_difference)
            )

            comparison_col2.metric(
                "Measurement Records Difference",
                int(measurement_difference),
                delta=int(measurement_difference)
            )

            st.subheader("Previous vs Latest Report")

            comparison_table = pd.DataFrame([
                {
                    "Metric": "Total Export Events",
                    "Previous Report": int(
                        previous_report["total_export_events"]
                    ),
                    "Latest Report": int(
                        latest_report["total_export_events"]
                    )
                },
                {
                    "Metric": "Total Measurement Records",
                    "Previous Report": int(
                        previous_report["total_measurement_records"]
                    ),
                    "Latest Report": int(
                        latest_report["total_measurement_records"]
                    )
                }
            ])

            st.dataframe(
                comparison_table,
                hide_index=True,
                width="stretch"
            )

            st.subheader("Report Comparison Trends")

            st.line_chart(
                comparison_data.set_index("report_timestamp")[
                    [
                        "total_export_events",
                        "total_measurement_records"
                    ]
                ]
            )

            st.success(
                "Report comparison analytics generated successfully."
            )

        else:

            st.info(
                "At least two saved reports are required "
                "to perform report comparison analytics."
            )

    else:

        st.info("No report records available for comparison.")

else:

    st.info("Report history file is not available.")
    # --------------------------------------------------
# 11.43 REPORT GENERATION ACTIVITY ANALYTICS
# --------------------------------------------------

st.divider()

st.header(
    "Report Generation Activity Analytics"
)

activity_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if activity_file.exists():

    activity_data = pd.read_csv(activity_file)

    if not activity_data.empty:

        activity_data["report_timestamp"] = pd.to_datetime(
            activity_data["report_timestamp"],
            errors="coerce"
        )

        activity_data = activity_data.dropna(
            subset=["report_timestamp"]
        ).sort_values("report_timestamp")

        if not activity_data.empty:

            st.subheader("Report Activity Overview")

            activity_col1, activity_col2, activity_col3 = st.columns(3)

            activity_col1.metric(
                "Total Reports Generated",
                len(activity_data)
            )

            activity_col2.metric(
                "First Report Date",
                activity_data["report_timestamp"].iloc[0].strftime(
                    "%d-%m-%Y"
                )
            )

            activity_col3.metric(
                "Latest Report Date",
                activity_data["report_timestamp"].iloc[-1].strftime(
                    "%d-%m-%Y"
                )
            )

            st.subheader("Daily Report Generation Activity")

            activity_data["report_date"] = (
                activity_data["report_timestamp"].dt.date
            )

            daily_activity = (
                activity_data
                .groupby("report_date")
                .size()
                .reset_index(name="reports_generated")
            )

            st.bar_chart(
                daily_activity.set_index("report_date")
            )

            st.subheader("Report Generation Timeline")

            timeline_data = activity_data[
                [
                    "report_timestamp",
                    "report_name",
                    "total_export_events",
                    "total_measurement_records",
                    "report_file_name"
                ]
            ].copy()

            st.dataframe(
                timeline_data,
                hide_index=True,
                width="stretch"
            )

            st.success(
                "Report generation activity analytics loaded successfully."
            )

        else:

            st.info("No valid report timestamps available.")

    else:

        st.info("No report generation activity recorded yet.")

else:

    st.info("Report history file is not available.")
# --------------------------------------------------
# 11.44 REPORT GENERATION PERFORMANCE ANALYTICS
# --------------------------------------------------

st.divider()

st.header(
    "Report Generation Performance Analytics"
)

performance_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if performance_file.exists():

    performance_data = pd.read_csv(performance_file)

    if not performance_data.empty:

        performance_data["report_timestamp"] = pd.to_datetime(
            performance_data["report_timestamp"],
            errors="coerce"
        )

        performance_data["total_export_events"] = pd.to_numeric(
            performance_data["total_export_events"],
            errors="coerce"
        ).fillna(0)

        performance_data["total_measurement_records"] = pd.to_numeric(
            performance_data["total_measurement_records"],
            errors="coerce"
        ).fillna(0)

        performance_data = performance_data.dropna(
            subset=["report_timestamp"]
        ).sort_values("report_timestamp")

        if not performance_data.empty:

            st.subheader("Report Performance Overview")

            performance_col1, performance_col2, performance_col3 = (
                st.columns(3)
            )

            performance_col1.metric(
                "Total Reports",
                len(performance_data)
            )

            performance_col2.metric(
                "Average Export Events",
                f"{performance_data['total_export_events'].mean():.2f}"
            )

            performance_col3.metric(
                "Average Measurement Records",
                f"{performance_data['total_measurement_records'].mean():.2f}"
            )

            st.subheader("Report Measurement Performance")

            st.line_chart(
                performance_data.set_index("report_timestamp")[
                    "total_measurement_records"
                ]
            )

            st.subheader("Export Event Performance")

            st.bar_chart(
                performance_data.set_index("report_timestamp")[
                    "total_export_events"
                ]
            )

            st.subheader("Report Performance Statistics")

            performance_statistics = pd.DataFrame({
                "Metric": [
                    "Maximum Export Events",
                    "Minimum Export Events",
                    "Maximum Measurement Records",
                    "Minimum Measurement Records"
                ],
                "Value": [
                    int(performance_data["total_export_events"].max()),
                    int(performance_data["total_export_events"].min()),
                    int(performance_data["total_measurement_records"].max()),
                    int(performance_data["total_measurement_records"].min())
                ]
            })

            st.dataframe(
                performance_statistics,
                hide_index=True,
                width="stretch"
            )

            st.success(
                "Report generation performance analytics loaded successfully."
            )

        else:

            st.info("No valid performance records available.")

    else:

        st.info("No report performance records available.")

else:

    st.info("Report history file is not available.")
    # --------------------------------------------------
# 11.45 REPORT DATA QUALITY ANALYTICS
# --------------------------------------------------

st.divider()

st.header(
    "Report Data Quality Analytics"
)

quality_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if quality_file.exists():

    quality_data = pd.read_csv(quality_file)

    if not quality_data.empty:

        st.subheader("Report Data Quality Overview")

        required_columns = [
            "report_timestamp",
            "report_name",
            "total_export_events",
            "total_measurement_records",
            "report_file_name"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in quality_data.columns
        ]

        if not missing_columns:

            quality_data["report_timestamp"] = pd.to_datetime(
                quality_data["report_timestamp"],
                errors="coerce"
            )

            quality_data["total_export_events"] = pd.to_numeric(
                quality_data["total_export_events"],
                errors="coerce"
            )

            quality_data["total_measurement_records"] = pd.to_numeric(
                quality_data["total_measurement_records"],
                errors="coerce"
            )

            missing_values = int(
                quality_data[required_columns].isna().sum().sum()
            )

            duplicate_records = int(
                quality_data.duplicated().sum()
            )

            invalid_export_events = int(
                (quality_data["total_export_events"] < 0).sum()
            )

            invalid_measurements = int(
                (quality_data["total_measurement_records"] < 0).sum()
            )

            quality_col1, quality_col2, quality_col3 = st.columns(3)

            quality_col1.metric(
                "Total Report Records",
                len(quality_data)
            )

            quality_col2.metric(
                "Missing Values",
                missing_values
            )

            quality_col3.metric(
                "Duplicate Records",
                duplicate_records
            )

            st.subheader("Data Validation Results")

            validation_results = pd.DataFrame([
                {
                    "Quality Check": "Required Columns",
                    "Result": "Passed"
                },
                {
                    "Quality Check": "Missing Values",
                    "Result": str(missing_values)
                },
                {
                    "Quality Check": "Duplicate Records",
                    "Result": str(duplicate_records)
                },
                {
                    "Quality Check": "Negative Export Events",
                    "Result": str(invalid_export_events)
                },
                {
                    "Quality Check": "Negative Measurement Records",
                    "Result": str(invalid_measurements)
                }
            ])

            st.dataframe(
                validation_results,
                hide_index=True,
                width="stretch"
            )

            if (
                missing_values == 0
                and duplicate_records == 0
                and invalid_export_events == 0
                and invalid_measurements == 0
            ):

                st.success(
                    "Report history data quality checks passed."
                )

            else:

                st.warning(
                    "Some report history data quality issues were detected."
                )

            st.subheader("Report Data Quality Details")

            st.dataframe(
                quality_data,
                hide_index=True,
                width="stretch"
            )

        else:

            st.error(
                f"Missing required columns: {missing_columns}"
            )

    else:

        st.info("No report history records available for validation.")

else:

    st.info("Report history file is not available.")
    # --------------------------------------------------
# 11.46 REPORT DATA QUALITY TREND ANALYTICS
# --------------------------------------------------

st.divider()

st.header(
    "Report Data Quality Trend Analytics"
)

quality_trend_file = Path(
    "data/pipeline_history/resource_export_report_history.csv"
)

if quality_trend_file.exists():

    quality_trend_data = pd.read_csv(
        quality_trend_file
    )

    required_columns = [
        "report_timestamp",
        "report_name",
        "total_export_events",
        "total_measurement_records",
        "report_file_name"
    ]

    if (
        not quality_trend_data.empty
        and all(
            column in quality_trend_data.columns
            for column in required_columns
        )
    ):

        quality_trend_data["report_timestamp"] = pd.to_datetime(
            quality_trend_data["report_timestamp"],
            errors="coerce"
        )

        quality_trend_data["total_export_events"] = pd.to_numeric(
            quality_trend_data["total_export_events"],
            errors="coerce"
        )

        quality_trend_data["total_measurement_records"] = pd.to_numeric(
            quality_trend_data["total_measurement_records"],
            errors="coerce"
        )

        quality_trend_data = quality_trend_data.dropna(
            subset=["report_timestamp"]
        ).copy()

        if not quality_trend_data.empty:

            quality_trend_data["quality_issues"] = (
                quality_trend_data[required_columns]
                .isna()
                .sum(axis=1)
            )

            quality_trend_data["quality_issues"] += (
                quality_trend_data["total_export_events"] < 0
            ).astype(int)

            quality_trend_data["quality_issues"] += (
                quality_trend_data["total_measurement_records"] < 0
            ).astype(int)

            duplicate_mask = quality_trend_data.duplicated(
                subset=required_columns,
                keep="first"
            )

            quality_trend_data.loc[
                duplicate_mask,
                "quality_issues"
            ] += 1

            quality_trend_data["quality_status"] = (
                quality_trend_data["quality_issues"]
                .apply(
                    lambda value: (
                        "Passed" if value == 0 else "Issues Found"
                    )
                )
            )

            st.subheader("Quality Trend Overview")

            trend_col1, trend_col2, trend_col3 = st.columns(3)

            trend_col1.metric(
                "Validated Reports",
                len(quality_trend_data)
            )

            trend_col2.metric(
                "Passed Reports",
                int(
                    (
                        quality_trend_data["quality_status"]
                        == "Passed"
                    ).sum()
                )
            )

            trend_col3.metric(
                "Reports With Issues",
                int(
                    (
                        quality_trend_data["quality_status"]
                        == "Issues Found"
                    ).sum()
                )
            )

            st.subheader("Daily Quality Trend")

            quality_trend_data["report_date"] = (
                quality_trend_data["report_timestamp"].dt.date
            )

            daily_quality_trend = (
                quality_trend_data
                .groupby("report_date")
                .agg(
                    total_reports=("quality_status", "count"),
                    passed_reports=(
                        "quality_status",
                        lambda values: (values == "Passed").sum()
                    ),
                    reports_with_issues=(
                        "quality_status",
                        lambda values: (values == "Issues Found").sum()
                    )
                )
                .reset_index()
            )

            st.line_chart(
                daily_quality_trend.set_index("report_date")[
                    [
                        "passed_reports",
                        "reports_with_issues"
                    ]
                ]
            )

            st.subheader("Quality Status Distribution")

            quality_distribution = (
                quality_trend_data["quality_status"]
                .value_counts()
                .rename_axis("Quality Status")
                .reset_index(name="Report Count")
            )

            st.bar_chart(
                quality_distribution.set_index("Quality Status")
            )

            st.subheader("Quality Trend History")

            st.dataframe(
                quality_trend_data[
                    [
                        "report_timestamp",
                        "report_name",
                        "quality_issues",
                        "quality_status"
                    ]
                ],
                hide_index=True,
                width="stretch"
            )

            st.success(
                "Report data quality trend analytics generated successfully."
            )

        else:

            st.info("No valid report timestamps available.")

    else:

        st.info(
            "Report history is empty or required columns are missing."
        )

else:

    st.info("Report history file is not available.")
# --------------------------------------------------
# 12. REFRESH BUTTON
# --------------------------------------------------

st.divider()

if st.button("🔄 Refresh Dashboard"):
    st.rerun()

st.caption(
    "FreshFlow AI | Data Engineering Pipeline Monitoring"
)
