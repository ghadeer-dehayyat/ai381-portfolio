from pathlib import Path

import numpy as np
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

FEATURES = ["tenure_months", "monthly_charges", "contract", "internet_service", "support_calls"]


def shifted_requests(ref: pd.DataFrame, n: int = 500, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cur = ref.sample(n, replace=True, random_state=seed).reset_index(drop=True)
    cur["tenure_months"] = (cur["tenure_months"] * 0.4).round().astype(int)               # newer customers
    cur["monthly_charges"] = (cur["monthly_charges"] * 1.25 + rng.normal(0, 5, n)).round(2)  # higher prices
    cur.loc[rng.random(n) < 0.3, "contract"] = "month-to-month"                           # fewer long contracts
    return cur


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ref = pd.read_csv(root / "labs/lab-03/data/churn_v1.csv")[FEATURES]
    current = shifted_requests(ref)
    snapshot = Report([DataDriftPreset()]).run(reference_data=ref, current_data=current)
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    snapshot.save_html(str(reports / "drift_report.html"))
    (reports / "drift_metrics.json").write_text(snapshot.json() + "\n")
    print(f"Reference: {len(ref)} records; current: {len(current)} shifted requests")
    print(f"Saved {reports / 'drift_report.html'} and drift_metrics.json")


if __name__ == "__main__":
    main()
