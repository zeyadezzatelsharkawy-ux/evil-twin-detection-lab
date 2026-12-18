# Evil Twin Detection System — Educational Wi-Fi Security Lab

A Streamlit dashboard for reviewing **fictional Wi-Fi access-point records** and exploring an illustrative, rule-based risk-scoring model.

> **Important:** This is an educational simulation. It does not monitor real wireless networks and does not confirm or detect a real Evil Twin attack.

## Features

- Overview metrics for the built-in fictional dataset
- Risk analysis with charts, record filters, and risk explanations
- Side-by-side comparison of two fictional access-point records
- Interactive simulator for experimenting with fictional network properties
- Defensive review recommendations
- CSV and PDF report exports
- Dark-themed Streamlit interface

## Tech stack

- Python
- Streamlit
- Pandas
- Plotly
- ReportLab

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository or download it as a ZIP.
3. Open a terminal in the project folder.
4. Create and activate a virtual environment (recommended):

   **Windows PowerShell**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit will print a local URL (usually `http://localhost:8501`) to open in your browser.

## Project structure

```text
.
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## How the illustrative score works

The app assigns example points for selected properties in its fictional records, including open or legacy security, records that do not match the trusted reference, and unusually strong signal on a non-reference record. The score is capped at 100 and grouped into the app's displayed review categories.

These weights are for demonstration only. A score is not proof that an access point is malicious. Verify unexpected records through an authorized network administrator and an approved inventory.

## Responsible use

Use this project for coursework, demonstrations, and defensive learning with the included fictional data. Do not use it to access, interfere with, or test networks without explicit authorization.
