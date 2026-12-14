
import numpy as np
import pandas as pd

def calculate_power(voltage_v, current_a):
    """Return signed electrical power in watts."""
    return np.asarray(voltage_v, dtype=float) * np.asarray(current_a, dtype=float)

def integrate_discharge_energy_wh(time_s, voltage_v, current_a, positive_current_is_discharge=True):
    """Integrate discharge-only power in Wh using trapezoidal integration."""
    t = np.asarray(time_s, dtype=float)
    v = np.asarray(voltage_v, dtype=float)
    i = np.asarray(current_a, dtype=float)
    if not (len(t) == len(v) == len(i)) or len(t) < 2:
        raise ValueError("time, voltage and current must have equal lengths >= 2.")
    if np.any(np.diff(t) < 0):
        raise ValueError("time_s must be non-decreasing.")
    discharge_i = i if positive_current_is_discharge else -i
    p = np.maximum(v * discharge_i, 0.0)
    return float(np.trapz(p, t) / 3600.0)

def coulomb_count_soc(time_s, current_a, capacity_ah, initial_soc_pct=100.0,
                      positive_current_is_discharge=True):
    """Estimate SOC (%) by Coulomb counting; returns values clipped to [0, 100]."""
    t = np.asarray(time_s, dtype=float)
    i = np.asarray(current_a, dtype=float)
    if len(t) != len(i) or len(t) < 1:
        raise ValueError("time and current must have equal non-zero lengths.")
    if capacity_ah <= 0:
        raise ValueError("capacity_ah must be positive.")
    if not 0 <= initial_soc_pct <= 100:
        raise ValueError("initial_soc_pct must be between 0 and 100.")
    if np.any(np.diff(t) < 0):
        raise ValueError("time_s must be non-decreasing.")
    signed_i = i if positive_current_is_discharge else -i
    if len(t) == 1:
        delta_ah = np.array([0.0])
    else:
        dt = np.diff(t)
        avg_i = (signed_i[1:] + signed_i[:-1]) / 2.0
        delta_ah = np.concatenate([[0.0], np.cumsum(avg_i * dt / 3600.0)])
    soc = initial_soc_pct - 100.0 * delta_ah / capacity_ah
    return np.clip(soc, 0.0, 100.0)

def capacity_soh(measured_capacity_ah, reference_capacity_ah):
    """Return capacity-based SOH (%) for scalar or array input."""
    if reference_capacity_ah <= 0:
        raise ValueError("reference_capacity_ah must be positive.")
    measured = np.asarray(measured_capacity_ah, dtype=float)
    return 100.0 * measured / reference_capacity_ah

def add_calculated_columns(df, positive_current_is_discharge=True):
    """Return a copy with signed power and per-cycle Coulomb-counted SOC."""
    out = df.copy()
    out["power_w"] = calculate_power(out["voltage_v"], out["current_a"])
    out["soc_est_pct"] = np.nan
    for _, idx in out.groupby("cycle", sort=False).groups.items():
        part = out.loc[idx]
        # SOC is reset to 100% at the start of each displayed cycle.
        # This is a plotting assumption, not evidence that the cell began each
        # experiment at 100% SOC. Change it when a valid initial SOC is known.
        out.loc[idx, "soc_est_pct"] = coulomb_count_soc(
            part["time_s"].to_numpy(), part["current_a"].to_numpy(),
            capacity_ah=max(float(part["capacity_ah"].dropna().iloc[0])
                            if "capacity_ah" in part and part["capacity_ah"].notna().any()
                            else 1.0, 1e-9),
            initial_soc_pct=100.0,
            positive_current_is_discharge=positive_current_is_discharge
        )
    return out
