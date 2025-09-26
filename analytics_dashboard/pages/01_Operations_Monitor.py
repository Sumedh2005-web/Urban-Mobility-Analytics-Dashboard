import os
import streamlit as st
import pandas as pd

from src.data_loader import load_datasets, normalize, validate_required_columns
from src.metrics import compute_joined, compute_kpis
from src.visuals import timeseries_delay


st.title("Operations Monitor")

data_dir = st.session_state.get("data_dir") or os.path.join(os.path.dirname(__file__), "..", "data")
frames = normalize(load_datasets(data_dir))
# uploaded overrides
if "uploaded_planned_df" in st.session_state:
	frames["planned"] = frames["planned"] if frames.get("planned") is not None else st.session_state["uploaded_planned_df"]
if "uploaded_optimized_df" in st.session_state:
	frames["optimized"] = frames["optimized"] if frames.get("optimized") is not None else st.session_state["uploaded_optimized_df"]
if "uploaded_actual_df" in st.session_state:
	frames["actual"] = frames["actual"] if frames.get("actual") is not None else st.session_state["uploaded_actual_df"]
missing = validate_required_columns(frames)

if missing:
	with st.expander("Missing required columns detected", expanded=False):
		for name, cols in missing.items():
			st.warning(f"{name}: missing {cols}")

joined = compute_joined(frames.get("planned"), frames.get("optimized"), frames.get("actual"))

if joined.empty:
	st.info("No data loaded. Add CSVs to data folder or set path in Home page.")
	st.stop()

# derive delay for visuals
if "scheduled_departure" in joined and "actual_departure" in joined:
	joined["dep_delay_min"] = (joined["actual_departure"] - joined["scheduled_departure"]).dt.total_seconds() / 60.0

filters, metrics_col, chart_col = st.columns([1, 1, 2])
with metrics_col:
	kpis = compute_kpis(joined)
	st.metric("Trips", kpis["n_trips"]) 
	st.metric("Avg departure delay (min)", kpis["avg_departure_delay_min"]) 
	st.metric("On-time (%)", kpis["on_time_pct"]) 
	st.metric("Avg load factor", kpis["avg_load_factor"]) 

with chart_col:
	fig = timeseries_delay(joined)
	if fig is not None:
		st.plotly_chart(fig, use_container_width=True)
	else:
		st.caption("Provide actual and scheduled departure to see delay time series.")

with filters:
	st.subheader("Filters")
	routes = sorted([r for r in joined["route_id"].dropna().unique()]) if "route_id" in joined else []
	selected_routes = st.multiselect("Routes", options=routes, default=routes)
	if selected_routes and "route_id" in joined:
		joined = joined[joined["route_id"].isin(selected_routes)]
	min_date = joined["scheduled_departure"].min() if "scheduled_departure" in joined else None
	max_date = joined["scheduled_departure"].max() if "scheduled_departure" in joined else None
	if min_date is not None and max_date is not None:
		start, end = st.date_input("Date range", value=(min_date.date(), max_date.date()))
		mask = (joined["scheduled_departure"].dt.date >= start) & (joined["scheduled_departure"].dt.date <= end)
		joined = joined[mask]
	st.download_button("Download filtered CSV", data=joined.to_csv(index=False), file_name="operations_filtered.csv")

with st.expander("Sample of joined data"):
	st.dataframe(joined.head(200))


