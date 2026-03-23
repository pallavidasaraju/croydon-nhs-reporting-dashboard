"""
Croydon NHS Reporting Dashboard
================================
Proof-of-concept NHS Information Analyst dashboard demonstrating:
- RTT (Referral to Treatment) statutory performance reporting
- A&E Daily Sitrep tracking (4-hour performance, diverts, escalation)
- DM01 monthly diabetes care process reporting
- Data quality audit log
- FOI request tracker

Built to demonstrate core skills for NHS Information Analyst (Band 6) roles.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sample_data import (
    generate_rtt_data,
    generate_ae_sitrep_data,
    generate_dm01_data,
    generate_data_quality_log,
    generate_foi_log,
)

st.set_page_config(
    page_title="Croydon NHS Reporting Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ────────────────────────────────────────────────────────────────────
st.sidebar.title("🏥 Croydon NHS\nReporting Dashboard")
st.sidebar.markdown("**NHS Information Analyst POC**")
module = st.sidebar.radio(
    "Select Reporting Module",
    ["📋 RTT Performance", "🚑 A&E Daily Sitrep", "💊 DM01 Diabetes", "🔍 Data Quality", "📂 FOI Tracker"],
)
st.sidebar.markdown("---")
st.sidebar.caption("Demonstrates: NHS statutory reporting, data quality monitoring, and operational analytics.")

# ── Data loading ────────────────────────────────────────────────────────────────
@st.cache_data
def load_all():
    return {
        "rtt": generate_rtt_data(300),
        "ae": generate_ae_sitrep_data(90),
        "dm01": generate_dm01_data(12),
        "dq": generate_data_quality_log(150),
        "foi": generate_foi_log(60),
    }

data = load_all()


# ══════════════════════════════════════════════════════════════════════════════
# MODULE 1 — RTT Performance
# ══════════════════════════════════════════════════════════════════════════════
if module == "📋 RTT Performance":
    st.title("Referral to Treatment (RTT) Waiting List")
    st.markdown("Statutory 18-week pathway performance reporting — mirrors NHS England RTT submission requirements.")

    rtt = data["rtt"]
    col1, col2, col3, col4 = st.columns(4)
    total = len(rtt)
    incomplete = rtt[rtt["pathway_status"] == "Incomplete"]
    breaches = incomplete[incomplete["breach_18wk"]]
    perf_pct = round((len(incomplete) - len(breaches)) / max(len(incomplete), 1) * 100, 1)

    col1.metric("Total on Waiting List", total)
    col2.metric("Incomplete Pathways", len(incomplete))
    col3.metric("18-week Breaches", len(breaches), delta=f"-{len(breaches)}", delta_color="inverse")
    col4.metric("RTT Performance %", f"{perf_pct}%", delta=f"{'▲' if perf_pct >= 92 else '▼'} Target 92%")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        breach_by_spec = incomplete.groupby("specialty")["breach_18wk"].sum().reset_index()
        breach_by_spec.columns = ["Specialty", "Breaches"]
        fig1 = px.bar(
            breach_by_spec.sort_values("Breaches", ascending=True),
            x="Breaches", y="Specialty", orientation="h",
            title="18-week Breaches by Specialty",
            color="Breaches", color_continuous_scale="Reds",
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col_b:
        wait_dist = px.histogram(
            incomplete, x="weeks_waiting", nbins=20,
            title="Waiting Time Distribution (Incomplete Pathways)",
            labels={"weeks_waiting": "Weeks Waiting"},
            color_discrete_sequence=["#005EB8"],
        )
        wait_dist.add_vline(x=18, line_dash="dash", line_color="red", annotation_text="18-wk target")
        st.plotly_chart(wait_dist, use_container_width=True)

    st.subheader("RTT Waiting List Extract")
    st.dataframe(
        rtt[rtt["pathway_status"] == "Incomplete"][["patient_id", "specialty", "referral_date", "weeks_waiting", "breach_18wk", "priority"]].head(50),
        use_container_width=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# MODULE 2 — A&E Daily Sitrep
# ══════════════════════════════════════════════════════════════════════════════
elif module == "🚑 A&E Daily Sitrep":
    st.title("A&E Daily Situation Report (Sitrep)")
    st.markdown("Daily A&E performance tracker — mirrors NHS England A&E Sitrep submission format.")

    ae = data["ae"]
    ae["date"] = pd.to_datetime(ae["date"])
    dept_filter = st.selectbox("Filter by Department", ["All"] + list(ae["department"].unique()))
    if dept_filter != "All":
        ae = ae[ae["department"] == dept_filter]

    col1, col2, col3, col4 = st.columns(4)
    avg_perf = round(ae["performance_pct"].mean(), 1)
    total_att = ae["total_attendances"].sum()
    over12 = ae["over_12h_trolley_waits"].sum()
    diverts = ae["diverts"].sum()

    col1.metric("Avg 4-hour Performance", f"{avg_perf}%")
    col2.metric("Total Attendances", f"{total_att:,}")
    col3.metric("12-hour Trolley Waits", int(over12), delta=f"-{int(over12)}", delta_color="inverse")
    col4.metric("Divert Incidents", int(diverts))

    st.markdown("---")
    fig_perf = px.line(
        ae.sort_values("date"), x="date", y="performance_pct",
        title="Daily 4-Hour Performance Trend",
        labels={"performance_pct": "Performance (%)", "date": "Date"},
        color_discrete_sequence=["#005EB8"],
    )
    fig_perf.add_hline(y=95, line_dash="dash", line_color="red", annotation_text="95% target")
    st.plotly_chart(fig_perf, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        esc_counts = ae["escalation_level"].value_counts().reset_index()
        esc_counts.columns = ["Level", "Count"]
        fig_esc = px.pie(esc_counts, names="Level", values="Count",
                         title="Escalation Level Distribution",
                         color="Level",
                         color_discrete_map={"Green": "#00A651", "Amber": "#F5A623", "Red": "#D0021B"})
        st.plotly_chart(fig_esc, use_container_width=True)

    with col_b:
        fig_att = px.bar(
            ae.sort_values("date").tail(30), x="date", y="total_attendances",
            title="Daily Attendances (Last 30 Days)",
            color_discrete_sequence=["#41B6E6"],
        )
        st.plotly_chart(fig_att, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODULE 3 — DM01 Diabetes
# ══════════════════════════════════════════════════════════════════════════════
elif module == "💊 DM01 Diabetes":
    st.title("DM01 Monthly Diabetes Care Processes")
    st.markdown("Monthly diabetes reporting — mirrors NHS England DM01 return submission for GP practices.")

    dm01 = data["dm01"]
    month_sel = st.selectbox("Select Reporting Month", sorted(dm01["reporting_month"].unique(), reverse=True))
    dm01_m = dm01[dm01["reporting_month"] == month_sel].copy()

    care_cols = ["hba1c_measured", "bp_measured", "cholesterol_measured", "retinal_screening", "foot_examination", "all_9_care_processes"]
    for col in care_cols:
        dm01_m[f"{col}_pct"] = (dm01_m[col] / dm01_m["total_diabetic_patients"] * 100).round(1)

    total_patients = dm01_m["total_diabetic_patients"].sum()
    all9_avg = dm01_m["all_9_care_processes_pct"].mean().round(1)
    hba1c_avg = dm01_m["hba1c_measured_pct"].mean().round(1)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Diabetic Patients", f"{total_patients:,}")
    col2.metric("All 9 Care Processes %", f"{all9_avg}%")
    col3.metric("HbA1c Measured %", f"{hba1c_avg}%")

    st.markdown("---")
    practice_summary = dm01_m[["gp_practice", "total_diabetic_patients", "all_9_care_processes_pct", "hba1c_measured_pct", "retinal_screening_pct"]]
    fig_dm01 = px.bar(
        practice_summary, x="gp_practice", y="all_9_care_processes_pct",
        title=f"All 9 Care Processes Completion by GP Practice — {month_sel}",
        color="all_9_care_processes_pct", color_continuous_scale="RdYlGn",
        labels={"gp_practice": "GP Practice", "all_9_care_processes_pct": "% Completion"},
    )
    fig_dm01.add_hline(y=60, line_dash="dash", line_color="orange", annotation_text="Target 60%")
    st.plotly_chart(fig_dm01, use_container_width=True)

    st.subheader("Practice-level Detail")
    st.dataframe(practice_summary, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODULE 4 — Data Quality
# ══════════════════════════════════════════════════════════════════════════════
elif module == "🔍 Data Quality":
    st.title("Data Quality Audit Dashboard")
    st.markdown("Tracks data quality issues across NHS reporting systems — SQL and data warehouse integrity monitoring.")

    dq = data["dq"]
    col1, col2, col3, col4 = st.columns(4)
    open_issues = len(dq[dq["status"] == "Open"])
    resolved = len(dq[dq["status"] == "Resolved"])
    high_priority = len(dq[dq["priority"] == "High"])
    total_affected = dq["affected_records"].sum()

    col1.metric("Open Issues", open_issues)
    col2.metric("Resolved Issues", resolved)
    col3.metric("High Priority", high_priority, delta=f"-{high_priority}", delta_color="inverse")
    col4.metric("Total Affected Records", f"{total_affected:,}")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        by_type = dq.groupby("issue_type")["affected_records"].sum().reset_index().sort_values("affected_records", ascending=False)
        fig_type = px.bar(by_type, x="affected_records", y="issue_type", orientation="h",
                          title="Records Affected by Issue Type",
                          color="affected_records", color_continuous_scale="Oranges")
        st.plotly_chart(fig_type, use_container_width=True)

    with col_b:
        by_system = dq.groupby("source_system")["affected_records"].sum().reset_index()
        fig_sys = px.pie(by_system, names="source_system", values="affected_records",
                         title="Issue Distribution by Source System")
        st.plotly_chart(fig_sys, use_container_width=True)

    st.subheader("Data Quality Issue Log")
    status_filter = st.multiselect("Filter by Status", dq["status"].unique(), default=list(dq["status"].unique()))
    st.dataframe(dq[dq["status"].isin(status_filter)].sort_values("raised_date", ascending=False), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODULE 5 — FOI Tracker
# ══════════════════════════════════════════════════════════════════════════════
elif module == "📂 FOI Tracker":
    st.title("Freedom of Information (FOI) Request Tracker")
    st.markdown("Tracks FOI requests against the statutory 20-working-day response deadline.")

    foi = data["foi"]
    foi["received_date"] = pd.to_datetime(foi["received_date"])
    foi["deadline_date"] = pd.to_datetime(foi["deadline_date"])

    col1, col2, col3, col4 = st.columns(4)
    completed = foi[foi["status"].str.startswith("Completed")]
    on_time = foi[foi["status"] == "Completed On Time"]
    late = foi[foi["status"] == "Completed Late"]
    in_progress = foi[foi["status"] == "In Progress"]

    col1.metric("Total Requests", len(foi))
    col2.metric("Completed On Time", len(on_time))
    col3.metric("Completed Late", len(late), delta=f"-{len(late)}", delta_color="inverse")
    col4.metric("In Progress", len(in_progress))

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        by_topic = foi.groupby("topic").size().reset_index(name="count").sort_values("count", ascending=False)
        fig_topic = px.bar(by_topic, x="count", y="topic", orientation="h",
                           title="FOI Requests by Topic",
                           color="count", color_continuous_scale="Blues")
        st.plotly_chart(fig_topic, use_container_width=True)

    with col_b:
        status_counts = foi["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig_status = px.pie(status_counts, names="Status", values="Count",
                            title="FOI Request Status Breakdown",
                            color="Status",
                            color_discrete_map={
                                "Completed On Time": "#00A651",
                                "Completed Late": "#D0021B",
                                "In Progress": "#F5A623",
                                "Received": "#005EB8",
                                "Refused": "#808080"
                            })
        st.plotly_chart(fig_status, use_container_width=True)

    st.subheader("FOI Request Log")
    st.dataframe(
        foi[["foi_ref", "received_date", "deadline_date", "completed_date", "topic", "status"]].sort_values("received_date", ascending=False),
        use_container_width=True,
    )
