"""
Individuals (I-MR) Shewhart control charts for each process parameter,
with Western Electric Zone-A/B/C rule based out-of-trend detection.

Control limits are computed from the data itself (mean +/- 3*sigma-hat,
where sigma-hat is derived from the average moving range, the standard
I-chart estimator) rather than from the known injection parameters, so
detection performance reflects the method, not the synthetic setup.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PARAMETERS = [
    "pH", "Temperature_C", "DO_percent", "Agitation_RPM",
    "Osmolality_mOsm", "Viable_Cell_Density", "Lactate_gL", "Titer_gL",
]

D2 = 1.128  # control chart constant for n=2 moving range


def i_mr_limits(series):
    mr = series.diff().abs().dropna()
    mr_bar = mr.mean()
    sigma_hat = mr_bar / D2
    center = series.mean()
    return center, sigma_hat


def flag_violations(series, center, sigma):
    """Western Electric rules 1-4 (approximate, using rolling windows)."""
    z = (series - center) / sigma
    flags = pd.Series(False, index=series.index)

    # Rule 1: single point beyond 3 sigma
    flags |= z.abs() > 3

    # Rule 2: 2 of 3 consecutive points beyond 2 sigma, same side
    beyond2_pos = (z > 2).astype(int)
    beyond2_neg = (z < -2).astype(int)
    flags |= (beyond2_pos.rolling(3).sum() >= 2)
    flags |= (beyond2_neg.rolling(3).sum() >= 2)

    # Rule 3: 4 of 5 consecutive points beyond 1 sigma, same side
    beyond1_pos = (z > 1).astype(int)
    beyond1_neg = (z < -1).astype(int)
    flags |= (beyond1_pos.rolling(5).sum() >= 4)
    flags |= (beyond1_neg.rolling(5).sum() >= 4)

    # Rule 4: 8 consecutive points on the same side of center (sustained shift)
    same_side_pos = (z > 0).astype(int)
    same_side_neg = (z < 0).astype(int)
    flags |= (same_side_pos.rolling(8).sum() >= 8)
    flags |= (same_side_neg.rolling(8).sum() >= 8)

    return flags.fillna(False)


def contiguous_events(flag_series):
    """Collapse a boolean flag series into contiguous flagged excursions."""
    events = 0
    in_event = False
    for v in flag_series:
        if v and not in_event:
            events += 1
            in_event = True
        elif not v:
            in_event = False
    return events


def main():
    df = pd.read_csv("batch_records.csv", parse_dates=["timestamp"])
    summary_rows = []
    total_points = 0
    total_flagged_points = 0
    total_events = 0

    fig, axes = plt.subplots(len(PARAMETERS), 1, figsize=(11, 3 * len(PARAMETERS)), sharex=True)

    for ax, param in zip(axes, PARAMETERS):
        series = df[param]
        center, sigma = i_mr_limits(series)
        ucl, lcl = center + 3 * sigma, center - 3 * sigma
        flags = flag_violations(series, center, sigma)
        n_events = contiguous_events(flags)

        total_points += len(series)
        total_flagged_points += int(flags.sum())
        total_events += n_events

        summary_rows.append({
            "parameter": param,
            "center": round(center, 4),
            "sigma_hat": round(sigma, 4),
            "UCL": round(ucl, 4),
            "LCL": round(lcl, 4),
            "flagged_points": int(flags.sum()),
            "flagged_events": n_events,
        })

        ax.plot(df["timestamp"], series, color="#3b6ea5", linewidth=0.6)
        ax.axhline(center, color="green", linewidth=1)
        ax.axhline(ucl, color="red", linestyle="--", linewidth=1)
        ax.axhline(lcl, color="red", linestyle="--", linewidth=1)
        ax.scatter(df.loc[flags, "timestamp"], series[flags], color="red", s=8, zorder=5)
        ax.set_ylabel(param, fontsize=8)

    axes[-1].set_xlabel("timestamp")
    fig.suptitle("I-MR Control Charts (8 process parameters)")
    fig.tight_layout()
    fig.savefig("control_charts.png", dpi=130)

    summary = pd.DataFrame(summary_rows)
    summary.to_csv("spc_summary.csv", index=False)

    review_effort_all_points = total_points * len(PARAMETERS)
    review_effort_flagged_only = total_flagged_points
    reduction_pct = 100 * (1 - review_effort_flagged_only / review_effort_all_points)

    print(summary.to_string(index=False))
    print(f"\nTotal batch-parameter observations: {review_effort_all_points}")
    print(f"Total flagged points: {total_flagged_points}")
    print(f"Total contiguous flagged excursions across all parameters: {total_events}")
    print(f"Manual-review-effort reduction if only flagged points are reviewed: {reduction_pct:.1f}%")


if __name__ == "__main__":
    main()
