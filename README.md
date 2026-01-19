**Aadhaar Hybrid Integrity Audit**

A compact toolkit to ingest Aadhaar enrolment, biometric and demographic CSV streams, compute hybrid risk metrics, and generate forensic reports and dashboards.

**Project Files**
- `audit_system.py`: Ingests CSVs, merges streams, computes features and `Risk_Score`, exports `HYBRID_INTEGRITY_REPORT.csv`.
- `visualize_anomalies.py`: Loads `HYBRID_INTEGRITY_REPORT.csv` and builds diagnostic dashboards (`FINAL_FORENSIC_DASHBOARD.png`).
- `HYBRID_INTEGRITY_REPORT.csv`: Generated forensic output (anomalies / risk table).
- `HYBRID_DASHBOARD_FINAL.png`, `FINAL_FORENSIC_DASHBOARD.png`: Example output images.
- Data folders: `api_data_aadhar_biometric/`, `api_data_aadhar_demographic/`, `api_data_aadhar_enrolment/` (CSV shards).

**Quick Start**
1. Create and activate a Python environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install pandas numpy seaborn matplotlib
```

3. Run the audit pipeline (generates `HYBRID_INTEGRITY_REPORT.csv`):

```powershell
python audit_system.py
```

4. Build the dashboard visualizations:

```powershell
python visualize_anomalies.py
```

**Data Layout**
- Each CSV contains rows with `date,state,district,pincode` and age buckets. Files are sharded by row-range ranges (0–500k, 500k–1M, etc.). Scripts load all CSVs in the repo recursively.

**Outputs**
- `HYBRID_INTEGRITY_REPORT.csv` — forensic table with `Risk_Score`, `Hybrid_Verdict`, and `Reason`.
- PNG dashboards saved to `HYBRID_DASHBOARD_FINAL.png` and `FINAL_FORENSIC_DASHBOARD.png`.

**Notes & Privacy**
- The project handles sensitive population-level data; follow local policies before sharing outputs.
- The simple risk heuristic in `audit_system.py` is illustrative and should be validated before operational use.

**Next Steps (suggested)**
- Create `requirements.txt` with pinned versions.
- Add a small runner script to process a single date-range or subset.
- Add unit tests for merging and risk calculation.

If you want, I can (pick one):
- create `requirements.txt`,
- open `README.md` in the editor, or
- run `python audit_system.py` now and show results.
