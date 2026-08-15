"""
Generates a synthetic batch-record dataset for the SPC dashboard.
This is simulated data (not from any real process) built with a fixed
random seed so results are reproducible.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

N_BATCHES = 5200
PARAMETERS = [
    "pH", "Temperature_C", "DO_percent", "Agitation_RPM",
    "Osmolality_mOsm", "Viable_Cell_Density", "Lactate_gL", "Titer_gL",
]

# baseline mean/std per parameter, chosen to be process-plausible
BASELINE = {
    "pH": (7.00, 0.05),
    "Temperature_C": (37.0, 0.2),
    "DO_percent": (40.0, 2.0),
    "Agitation_RPM": (150.0, 3.0),
    "Osmolality_mOsm": (320.0, 8.0),
    "Viable_Cell_Density": (8.0, 0.6),
    "Lactate_gL": (1.5, 0.2),
    "Titer_gL": (3.2, 0.25),
}

dates = pd.date_range("2025-01-01", periods=N_BATCHES, freq="6h")
data = {"batch_id": [f"B{i:05d}" for i in range(N_BATCHES)], "timestamp": dates}

for param, (mean, std) in BASELINE.items():
    series = rng.normal(mean, std, N_BATCHES)
    data[param] = series

df = pd.DataFrame(data)

# Inject a handful of realistic drift/shift/spike excursions so the
# detection logic has something real to find (and so the count of
# excursions reported in the README is not hand-picked).
def inject_drift(col, start, length, total_shift_in_std):
    std = BASELINE[col][1]
    ramp = np.linspace(0, total_shift_in_std * std, length)
    df.loc[start:start + length - 1, col] += ramp

def inject_spike(col, idx, shift_in_std):
    std = BASELINE[col][1]
    df.loc[idx, col] += shift_in_std * std

rng_events = np.random.default_rng(7)
inject_drift("pH", 800, 40, 6)
inject_drift("Temperature_C", 2100, 30, 5)
inject_drift("DO_percent", 3400, 50, -6)
inject_drift("Lactate_gL", 4600, 25, 7)
for col, idx, shift in [
    ("Titer_gL", 150, -5), ("Titer_gL", 3900, 5),
    ("Agitation_RPM", 900, 6), ("Agitation_RPM", 2600, -6),
    ("Osmolality_mOsm", 1700, 7), ("Osmolality_mOsm", 4900, -5),
    ("Viable_Cell_Density", 500, -6), ("Viable_Cell_Density", 3100, 6),
]:
    inject_spike(col, idx, shift)

df.to_csv("batch_records.csv", index=False)
print(f"Wrote batch_records.csv with {len(df)} rows and {len(PARAMETERS)} parameters")
