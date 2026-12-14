
# EV Battery Health and Performance Analysis

A Python-based engineering project for exploring lithium-ion battery ageing, estimating state of charge (SOC) and state of health (SOH), and visualising electrical and thermal performance.

> **Dataset note:** The project is designed to analyse the NASA Ames Prognostics Center of Excellence (PCoE) lithium-ion battery ageing dataset. The included CSV is **synthetic demonstration data** for testing the software only. It is not NASA data and must never be reported as experimental evidence.

## Project objectives

- Explore voltage, current, temperature, discharge capacity and cycle trends.
- Calculate electrical power and discharge energy from time-series measurements.
- Estimate SOC using Coulomb counting when a valid starting SOC and current convention are supplied.
- Estimate capacity-based SOH against a stated reference capacity.
- Examine capacity fade and cycle-to-cycle degradation.
- Present the results in an interactive Streamlit dashboard.
- Test the calculation functions and document assumptions and limitations.

## Repository layout

```text
.
├── app.py
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md
│   ├── raw/                 # Keep downloaded source files out of Git
│   ├── processed/           # Put converted CSV files here
│   └── sample_battery_data.csv
├── docs/
│   ├── methodology.md
│   ├── system_architecture.md
│   └── results_template.md
├── notebooks/
│   └── 01_battery_data_exploration.ipynb
├── outputs/
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── battery_calculations.py
│   ├── data_loader.py
│   ├── degradation_analysis.py
│   ├── nasa_converter.py
│   └── visualization.py
└── tests/
    ├── test_calculations.py
    └── test_data_loader.py
```

## Quick start (Windows)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```powershell
   streamlit run app.py
   ```

The dashboard starts with the synthetic demonstration CSV. Upload a correctly formatted processed CSV to analyse another dataset.

## Google Colab

Upload the repository ZIP to Colab and extract it, or clone your GitHub repository:

```python
!git clone https://github.com/YOUR-USERNAME/EV-Battery-Health-and-Performance-Analysis.git
%cd EV-Battery-Health-and-Performance-Analysis
!pip install -r requirements.txt
```

Run the notebook in `notebooks/`. Streamlit is best run locally or deployed through Streamlit Community Cloud.

## CSV format

The analysis pipeline expects one row per time sample, with these columns:

| Column | Unit | Required |
|---|---:|---|
| `time_s` | seconds | Yes |
| `voltage_v` | volts | Yes |
| `current_a` | amperes | Yes |
| `temperature_c` | °C | Yes |
| `cycle` | cycle number | Yes |
| `capacity_ah` | ampere-hours | Optional |

`capacity_ah`, when present, should contain the measured discharge capacity for that cycle (repeated on rows of the same cycle is acceptable). Do not confuse nominal cell capacity with measured capacity.

## NASA dataset workflow

1. Obtain the NASA PCoE lithium-ion battery ageing dataset from the official NASA Open Data Portal / NASA PCoE repository. See `data/README.md`.
2. Place downloaded `.mat` files in `data/raw/` (these files are excluded from Git).
3. Inspect the source structure and convert supported files:

   ```powershell
   python -m src.nasa_converter --input data/raw/B0005.mat --output data/processed/B0005.csv
   ```

4. Review the converter output and confirm the columns, units, cycle labels, and current sign convention before using it.
5. Upload the processed CSV to the dashboard.

NASA files contain laboratory cell ageing experiments, not full vehicle-pack telemetry. Preserve cell identity and test conditions when comparing cells.

## Engineering definitions

- **Instantaneous electrical power:** `P = V × I`. Its sign depends on the dataset's current convention.
- **Discharge energy:** numerical integration of positive discharge power over time. The code assumes positive current means discharge for this calculation; reverse the sign if your source uses the opposite convention.
- **Coulomb-counted SOC:** `SOC(t) = SOC(0) - (1 / Q) ∫ I(t) dt` when positive current means discharge. This is an estimate and is sensitive to initial SOC, current offset, sampling gaps and usable capacity.
- **Capacity-based SOH:** `SOH (%) = measured discharge capacity / reference capacity × 100`. State clearly how the reference capacity was selected.

## Important limitations

- SOC from Coulomb counting drifts and is not a substitute for a calibrated BMS.
- Capacity-based SOH is only as reliable as the capacity measurement and reference capacity.
- Temperature and test conditions affect measured capacity and ageing.
- The NASA cells are laboratory test articles; findings should not be presented as direct validation of a complete EV battery pack.
- This project is an educational analysis tool, not a safety monitor or certified battery-management system.
- Machine learning is intentionally not included in the core workflow. Add it only after validating data preparation and engineering calculations.

## Tests

```powershell
python -m pytest
```

## GitHub workflow

```powershell
git add .
git commit -m "Add EV battery analysis project"
git push
```

Do not commit `.venv/`, raw NASA files, or large generated outputs. See `.gitignore`.

## Suggested project report chapters

1. Abstract
2. Introduction and problem statement
3. Objectives and scope
4. Lithium-ion battery fundamentals
5. Dataset and experimental conditions
6. Methodology and equations
7. Software architecture
8. Results and discussion
9. Limitations
10. Conclusion and future scope
11. References
