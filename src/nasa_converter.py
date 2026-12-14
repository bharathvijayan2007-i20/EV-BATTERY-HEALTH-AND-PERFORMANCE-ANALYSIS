
"""Best-effort converter for common NASA PCoE battery .mat structures.

Always inspect the resulting CSV against the source documentation. MATLAB
structures vary between releases and this converter intentionally fails rather
than guessing when it cannot identify a supported cycle structure.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat

def _as_dict(value):
    if isinstance(value, dict):
        return value
    if hasattr(value, "_fieldnames"):
        return {name: getattr(value, name) for name in value._fieldnames}
    return None

def _find_battery_dict(mat):
    for key, value in mat.items():
        if key.startswith("__"):
            continue
        d = _as_dict(value)
        if d and "cycle" in d:
            return d
        if isinstance(value, np.ndarray):
            for item in value.flat:
                d = _as_dict(item)
                if d and "cycle" in d:
                    return d
    raise ValueError("Could not locate a MATLAB structure containing a 'cycle' field.")

def _to_mapping(value):
    d = _as_dict(value)
    if d is not None:
        return d
    if isinstance(value, np.ndarray) and value.size == 1:
        return _to_mapping(value.item())
    return {}

def convert_nasa_mat(input_path, output_path):
    mat = loadmat(input_path, simplify_cells=True)
    battery = _find_battery_dict(mat)
    cycles = np.atleast_1d(battery["cycle"])
    rows = []
    for cycle_number, cycle_obj in enumerate(cycles, start=1):
        cyc = _to_mapping(cycle_obj)
        if not cyc:
            continue
        cycle_type = str(cyc.get("type", ""))
        data = _to_mapping(cyc.get("data", {}))
        if cycle_type.lower() != "discharge" and not data:
            continue
        time = np.asarray(data.get("Time", []), dtype=float).reshape(-1)
        voltage = np.asarray(data.get("Voltage_measured", []), dtype=float).reshape(-1)
        current = np.asarray(data.get("Current_measured", []), dtype=float).reshape(-1)
        temp = np.asarray(data.get("Temperature_measured", []), dtype=float).reshape(-1)
        n = min(map(len, [time, voltage, current, temp])) if all(
            len(x) for x in [time, voltage, current, temp]) else 0
        if n < 2:
            continue
        # NASA discharge current is commonly negative. Convert it so positive
        # current represents discharge, matching this project's convention.
        current = -current[:n]
        time = time[:n]
        capacity = data.get("Capacity", np.nan)
        try:
            capacity = float(np.asarray(capacity).reshape(-1)[0])
        except (TypeError, ValueError, IndexError):
            capacity = np.nan
        for j in range(n):
            rows.append({
                "time_s": float(time[j]),
                "voltage_v": float(voltage[j]),
                "current_a": float(current[j]),
                "temperature_c": float(temp[j]),
                "cycle": cycle_number,
                "capacity_ah": capacity
            })
    if not rows:
        raise ValueError("No usable time-series rows found. Inspect the .mat structure and documentation.")
    out = pd.DataFrame(rows)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output_path, index=False)
    return out

def main():
    parser = argparse.ArgumentParser(description="Convert a NASA battery .mat file to project CSV format.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    df = convert_nasa_mat(args.input, args.output)
    print(f"Wrote {len(df)} rows across {df['cycle'].nunique()} cycles to {args.output}")
    print("Check current sign, cycle labels, units and capacity values against NASA documentation.")

if __name__ == "__main__":
    main()
