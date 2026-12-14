
import streamlit as st
import pandas as pd
from src.data_loader import load_battery_csv
from src.battery_calculations import add_calculated_columns
from src.degradation_analysis import cycle_capacity_table
from src.visualization import time_series_figure, capacity_figure, soh_figure

st.set_page_config(page_title="EV Battery Health Analysis", layout="wide")
st.title("EV Battery Health and Performance Analysis")
st.caption("Educational analysis of lithium-ion battery time-series data.")

st.warning(
    "The default file is synthetic demonstration data, not NASA experimental data. "
    "Upload a validated processed dataset before drawing research conclusions."
)

uploaded = st.file_uploader("Upload processed battery CSV", type=["csv"])
source = uploaded if uploaded is not None else "data/sample_battery_data.csv"

try:
    df = load_battery_csv(source)
except Exception as exc:
    st.error(f"Could not load data: {exc}")
    st.stop()

with st.sidebar:
    st.header("Analysis settings")
    positive_discharge = st.checkbox("Positive current means discharge", value=True)
    if "capacity_ah" in df.columns and df["capacity_ah"].notna().any():
        default_ref = float(df.dropna(subset=["capacity_ah"]).groupby("cycle")["capacity_ah"].median().iloc[0])
    else:
        default_ref = 2.0
    reference_capacity = st.number_input("Reference capacity (Ah)", min_value=0.001,
                                         value=max(default_ref, 0.001), step=0.1)
    selected_cycles = st.multiselect("Cycles to display", sorted(df["cycle"].unique().tolist()),
                                     default=sorted(df["cycle"].unique().tolist())[-min(5, df["cycle"].nunique()):])

filtered = df[df["cycle"].isin(selected_cycles)].copy()
if filtered.empty:
    st.info("Select at least one cycle.")
    st.stop()

enriched = add_calculated_columns(filtered, positive_current_is_discharge=positive_discharge)
capacity_df = cycle_capacity_table(df, reference_capacity_ah=reference_capacity)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{len(df):,}")
c2.metric("Cycles", f"{df['cycle'].nunique():,}")
c3.metric("Mean voltage", f"{df['voltage_v'].mean():.2f} V")
c4.metric("Maximum temperature", f"{df['temperature_c'].max():.1f} °C")

st.subheader("Time-series performance")
tab1, tab2, tab3, tab4 = st.tabs(["Voltage", "Current", "Temperature", "Estimated SOC"])
with tab1:
    st.plotly_chart(time_series_figure(enriched, "voltage_v", "Voltage vs time", "Voltage (V)"), use_container_width=True)
with tab2:
    st.plotly_chart(time_series_figure(enriched, "current_a", "Current vs time", "Current (A)"), use_container_width=True)
with tab3:
    st.plotly_chart(time_series_figure(enriched, "temperature_c", "Temperature vs time", "Temperature (°C)"), use_container_width=True)
with tab4:
    st.plotly_chart(time_series_figure(enriched, "soc_est_pct", "Coulomb-counted SOC estimate", "Estimated SOC (%)"), use_container_width=True)
    st.caption("For display, SOC is reset to 100% at the start of each cycle. This is an explicit simplifying assumption, not measured SOC.")

st.subheader("Capacity degradation")
if capacity_df.empty:
    st.info("No measured capacity_ah column found. Capacity fade and capacity-based SOH cannot be calculated.")
else:
    a, b = st.columns(2)
    with a:
        st.plotly_chart(capacity_figure(capacity_df), use_container_width=True)
    with b:
        st.plotly_chart(soh_figure(capacity_df), use_container_width=True)
    st.dataframe(capacity_df, use_container_width=True)

st.subheader("Data preview")
st.dataframe(df.head(100), use_container_width=True)
st.download_button("Download loaded data as CSV", df.to_csv(index=False), "battery_data.csv", "text/csv")
