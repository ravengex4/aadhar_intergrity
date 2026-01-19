import pandas as pd
import numpy as np
import glob
import os
import seaborn as sns
import matplotlib.pyplot as plt

# --- STEP 1: DATA INGESTION ---
print("--- Step 1: Loading and Syncing Aadhaar Data Streams ---")
script_dir = os.getcwd()
all_files = glob.glob(os.path.join(script_dir, "**/*.csv"), recursive=True)

def load_and_clean(keyword):
    files = [f for f in all_files if keyword in f.lower() and "final" not in f.lower() and "audit" not in f.lower() and "report" not in f.lower()]
    if not files: return pd.DataFrame()
    print(f"  > Processing {len(files)} {keyword} files...")
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True).drop_duplicates()

df_enrol = load_and_clean("enrolment")
df_bio = load_and_clean("biometric")
df_demo = load_and_clean("demographic")

# --- STEP 2: MULTI-KEY MERGE ---
print("--- Step 2: Creating the Forensic Master Table ---")
master = pd.merge(df_enrol, df_bio, on=['date', 'pincode', 'state', 'district'], how='inner')
master = pd.merge(master, df_demo, on=['date', 'pincode', 'state', 'district'], how='inner')
master = master.fillna(0)

# --- STEP 3: FEATURE ENGINEERING ---
print("--- Step 3: Engineering Social Physics & Velocity Metrics ---")
master['adult_to_child_ratio'] = master['age_18_greater'] / (master['age_0_5'] + 1)
master['total_activity'] = (master['age_0_5'] + master['age_5_17'] + master['age_18_greater'] + master['demo_age_17_'])

state_avg = master.groupby('state')['total_activity'].transform('mean')
master['velocity_spike'] = master['total_activity'] / (state_avg + 1)
master['demo_to_bio_gap'] = master['demo_age_17_'] / (master['bio_age_17_'] + 1)

# --- STEP 4: THE HYBRID REASONING ENGINE ---
print("--- Step 4: Applying Multi-Tier Risk Scoring ---")
def calculate_hybrid_risk(row):
    score = 0
    reasons = []
    if row['adult_to_child_ratio'] > 10:
        score += 50
        reasons.append("Biological Anomaly")
    if row['velocity_spike'] > 5:
        score += 30
        reasons.append(f"Velocity Spike ({row['velocity_spike']:.1f}x)")
    if row['demo_to_bio_gap'] > 15:
        score += 20
        reasons.append("Ghost Update")
        
    if score >= 80: return pd.Series([score, "CRITICAL", " & ".join(reasons)])
    if score >= 50: return pd.Series([score, "HIGH", " & ".join(reasons)])
    if score >= 30: return pd.Series([score, "MODERATE", " & ".join(reasons)])
    return pd.Series([0, "Normal", "None"])

master[['Risk_Score', 'Hybrid_Verdict', 'Reason']] = master.apply(calculate_hybrid_risk, axis=1)

# --- STEP 5: EXPORTING THE RESULTS ---
print("--- Step 5: Exporting Final Forensic Report ---")
anomalies = master[master['Hybrid_Verdict'] != "Normal"].copy()
anomalies.to_csv('HYBRID_INTEGRITY_REPORT.csv', index=False)
print(f"  > Successfully identified {len(anomalies)} anomalies!")

# --- STEP 6: GENERATING THE DASHBOARD (FIXED) ---
print("--- Step 6: Generating Diagnostic Dashboard ---")
try:
    plt.figure(figsize=(14, 8))
    sns.set_style("whitegrid")

    # Fixed Column Names: x='velocity_spike', y='adult_to_child_ratio'
    plot = sns.scatterplot(data=anomalies, x='velocity_spike', y='adult_to_child_ratio', 
                           hue='Hybrid_Verdict', size='Risk_Score', sizes=(50, 400),
                           palette={'CRITICAL': '#e74c3c', 'HIGH': '#f39c12', 'MODERATE': '#3498db'},
                           alpha=0.6)

    plt.title('Aadhaar Forensic Dashboard: Hybrid Risk Analysis', fontsize=18, pad=20)
    plt.xlabel('Velocity Spike (Multiple of State Average Activity)', fontsize=12)
    plt.ylabel('Social Physics Ratio (Adults-to-Children)', fontsize=12)
    plt.axvline(5, color='gray', linestyle='--', alpha=0.3)
    plt.axhline(10, color='gray', linestyle='--', alpha=0.3)

    plt.savefig('HYBRID_DASHBOARD_FINAL.png', dpi=300, bbox_inches='tight')
    print("  > Dashboard saved as HYBRID_DASHBOARD_FINAL.png")
    
    # If using Jupyter or specific VS Code settings, show the plot
    plt.show() 
except Exception as e:
    print(f"  > Visualization Error: {e}")

print("\n--- PROJECT READY FOR SUBMISSION ---")