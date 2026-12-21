# Data drift — Lab 5

Reproduce from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r drift/requirements.txt
python drift/drift_report.py
```

Open `reports/drift_report.html` locally; the CI workflow also publishes the
HTML and JSON in its `lab5-drift-report` artifact. The simulation uses the
existing Lab 3 training CSV (1,200 rows), samples 500 requests with seed 7,
shortens tenure, raises prices, and shifts some contracts to month-to-month.

## Observed results from Evidently 0.7.23

| Feature | Distance | Threshold | Drift |
|---|---:|---:|---|
| tenure_months | 0.9807 (Wasserstein, normalized) | 0.1 | yes |
| monthly_charges | 0.4512 (Wasserstein, normalized) | 0.1 | yes |
| contract | 0.1079 (Jensen-Shannon) | 0.1 | yes |
| internet_service | 0.0177 (Jensen-Shannon) | 0.1 | no |
| support_calls | 0.0361 (Jensen-Shannon) | 0.1 | no |

Three of five features (60%) drifted, above the preset's 50% dataset-level
threshold. This is synthetic covariate drift, not measured production traffic
or proof of declining accuracy. In production, first verify the schema and data
collection, investigate pricing/customer mix, obtain labels and compare model
performance by slice; retrain and gate a challenger only if performance justifies it.
