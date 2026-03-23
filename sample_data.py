"""
sample_data.py — Synthetic NHS reporting data generator for Croydon NHS Reporting Dashboard.
Generates realistic RTT, A&E Daily Sitrep, DM01, and data quality records.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

SPECIALTIES = [
    "Cardiology", "Orthopaedics", "Neurology", "Oncology",
    "Gastroenterology", "Dermatology", "Urology", "Gynaecology",
    "Ophthalmology", "ENT"
]

AE_DEPARTMENTS = ["Emergency Department", "Urgent Treatment Centre", "Minor Injuries Unit"]

GP_PRACTICES = [
    "Croydon Central Practice", "South Norwood Health Centre",
    "Purley Medical Practice", "Thornton Heath Surgery",
    "Addington Village Surgery", "Selsdon Park Surgery"
]


def generate_rtt_data(n_rows: int = 300) -> pd.DataFrame:
    """
    Referral to Treatment (RTT) waiting list data.
    Simulates incomplete pathway data — patients waiting for first definitive treatment.
    """
    start = datetime(2025, 10, 1)
    records = []
    for i in range(n_rows):
        referral_date = start + timedelta(days=random.randint(0, 150))
        weeks_waiting = random.randint(0, 52)
        breach = weeks_waiting > 18
        pathway_status = random.choices(
            ["Incomplete", "Complete - Treated", "Complete - Not Treated", "Suspended"],
            weights=[0.55, 0.30, 0.10, 0.05]
        )[0]
        records.append({
            "patient_id": f"CHS{10000 + i}",
            "specialty": random.choice(SPECIALTIES),
            "referral_date": referral_date.strftime("%Y-%m-%d"),
            "weeks_waiting": weeks_waiting,
            "breach_18wk": breach,
            "pathway_status": pathway_status,
            "priority": random.choices(["Urgent", "Routine"], weights=[0.2, 0.8])[0],
            "reporting_month": referral_date.strftime("%Y-%m")
        })
    return pd.DataFrame(records)


def generate_ae_sitrep_data(n_days: int = 90) -> pd.DataFrame:
    """
    A&E Daily Sitrep data — mirrors NHS England daily A&E situation report.
    Tracks 4-hour performance, attendances, admissions, diverts, and trolley waits.
    """
    records = []
    base = datetime(2025, 12, 1)
    for d in range(n_days):
        date = base + timedelta(days=d)
        attendances = random.randint(180, 350)
        admitted_within_4h = int(attendances * random.uniform(0.62, 0.82))
        over_4h = attendances - admitted_within_4h
        over_12h = random.randint(0, max(0, over_4h // 6))
        records.append({
            "date": date.strftime("%Y-%m-%d"),
            "department": random.choice(AE_DEPARTMENTS),
            "total_attendances": attendances,
            "admitted_within_4h": admitted_within_4h,
            "over_4h_waits": over_4h,
            "over_12h_trolley_waits": over_12h,
            "performance_pct": round(admitted_within_4h / attendances * 100, 1),
            "diverts": random.choices([0, 1], weights=[0.85, 0.15])[0],
            "escalation_level": random.choices(["Green", "Amber", "Red"], weights=[0.4, 0.4, 0.2])[0]
        })
    return pd.DataFrame(records)


def generate_dm01_data(n_months: int = 12) -> pd.DataFrame:
    """
    DM01 monthly return — diabetes prevalence and care process completion rates.
    Mirrors NHS England monthly diabetes management reporting.
    """
    records = []
    base = datetime(2025, 1, 1)
    for m in range(n_months):
        month = (base + pd.DateOffset(months=m)).strftime("%Y-%m")
        for practice in GP_PRACTICES:
            total_diabetic = random.randint(180, 450)
            records.append({
                "reporting_month": month,
                "gp_practice": practice,
                "total_diabetic_patients": total_diabetic,
                "hba1c_measured": int(total_diabetic * random.uniform(0.75, 0.95)),
                "hba1c_controlled": int(total_diabetic * random.uniform(0.55, 0.78)),
                "bp_measured": int(total_diabetic * random.uniform(0.80, 0.98)),
                "cholesterol_measured": int(total_diabetic * random.uniform(0.70, 0.92)),
                "smoking_recorded": int(total_diabetic * random.uniform(0.88, 0.99)),
                "retinal_screening": int(total_diabetic * random.uniform(0.60, 0.85)),
                "foot_examination": int(total_diabetic * random.uniform(0.65, 0.88)),
                "all_9_care_processes": int(total_diabetic * random.uniform(0.40, 0.65))
            })
    return pd.DataFrame(records)


def generate_data_quality_log(n_issues: int = 150) -> pd.DataFrame:
    """
    Data quality audit log — tracks data issues across NHS reporting submissions.
    """
    issue_types = [
        "Missing mandatory field", "Invalid code", "Duplicate record",
        "Date out of range", "Mismatched specialty code", "Incomplete pathway",
        "Invalid NHS number", "Unknown GP practice code"
    ]
    systems = ["Cerner EPR", "Data Warehouse", "RTT Extract", "A&E System", "DM01 Return"]
    statuses = ["Open", "Under Investigation", "Resolved", "Escalated"]

    records = []
    base = datetime(2025, 10, 1)
    for i in range(n_issues):
        raised = base + timedelta(days=random.randint(0, 150))
        resolved = raised + timedelta(days=random.randint(1, 30)) if random.random() > 0.4 else None
        records.append({
            "issue_id": f"DQ{1000 + i}",
            "raised_date": raised.strftime("%Y-%m-%d"),
            "resolved_date": resolved.strftime("%Y-%m-%d") if resolved else None,
            "source_system": random.choice(systems),
            "issue_type": random.choice(issue_types),
            "affected_records": random.randint(1, 500),
            "status": random.choice(statuses) if not resolved else "Resolved",
            "priority": random.choices(["High", "Medium", "Low"], weights=[0.2, 0.5, 0.3])[0]
        })
    return pd.DataFrame(records)


def generate_foi_log(n_requests: int = 60) -> pd.DataFrame:
    """
    Freedom of Information (FOI) request tracker.
    Statutory 20-working-day response deadline.
    """
    topics = [
        "Waiting times", "Staff numbers", "Infection rates", "Patient complaints",
        "Financial spend", "Agency staff costs", "A&E performance", "Referral data"
    ]
    statuses = ["Received", "In Progress", "Completed On Time", "Completed Late", "Refused"]

    records = []
    base = datetime(2025, 10, 1)
    for i in range(n_requests):
        received = base + timedelta(days=random.randint(0, 150))
        deadline = received + timedelta(days=20)  # 20 working days approx
        completed = received + timedelta(days=random.randint(5, 30)) if random.random() > 0.2 else None
        status = "Received"
        if completed:
            status = "Completed On Time" if completed <= deadline else "Completed Late"
        elif random.random() < 0.05:
            status = "Refused"
        else:
            status = "In Progress"
        records.append({
            "foi_ref": f"FOI-CHS-{2025 + i // 50}-{i + 1:03d}",
            "received_date": received.strftime("%Y-%m-%d"),
            "deadline_date": deadline.strftime("%Y-%m-%d"),
            "completed_date": completed.strftime("%Y-%m-%d") if completed else None,
            "topic": random.choice(topics),
            "status": status,
            "on_time": (completed <= deadline) if completed else None
        })
    return pd.DataFrame(records)


if __name__ == "__main__":
    print("RTT data shape:", generate_rtt_data().shape)
    print("A&E Sitrep shape:", generate_ae_sitrep_data().shape)
    print("DM01 shape:", generate_dm01_data().shape)
    print("DQ log shape:", generate_data_quality_log().shape)
    print("FOI log shape:", generate_foi_log().shape)
    print("All datasets generated successfully.")
