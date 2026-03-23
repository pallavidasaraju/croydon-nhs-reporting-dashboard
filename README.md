# Croydon NHS Reporting Dashboard

**Proof-of-concept** NHS Information Analyst dashboard built to demonstrate core statutory reporting, data quality monitoring, and operational analytics skills relevant to a Band 6 Information Analyst role at Croydon Health Services NHS Trust.

## What It Demonstrates

| Module | NHS Reporting Context |
|--------|----------------------|
| **RTT Performance** | Statutory 18-week Referral to Treatment pathway reporting — mirrors NHS England RTT submission format |
| **A&E Daily Sitrep** | Daily A&E situation report including 4-hour performance, trolley waits, escalation levels, and diverts |
| **DM01 Diabetes** | Monthly diabetes care process completion reporting by GP practice — mirrors NHS England DM01 return |
| **Data Quality** | SQL/data warehouse issue tracking with affected record counts, source system mapping, and resolution monitoring |
| **FOI Tracker** | Freedom of Information request log with statutory 20-working-day deadline tracking and topic categorisation |

## Skills Demonstrated

- **NHS Information Standards**: RTT, A&E Sitrep, DM01 reporting formats
- **Data Quality Monitoring**: Issue classification, source system audit, affected record counting
- **Operational Reporting**: Multi-dimensional dashboards for clinical and management audiences
- **FOI Processing**: Deadline compliance tracking against statutory requirements
- **SQL/Analytics Context**: Data extraction, transformation, and visualisation from structured NHS datasets

## Running Locally

```bash
pip install -r requirements.txt
cd POC_Project
streamlit run app.py
```

## Running Tests

```bash
cd POC_Project
pytest tests/ -v
```

## Tech Stack

- **Python** — data generation and analytics
- **Streamlit** — interactive dashboard framework
- **Plotly** — NHS-style charts and visualisations
- **Pandas** — data manipulation and aggregation
- **pytest** — test suite (26 tests)

---

*Built as a portfolio demonstration for NHS Information Analyst (Band 6) roles. All data is synthetically generated.*
