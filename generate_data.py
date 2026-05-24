"""
Hospital Insights Dashboard - Synthetic Data Generator
Generates a realistic hospital dataset matching the Power BI dashboard metrics.

Author: Ayush Wankhede
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# --- Config ---
N = 78  # Total patients (matches dashboard total)
OUTPUT_PATH = "hospital_data.csv"

# --- Diagnosis distribution (from dashboard) ---
diagnosis_pool = (
    ["Hypertension"] * 10 +
    ["Asthma"] * 9 +
    ["Diabetes"] * 6 +
    ["Flu"] * 6 +
    ["Covid-19"] * 8
)
# Pad to N
while len(diagnosis_pool) < N:
    diagnosis_pool.append(random.choice(["Hypertension", "Asthma", "Diabetes", "Flu", "Covid-19"]))
random.shuffle(diagnosis_pool)

# --- Treatment type distribution (from table) ---
# Counseling=22, Medication=16, Physical Therapy=19, Surgery=21
treatment_pool = (
    ["Counseling"] * 22 +
    ["Medication"] * 16 +
    ["Physical Therapy"] * 19 +
    ["Surgery"] * 21
)
random.shuffle(treatment_pool)

# --- Age group distribution (from donut chart) ---
# Adult=37, Child=7, Senior=34
age_group_pool = ["Adult"] * 37 + ["Child"] * 7 + ["Senior"] * 34
random.shuffle(age_group_pool)

# --- Month distribution (from trend chart) ---
months = ["June", "February", "April", "August", "October",
          "July", "January", "September", "November", "May", "December", "March"]
month_weights = [11, 10, 10, 11, 10, 5, 10, 7, 10, 10, 2, 2]
month_pool = []
for m, w in zip(months, month_weights):
    month_pool.extend([m] * w)
random.shuffle(month_pool)

# --- Generate patient records ---
records = []
for i in range(N):
    patient_id = f"P{1001 + i}"
    age_group = age_group_pool[i]

    if age_group == "Child":
        age = random.randint(5, 17)
        gender = random.choice(["Male", "Female"])
    elif age_group == "Adult":
        age = random.randint(18, 59)
        gender = random.choice(["Male", "Female"])
    else:  # Senior
        age = random.randint(60, 90)
        gender = random.choice(["Male", "Female"])

    diagnosis = diagnosis_pool[i]
    treatment = treatment_pool[i]
    month = month_pool[i]

    # Recovery rating: avg 5.68, range 1-10
    if treatment == "Surgery":
        recovery = round(np.random.normal(6.3, 1.2), 1)
    elif treatment == "Counseling":
        recovery = round(np.random.normal(5.5, 1.0), 1)
    elif treatment == "Physical Therapy":
        recovery = round(np.random.normal(5.8, 1.1), 1)
    else:
        recovery = round(np.random.normal(5.4, 1.3), 1)
    recovery = max(1.0, min(10.0, recovery))

    # Total bill: avg 10.51K
    if treatment == "Surgery":
        total_bill = round(np.random.normal(12500, 2000), 2)
    elif treatment == "Physical Therapy":
        total_bill = round(np.random.normal(11000, 1500), 2)
    elif treatment == "Counseling":
        total_bill = round(np.random.normal(10500, 1200), 2)
    else:
        total_bill = round(np.random.normal(9800, 1000), 2)
    total_bill = max(5000, total_bill)

    # Days in hospital: derive from daily cost avg 981.72
    days = round(total_bill / np.random.normal(981.72, 80))
    days = max(1, min(30, days))

    daily_cost = round(total_bill / days, 2)

    records.append({
        "PatientID": patient_id,
        "Age": age,
        "AgeGroup": age_group,
        "Gender": gender,
        "Diagnosis": diagnosis,
        "TreatmentType": treatment,
        "AdmissionMonth": month,
        "DaysInHospital": days,
        "TotalBill": total_bill,
        "DailyCost": daily_cost,
        "RecoveryRating": recovery
    })

df = pd.DataFrame(records)

# Verify KPIs match dashboard
print("=== KPI Verification ===")
print(f"Avg Total Bill:      ₹{df['TotalBill'].mean():.2f}  (target: ~10,510)")
print(f"Avg Daily Cost:      ₹{df['DailyCost'].mean():.2f}  (target: ~981.72)")
print(f"Avg Recovery Rating: {df['RecoveryRating'].mean():.2f}  (target: ~5.68)")
print(f"Avg Age:             {df['Age'].mean():.2f}  (target: ~53.67)")
print(f"Total Patients:      {len(df)}  (target: 78)")
print(f"\nAge Group Counts:\n{df['AgeGroup'].value_counts()}")
print(f"\nTreatment Type Counts:\n{df['TreatmentType'].value_counts()}")
print(f"\nDiagnosis Counts:\n{df['Diagnosis'].value_counts()}")

os.makedirs("data", exist_ok=True)
df.to_csv(f"data/{OUTPUT_PATH}", index=False)
print(f"\n✅ Dataset saved to data/{OUTPUT_PATH}")
