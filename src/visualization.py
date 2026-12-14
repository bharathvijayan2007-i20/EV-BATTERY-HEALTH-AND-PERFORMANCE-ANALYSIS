
import plotly.express as px

def time_series_figure(df, y, title, y_label):
    fig = px.line(df, x="time_s", y=y, color="cycle", title=title,
                  labels={"time_s": "Time (s)", y: y_label, "cycle": "Cycle"})
    fig.update_layout(legend_title_text="Cycle")
    return fig

def capacity_figure(capacity_df):
    fig = px.line(capacity_df, x="cycle", y="capacity_ah", markers=True,
                  title="Measured discharge capacity vs cycle",
                  labels={"cycle": "Cycle", "capacity_ah": "Capacity (Ah)"})
    return fig

def soh_figure(capacity_df):
    fig = px.line(capacity_df, x="cycle", y="soh_pct", markers=True,
                  title="Capacity-based state of health",
                  labels={"cycle": "Cycle", "soh_pct": "SOH (%)"})
    return fig
