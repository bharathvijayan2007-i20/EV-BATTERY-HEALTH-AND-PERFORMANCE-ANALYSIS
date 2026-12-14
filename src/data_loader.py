
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = ["time_s", "voltage_v", "current_a", "temperature_c", "cycle"]

def load_battery_csv(source) -> pd.DataFrame:
    """Load and validate a battery time-series CSV from a path or file-like object."""
    df = pd.read_csv(source)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}")

    for col in REQUIRED_COLUMNS + (["capacity_ah"] if "capacity_ah" in df.columns else []):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=REQUIRED_COLUMNS).copy()
    if df.empty:
        raise ValueError("No valid rows remain after removing missing required values.")
    if (df["voltage_v"] < 0).any():
        raise ValueError("Voltage contains negative values; inspect source units/data.")
    if (df["temperature_c"] < -100).any() or (df["temperature_c"] > 250).any():
        raise ValueError("Temperature values are outside the broad plausibility range.")
    df["cycle"] = df["cycle"].astype(int)
    df = df.sort_values(["cycle", "time_s"]).reset_index(drop=True)
    return df
