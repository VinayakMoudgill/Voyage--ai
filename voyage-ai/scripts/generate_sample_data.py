#!/usr/bin/env python3
"""
Generate example traveller behavior CSV for Voyage AI.
Usage: python scripts/generate_sample_data.py [--rows 2000] [--out data/sample_travellers.csv]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd


FEATURES = [
    "trip_frequency",
    "avg_booking_value",
    "destination_diversity",
    "avg_session_duration",
    "search_count",
    "booking_lead_time",
    "cancellation_rate",
    "device_usage_ratio",
    "seasonal_travel_score",
]


def main():
    ap = argparse.ArgumentParser(description="Generate sample traveller CSV")
    ap.add_argument("--rows", type=int, default=2000, help="Number of rows")
    ap.add_argument("--out", type=str, default="data/sample_travellers.csv", help="Output path")
    ap.add_argument("--seed", type=int, default=42, help="Random seed")
    args = ap.parse_args()
    np.random.seed(args.seed)

    n = args.rows
    # Slightly varied distributions to create natural clusters
    df = pd.DataFrame({
        "trip_frequency": np.random.exponential(2.5, n) + 0.5,
        "avg_booking_value": np.random.lognormal(6.5, 1.2, n),
        "destination_diversity": np.random.beta(2, 2, n),
        "avg_session_duration": np.random.exponential(400, n) + 60,
        "search_count": np.random.poisson(18, n) + 1,
        "booking_lead_time": np.random.exponential(25, n) + 1,
        "cancellation_rate": np.clip(np.random.beta(1, 12, n), 0, 1),
        "device_usage_ratio": np.clip(np.random.beta(2, 1.5, n), 0, 1),
        "seasonal_travel_score": np.clip(np.random.beta(2, 2, n), 0, 1),
    })
    # Inject a few missing values (optional)
    for col in ["avg_booking_value", "search_count"]:
        idx = np.random.choice(n, size=max(1, n // 50), replace=False)
        df.loc[idx, col] = np.nan
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {out} with {len(df)} rows and columns: {list(df.columns)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
