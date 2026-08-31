# RazorRecover AI Data Directory

Contains the dataset generation engine and raw CSV data outputs.

## Directory Structure

```text
data/
├── generate_dataset.py     # Deterministic synthetic data generator script
└── raw/                    # Output directory for generated CSV datasets
    ├── customers.csv       # Customer profiles & risk tiers (1,200 rows)
    ├── subscriptions.csv   # Active/Halted subscriptions (1,066 rows)
    ├── payments.csv        # Successful & failed payments (10,500 rows)
    └── revenue_cases.csv   # Dunning recovery cases (2,027 rows)
```

## How to Regenerate Data

```bash
python data/generate_dataset.py
```

For detailed schema documentation, distributions, and assumptions, see [docs/DATASET.md](file:///c:/Users/nagabushanam/OneDrive/Documents/New%20folder%20(2)/ai%20razor%20pay/docs/DATASET.md).
