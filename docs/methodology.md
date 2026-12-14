
# Methodology

## 1. Data preparation
The input is a time-series CSV with time (s), voltage (V), current (A), temperature (°C), cycle number and optionally measured discharge capacity (Ah). Rows are sorted by cycle and time. Missing or non-numeric required values are rejected.

## 2. Electrical performance
Instantaneous power is calculated as `P = V × I`. Energy is estimated by trapezoidal integration of power over time. The current sign convention must be checked first. The implementation treats positive current as discharge and integrates only positive discharge power.

## 3. State of charge
Coulomb counting uses:
`SOC(t) = SOC(0) - 100 × ∫ I(t)dt / (3600 × Q_Ah)`.
It is only meaningful when the initial SOC, capacity and current sign convention are known. SOC is clipped to 0–100% for display; clipping can hide accumulated estimation error and should be discussed.

## 4. State of health
Capacity-based SOH is:
`SOH(%) = 100 × Q_measured / Q_reference`.
Use a documented reference capacity, such as the first valid measured discharge capacity for the same cell under comparable conditions. Do not silently mix cells or test conditions.

## 5. Degradation
Capacity fade is visualised as measured capacity versus cycle. A simple linear fit may be shown as a descriptive trend, not a guaranteed lifetime prediction.

## 6. Validation
Unit tests check the mathematical functions on small known inputs. For real analysis, additionally compare converted values with the original NASA documentation and inspect selected cycles manually.
