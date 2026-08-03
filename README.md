# ✈️ TMS Training Insights Dashboard
> **Operational Intelligence & Compliance Tracking for Aviation Training Programs**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly)

## 📊 Executive Summary
The **TMS Training Insights Dashboard** is a self-service analytics tool designed for aviation operations managers and compliance officers. It ingests raw, nested JSON data from a Training Management System (TMS) API, normalizes it into a relational data model, and visualizes simulator (SIM) and ground (GRD) training utilization. 

This project demonstrates my ability to **bridge the gap between raw engineering data and business intelligence**, specifically focusing on data quality validation, relational data modeling, and stakeholder-driven UI/UX.

---

## 🏢 Business Context & Problem Statement
Aviation regulatory bodies (like the DGCA/EASA) mandate strict tracking of pilot and crew training sessions. Operations teams often receive complex, nested JSON payloads from training vendors. 
* **The Problem:** Manual extraction of this data into Excel for compliance audits is error-prone and time-consuming.
* **The Solution:** An automated pipeline that parses JSON, ensures data integrity, and provides a dashboard for real-time utilization tracking, instructor workload analysis, and trainee compliance.

---

## 🏢 Business Context & End-to-End Process

### The "As-Is" Process (Pain Points)
Aviation regulatory bodies (like the DGCA/EASA) mandate strict tracking of pilot and crew training sessions. Operations teams traditionally receive complex, deeply nested JSON payloads from training vendors.
* **The Bottleneck:** Manual extraction of this data into Excel for compliance audits is error-prone, time-consuming, and lacks real-time visibility.
* **Data Quality Risks:** Missing instructor emails or malformed date strings in the raw JSON frequently break downstream reporting.

### The "To-Be" Process (The Solution)
An automated, lightweight ETL pipeline that parses JSON, enforces data quality rules, models the data relationally, and provides a dashboard for real-time utilization tracking and audit readiness.

```mermaid
graph LR
    A[Raw Nested JSON API] -->|Ingest & Parse| B(Python/Pandas ETL)
    B -->|Data Quality Checks| C{Validation Layer}
    C -->|Cleaned Data| D[Relational Star Schema]
    D -->|Fact: Sessions| E(Streamlit Dashboard)
    D -->|Dim: Instructors| E
    D -->|Dim: Trainees| E
    E -->|Actionable Insights| F[Ops Managers & Auditors]
```
---

## 🛠️ Key Features (Business Capabilities)

### 1. Automated Data Ingestion & Normalization
* Parses multiple asynchronous JSON API responses (e.g., monthly batch files).
* **Data Modeling:** Flattens nested JSON arrays into three core relational entities: `Sessions` (Fact), `Instructors` (Dimension), and `Trainees` (Dimension), merging them on a primary `sessionId`.

### 2. Top-Level KPI Tracking
Calculates and displays 8 core operational metrics at a glance:
* Total Active Curriculums & Lessons
* Total Unique Trainers & Trainees
* **Top Utilization:** Identifies the highest-utilized Trainer and Trainee by session count.

### 3. Dynamic Filtering & Deep-Dive (User Stories)
* **As an Ops Manager**, I can filter sessions by *Trainee Duty Codes* to monitor specific crew cohorts.
* **As a Compliance Auditor**, I can filter by specific *Curriculums* and *Lessons* to verify if mandatory modules were completed.
* **As a Data Analyst**, I can use global search and date-range pickers to isolate specific training anomalies.

### 4. Interactive Data Grids & Export
* Integrates `streamlit-aggrid` for Excel-like sorting, filtering, and resizing directly in the browser.
* Allows stakeholders to download the filtered, normalized dataset as an `.xlsx` file for offline regulatory reporting.

---

## 🏗️ Data Architecture & Modeling
To ensure downstream reporting reliability, the application implements a lightweight ETL process:

| Entity | Type | Description |
| :--- | :--- | :--- |
| **Sessions** | Fact Table | Contains transactional data: `sessionId`, `date`, `startTime`, `endTime`, `curriculum`, `lesson`. |
| **Instructors** | Dimension | Contains trainer attributes: `name`, `staffNumber`, `email`, `dutyCode`. |
| **Trainees** | Dimension | Contains trainee attributes: `name`, `staffNumber`, `email`, `dutyCode`. |

**Data Quality Checks Implemented:**
* Handled missing emails gracefully (`N/A` fallback).
* Standardized datetime formats (`%d/%m/%Y`) with `errors="coerce"` to prevent pipeline crashes on malformed date strings.
* Sorted merged datasets chronologically to ensure accurate time-series filtering.

---

## ⚙️ Tech Stack
* **Frontend & App Logic:** Streamlit
* **Data Processing:** Pandas, JSON
* **Visualization:** Plotly Express, Streamlit-AgGrid
* **Export Engine:** `xlsxwriter`

---

## 🚀 Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/SushankSharma/tms-training-insights-dashboard.git
   cd tms-training-insights-dashboard

