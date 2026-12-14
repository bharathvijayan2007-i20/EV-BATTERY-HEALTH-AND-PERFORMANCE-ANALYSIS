
# Dataset instructions

## Recommended source

Use the NASA Ames Prognostics Center of Excellence (PCoE) lithium-ion battery ageing dataset. Find it through NASA's official Open Data Portal or the NASA PCoE data repository. Search for **“Li-ion Battery Aging Datasets”** and read the dataset documentation accompanying the download.

The commonly used files include B0005, B0006, B0007 and B0018. Check the documentation for each cell's test conditions; do not assume that all cells were tested identically.

## Local folder use

- `raw/`: original downloaded `.mat` files. These are excluded from Git.
- `processed/`: converted CSV files. These are excluded by default; selectively publish only if permitted by the dataset terms and project rules.
- `sample_battery_data.csv`: synthetic data generated only to test the dashboard and code.

## Data integrity checklist

Before reporting results, record:
- dataset title, source URL and access date;
- battery/cell identifier;
- temperature and test conditions;
- cycle numbering and cycle type;
- voltage and current units;
- current sign convention;
- capacity definition and units;
- any rows excluded and why.

Never describe the included sample CSV as NASA experimental data.
