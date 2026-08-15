# Bioprocess SPC & Trending Dashboard

Statistical process control (SPC) analysis of simulated bioprocess batch
records. Builds Individuals (I-MR) Shewhart control charts for 8 process
parameters and flags out-of-trend points using the Western Electric zone
rules (1 point beyond 3σ, 2-of-3 beyond 2σ, 4-of-5 beyond 1σ, 8 consecutive
points on one side of center).

**Data is synthetic.** `generate_data.py` creates 5,200 simulated batch
records across 8 parameters (pH, temperature, DO%, agitation, osmolality,
viable cell density, lactate, titer) with a fixed random seed, and
deliberately injects a handful of drifts/spikes so the detection logic has
real excursions to find. It is not derived from any real manufacturing
process or employer's data.

## What it does

1. `generate_data.py` — writes `batch_records.csv`.
2. `spc_analysis.py` — computes control limits from the data itself
   (center ± 3·σ̂, with σ̂ estimated from the average moving range), applies
   the Western Electric rules, renders `control_charts.png`, and writes a
   per-parameter summary to `spc_summary.csv`.

## Results (from an actual run of this code)

| Parameter | Center | σ̂ | UCL | LCL | Flagged points | Flagged excursions |
|---|---|---|---|---|---|---|
| pH | 7.0001 | 0.0494 | 7.1482 | 6.8520 | 138 | 68 |
| Temperature_C | 37.0023 | 0.2034 | 37.6127 | 36.3920 | 117 | 65 |
| DO_percent | 39.9320 | 1.9740 | 45.8540 | 34.0100 | 135 | 56 |
| Agitation_RPM | 150.1389 | 3.0044 | 159.1521 | 141.1258 | 95 | 60 |
| Osmolality_mOsm | 320.2142 | 8.0173 | 344.2662 | 296.1623 | 73 | 46 |
| Viable_Cell_Density | 8.0075 | 0.6130 | 9.8465 | 6.1685 | 77 | 52 |
| Lactate_gL | 1.5041 | 0.1998 | 2.1036 | 0.9046 | 85 | 51 |
| Titer_gL | 3.1929 | 0.2548 | 3.9574 | 2.4284 | 86 | 54 |

- Total batch-parameter observations: 332,800
- Total flagged points: 806
- Total contiguous flagged excursions across all parameters: 452
- If a reviewer only had to look at flagged points instead of every
  observation, review volume drops from 332,800 to 806 points (99.8%
  fewer points to look at) — this is a property of how sparse the
  synthetic excursions are relative to total observations, not a general
  claim about real review workload.

Re-running `spc_analysis.py` on the checked-in `batch_records.csv` will
reproduce these exact numbers; regenerating the data with a different
seed will produce different (but similarly-derived) numbers.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py
python spc_analysis.py
```
