<div align="center">

# ✈️ TMS Training Insights Dashboard

### Aviation Training Analytics • Data Quality • Operational Reporting

A Python-based analytics dashboard that transforms nested training data into clean, structured datasets and interactive operational insights.

<br>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python\&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit\&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?logo=pandas\&logoColor=white)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly\&logoColor=white)](https://plotly.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

<br>

[Overview](#-overview) •
[How It Works](#-how-it-works) •
[Features](#-key-features) •
[Run Locally](#-run-locally) •
[Roadmap](#-roadmap)

</div>

---

> [!IMPORTANT]
> **Portfolio & Confidentiality Notice**
>
> This is a portfolio project built using **synthetic demo data and generalized aviation-training concepts**.
>
> It does not contain production data, employee information, proprietary source code, internal documentation, credentials, confidential business rules, or production-system access from any current or former employer or client.

---

## 📌 Overview

Training-management data can contain sessions, programs, instructors, trainees, dates, timings, and other details inside nested JSON structures.

Turning that raw data into usable reports often requires repeated cleaning, restructuring, and spreadsheet work.

**TMS Training Insights Dashboard** simplifies that process by:

* Loading nested training JSON data
* Cleaning and validating records
* Separating data into structured datasets
* Calculating operational KPIs
* Providing interactive filters and charts
* Exporting filtered results to Excel

The goal is simple:

> **Raw training data → clean information → useful operational insights**

---

## 🎯 Problem & Solution

| Problem                                           | Solution                            |
| :------------------------------------------------ | :---------------------------------- |
| Nested JSON is difficult to review directly       | Convert it into structured tables   |
| Missing or inconsistent values affect reporting   | Apply validation and fallback rules |
| Manual spreadsheet preparation takes time         | Automate data preparation           |
| Training activity is difficult to explore quickly | Provide KPIs, filters, and charts   |
| Teams may still need offline reports              | Export filtered data to Excel       |

---

## 🔄 How It Works

```mermaid
flowchart LR
    A[Synthetic Training JSON]
    --> B[Python + Pandas]

    B --> C[Clean & Validate]

    C --> D[Structured Datasets]

    D --> E[Streamlit Dashboard]

    E --> F[KPIs & Charts]
    E --> G[Filters & Search]
    E --> H[Excel Export]
```

### Processing Flow

```text
Load Data
   ↓
Validate Records
   ↓
Clean & Transform
   ↓
Structure Datasets
   ↓
Calculate Metrics
   ↓
Explore Dashboard
   ↓
Export Results
```

---

## 🗃️ Data Model

The application separates nested training records into three main datasets:

| Dataset         | Contains                                           |
| :-------------- | :------------------------------------------------- |
| **Sessions**    | Date, time, program, module, and session details   |
| **Instructors** | Instructor information linked to training sessions |
| **Trainees**    | Trainee information linked to training sessions    |

A shared synthetic session identifier maintains the relationship between the datasets.

This approach avoids storing everything in one repeated, difficult-to-analyse table.

---

## ✨ Key Features

### 📥 Data Processing

* Loads nested JSON training records
* Extracts session, instructor, and trainee information
* Handles multiple records in a single dataset
* Converts data into analysis-ready tables

### ✅ Data Quality

* Handles missing values safely
* Standardizes date formats
* Detects invalid dates
* Maintains consistent field formatting
* Sorts training activity chronologically

### 📊 Operational KPIs

The dashboard can surface metrics such as:

* Total training sessions
* Active training programs
* Active modules
* Unique instructors
* Unique trainees
* Instructor session frequency
* Trainee session frequency

### 🔎 Interactive Analysis

Users can explore data using:

* Date filters
* Training-program filters
* Module filters
* Instructor filters
* Trainee filters
* Search
* Interactive tables

### 📈 Visualizations

Plotly is used for interactive views of:

* Training activity over time
* Program distribution
* Module activity
* Instructor workload
* Trainee participation

### 📤 Excel Export

Filtered datasets can be downloaded as `.xlsx` files for:

* Further analysis
* Operational review
* Management reporting
* Compliance preparation

---

## 🛠️ Tech Stack

| Technology           | Use                              |
| :------------------- | :------------------------------- |
| **Python**           | Application and processing logic |
| **Pandas**           | Data cleaning and transformation |
| **Streamlit**        | Interactive dashboard            |
| **Plotly**           | Data visualization               |
| **Streamlit-AgGrid** | Interactive data tables          |
| **XlsxWriter**       | Excel export                     |
| **Git / GitHub**     | Version control                  |

---

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/SushankSharma/tms-training-insights-dashboard.git
cd tms-training-insights-dashboard
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the dashboard

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

---

## 📦 Core Dependencies

```text
streamlit
pandas
plotly
streamlit-aggrid
xlsxwriter
openpyxl
```

---

## 🗺️ Roadmap

### Completed

* [x] JSON ingestion
* [x] Data cleaning and normalization
* [x] Data-quality handling
* [x] Operational KPI calculation
* [x] Interactive filtering
* [x] Plotly visualizations
* [x] Interactive data tables
* [x] Excel export

### Next

* [ ] Automated tests
* [ ] Data-quality exception reporting
* [ ] Training-duration analysis
* [ ] Multi-file upload
* [ ] Improved workload analytics
* [ ] Database integration
* [ ] Docker support
* [ ] CI/CD with GitHub Actions

---

## ⚠️ Project Scope

This is an **analytics portfolio project**, not a production aviation or regulatory system.

It currently demonstrates:

**JSON processing → data validation → structured datasets → analytics → dashboard → export**

Production capabilities such as authentication, enterprise security, real-time integrations, regulatory submissions, and access control are outside the current scope.

---

## 💼 What This Project Demonstrates

* Business problem solving
* Python and Pandas
* Data cleaning
* JSON transformation
* Relational data thinking
* KPI design
* Dashboard development
* Data visualization
* Excel automation
* Operational analytics

---

## 📄 License

Distributed under the [MIT License](LICENSE).

---

## 🔗 Connect

<div align="center">

### Sushank Sharma

Business Analysis • Data Analytics • Product Support • Aviation Technology

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Sushank%20Sharma-0A66C2?logo=linkedin\&logoColor=white)](https://linkedin.com/in/sushank-sharma-itba)
[![Portfolio](https://img.shields.io/badge/Portfolio-View%20Projects-000000?logo=vercel\&logoColor=white)](https://ss21portfolio.netlify.app)
[![Email](https://img.shields.io/badge/Email-Contact-EA4335?logo=gmail\&logoColor=white)](mailto:sushanks07@gmail.com)

<br>

<sub>Built as a portfolio project for operational analytics and data transformation.</sub>

</div>
