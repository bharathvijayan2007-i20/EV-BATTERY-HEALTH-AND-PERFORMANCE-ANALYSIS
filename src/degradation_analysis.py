
import pandas as pd
from .battery_calculations import capacity_soh

def cycle_capacity_table(df, reference_capacity_ah=None):
    """Return one row per cycle with median reported capacity and optional SOH."""
    if "capacity_ah" not in df.columns:
        return pd.DataFrame(columns=["cycle", "capacity_ah", "soh_pct"])
    result = (df.dropna(subset=["capacity_ah"])
                .groupby("cycle", as_index=False)["capacity_ah"].median())
    if result.empty:
        result["soh_pct"] = pd.Series(dtype=float)
        return result
    ref = reference_capacity_ah or float(result["capacity_ah"].iloc[0])
    result["soh_pct"] = capacity_soh(result["capacity_ah"], ref)
    return result
