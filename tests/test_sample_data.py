"""Tests for the Croydon NHS Reporting Dashboard sample data generators."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import pandas as pd
from sample_data import (
    generate_rtt_data,
    generate_ae_sitrep_data,
    generate_dm01_data,
    generate_data_quality_log,
    generate_foi_log,
)


class TestRTTData:
    def test_shape(self):
        df = generate_rtt_data(100)
        assert len(df) == 100

    def test_required_columns(self):
        df = generate_rtt_data()
        for col in ["patient_id", "specialty", "weeks_waiting", "breach_18wk", "pathway_status"]:
            assert col in df.columns

    def test_breach_logic(self):
        df = generate_rtt_data(500)
        breaches = df[df["breach_18wk"]]
        assert (breaches["weeks_waiting"] > 18).all(), "All breaches must be >18 weeks"

    def test_no_breach_under_18(self):
        df = generate_rtt_data(500)
        non_breaches = df[~df["breach_18wk"]]
        assert (non_breaches["weeks_waiting"] <= 18).all()

    def test_unique_patient_ids(self):
        df = generate_rtt_data(200)
        assert df["patient_id"].nunique() == 200

    def test_valid_pathway_statuses(self):
        df = generate_rtt_data()
        valid = {"Incomplete", "Complete - Treated", "Complete - Not Treated", "Suspended"}
        assert set(df["pathway_status"].unique()).issubset(valid)

    def test_priority_values(self):
        df = generate_rtt_data()
        assert set(df["priority"].unique()).issubset({"Urgent", "Routine"})


class TestAESitrepData:
    def test_shape(self):
        df = generate_ae_sitrep_data(30)
        assert len(df) == 30

    def test_required_columns(self):
        df = generate_ae_sitrep_data()
        for col in ["date", "total_attendances", "admitted_within_4h", "performance_pct", "escalation_level"]:
            assert col in df.columns

    def test_performance_pct_range(self):
        df = generate_ae_sitrep_data(200)
        assert (df["performance_pct"] >= 0).all()
        assert (df["performance_pct"] <= 100).all()

    def test_admitted_not_exceed_attendances(self):
        df = generate_ae_sitrep_data(200)
        assert (df["admitted_within_4h"] <= df["total_attendances"]).all()

    def test_over_4h_calculation(self):
        df = generate_ae_sitrep_data(100)
        calc = df["total_attendances"] - df["admitted_within_4h"]
        assert (calc == df["over_4h_waits"]).all()

    def test_escalation_levels(self):
        df = generate_ae_sitrep_data()
        assert set(df["escalation_level"].unique()).issubset({"Green", "Amber", "Red"})


class TestDM01Data:
    def test_months_count(self):
        df = generate_dm01_data(6)
        assert df["reporting_month"].nunique() == 6

    def test_required_columns(self):
        df = generate_dm01_data()
        for col in ["reporting_month", "gp_practice", "total_diabetic_patients", "hba1c_measured", "all_9_care_processes"]:
            assert col in df.columns

    def test_care_processes_not_exceed_total(self):
        df = generate_dm01_data()
        for col in ["hba1c_measured", "bp_measured", "cholesterol_measured"]:
            assert (df[col] <= df["total_diabetic_patients"]).all()

    def test_positive_patient_counts(self):
        df = generate_dm01_data()
        assert (df["total_diabetic_patients"] > 0).all()


class TestDataQualityLog:
    def test_shape(self):
        df = generate_data_quality_log(100)
        assert len(df) == 100

    def test_required_columns(self):
        df = generate_data_quality_log()
        for col in ["issue_id", "source_system", "issue_type", "affected_records", "status", "priority"]:
            assert col in df.columns

    def test_positive_affected_records(self):
        df = generate_data_quality_log()
        assert (df["affected_records"] > 0).all()

    def test_valid_priorities(self):
        df = generate_data_quality_log()
        assert set(df["priority"].unique()).issubset({"High", "Medium", "Low"})

    def test_unique_issue_ids(self):
        df = generate_data_quality_log(150)
        assert df["issue_id"].nunique() == 150


class TestFOILog:
    def test_shape(self):
        df = generate_foi_log(40)
        assert len(df) == 40

    def test_required_columns(self):
        df = generate_foi_log()
        for col in ["foi_ref", "received_date", "deadline_date", "topic", "status"]:
            assert col in df.columns

    def test_unique_references(self):
        df = generate_foi_log(60)
        assert df["foi_ref"].nunique() == 60

    def test_valid_statuses(self):
        df = generate_foi_log()
        valid = {"Received", "In Progress", "Completed On Time", "Completed Late", "Refused"}
        assert set(df["status"].unique()).issubset(valid)

    def test_deadline_after_received(self):
        df = generate_foi_log()
        import pandas as pd
        df["received_date"] = pd.to_datetime(df["received_date"])
        df["deadline_date"] = pd.to_datetime(df["deadline_date"])
        assert (df["deadline_date"] > df["received_date"]).all()
