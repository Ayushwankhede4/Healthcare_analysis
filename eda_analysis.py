"""
Hospital Insights Dashboard - Exploratory Data Analysis
Replicates all charts from the Power BI dashboard using Python.

Author: Ayush Wankhede
GitHub: https://github.com/Ayushwankhede4
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import warnings
import os

warnings.filterwarnings("ignore")
os.makedirs("assets", exist_ok=True)

# ─────────────────────────────────────────────
# 1. Load Data
# ─────────────────────────────────────────────
df = pd.read_csv("data/hospital_data.csv")
print(f"Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")
print(df.head())

# ─────────────────────────────────────────────
# 2. KPI Summary
# ─────────────────────────────────────────────
print("\n=== KPI Summary ===")
kpis = {
    "Avg Total Cost Per Patient": f"₹{df['TotalBill'].mean():,.2f}",
    "Avg Daily Cost Per Patient": f"₹{df['DailyCost'].mean():,.2f}",
    "Avg Recovery Rating":        f"{df['RecoveryRating'].mean():.2f}",
    "Avg Age Per Patient":        f"{df['Age'].mean():.2f}",
    "Total Patients":             len(df)
}
for k, v in kpis.items():
    print(f"  {k}: {v}")

# ─────────────────────────────────────────────
# 3. Age Group & Gender Distribution (Donut)
# ─────────────────────────────────────────────
age_counts = df["AgeGroup"].value_counts()
colors_donut = ["#1E3A5F", "#4A90C4", "#B0CDE8"]

fig, ax = plt.subplots(figsize=(6, 5))
wedges, texts, autotexts = ax.pie(
    age_counts,
    labels=[f"{g}\n{c} ({c/len(df)*100:.1f}%)" for g, c in zip(age_counts.index, age_counts)],
    colors=colors_donut,
    autopct="",
    startangle=140,
    wedgeprops={"width": 0.5, "edgecolor": "white", "linewidth": 2},
)
ax.set_title("Distribution of Patients by Age Group", fontsize=13, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig("assets/01_age_group_donut.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: assets/01_age_group_donut.png")

# ─────────────────────────────────────────────
# 4. Diagnosis Distribution by Age Group (Grouped Bar)
# ─────────────────────────────────────────────
diag_age = df.groupby(["Diagnosis", "AgeGroup"]).size().unstack(fill_value=0)
diag_avg_recovery = df.groupby("Diagnosis")["RecoveryRating"].mean()

fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(diag_age))
w = 0.25
colors = ["#1E3A5F", "#B0CDE8", "#4A90C4"]
for i, ag in enumerate(["Adult", "Child", "Senior"]):
    if ag in diag_age.columns:
        ax.bar(x + i * w, diag_age[ag], w, label=ag, color=colors[i])

ax2 = ax.twinx()
ax2.plot(x + w, diag_avg_recovery.reindex(diag_age.index), "o-", color="#2ECC71",
         linewidth=2, markersize=6, label="Avg Recovery Rating")
ax2.set_ylabel("Average Recovery Rating", color="#2ECC71")
ax2.tick_params(axis="y", labelcolor="#2ECC71")

ax.set_xticks(x + w)
ax.set_xticklabels(diag_age.index, fontsize=10)
ax.set_ylabel("Count of Patients")
ax.set_title("Distribution of Diagnosis Among Patients", fontsize=13, fontweight="bold")
ax.legend(loc="upper left")
ax2.legend(loc="upper right")
plt.tight_layout()
plt.savefig("assets/02_diagnosis_distribution.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: assets/02_diagnosis_distribution.png")

# ─────────────────────────────────────────────
# 5. Treatment Costs vs Recovery Rating (Dual-axis line)
# ─────────────────────────────────────────────
treat_summary = df.groupby("TreatmentType").agg(
    AvgBill=("TotalBill", "mean"),
    AvgRecovery=("RecoveryRating", "mean")
).reindex(["Medication", "Counseling", "Physical Therapy", "Surgery"])

fig, ax = plt.subplots(figsize=(8, 5))
ax2 = ax.twinx()
ax.fill_between(treat_summary.index, treat_summary["AvgBill"], alpha=0.3, color="#1E3A5F")
ax.plot(treat_summary.index, treat_summary["AvgBill"], "o-", color="#1E3A5F", linewidth=2, label="Avg Total Bill")
ax2.fill_between(treat_summary.index, treat_summary["AvgRecovery"], alpha=0.2, color="#4A90C4")
ax2.plot(treat_summary.index, treat_summary["AvgRecovery"], "s--", color="#4A90C4", linewidth=2, label="Avg Recovery Rating")

ax.set_ylabel("Average Total Bill (₹)")
ax2.set_ylabel("Average Recovery Rating")
ax.set_title("Treatment Costs vs Recovery Rating", fontsize=13, fontweight="bold")
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc="center right")
plt.tight_layout()
plt.savefig("assets/03_treatment_cost_vs_recovery.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: assets/03_treatment_cost_vs_recovery.png")

# ─────────────────────────────────────────────
# 6. Admission Trends Over Time
# ─────────────────────────────────────────────
month_order = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
month_summary = df.groupby("AdmissionMonth").agg(
    PatientCount=("PatientID", "count"),
    AvgRecovery=("RecoveryRating", "mean")
).reindex(month_order).dropna()

fig, ax = plt.subplots(figsize=(12, 5))
ax2 = ax.twinx()
ax.plot(month_summary.index, month_summary["PatientCount"], "o-", color="#1E3A5F", linewidth=2, label="Patient Count")
ax2.plot(month_summary.index, month_summary["AvgRecovery"], "s--", color="#4A90C4", linewidth=2, label="Avg Recovery")
ax.set_ylabel("Count of Patients")
ax2.set_ylabel("Avg Recovery Rating")
ax.set_title("Trends in Patient Admissions Over Time", fontsize=13, fontweight="bold")
plt.xticks(rotation=30)
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2)
plt.tight_layout()
plt.savefig("assets/04_admission_trends.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: assets/04_admission_trends.png")

# ─────────────────────────────────────────────
# 7. Treatment × Diagnosis Matrix (Pivot Table)
# ─────────────────────────────────────────────
pivot = df.pivot_table(index="TreatmentType", columns="AgeGroup",
                       values="PatientID", aggfunc="count", fill_value=0)
pivot["Total"] = pivot.sum(axis=1)
print("\n=== Treatment × Age Group Matrix ===")
print(pivot)
pivot.to_csv("assets/treatment_age_matrix.csv")
print("✅ Saved: assets/treatment_age_matrix.csv")

# ─────────────────────────────────────────────
# 8. Full Summary Stats
# ─────────────────────────────────────────────
summary = df.describe().round(2)
summary.to_csv("assets/summary_statistics.csv")
print("\n=== Summary Statistics ===")
print(summary)
print("✅ Saved: assets/summary_statistics.csv")

print("\n🎉 EDA complete. All charts saved to /assets/")
