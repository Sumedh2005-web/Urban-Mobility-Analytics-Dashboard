import os
import streamlit as st
import pandas as pd

from src.data_loader import load_datasets, normalize
from src.metrics import compute_joined, compute_route_aggregates
from src.visuals import bar_on_time_by_route


st.title("Route Analytics")

data_dir = st.session_state.get("data_dir") or os.path.join(os.path.dirname(__file__), "..", "data")
frames = normalize(load_datasets(data_dir))
# uploaded overrides
if "uploaded_planned_df" in st.session_state:
	frames["planned"] = frames["planned"] if frames.get("planned") is not None else st.session_state["uploaded_planned_df"]
if "uploaded_optimized_df" in st.session_state:
	frames["optimized"] = frames["optimized"] if frames.get("optimized") is not None else st.session_state["uploaded_optimized_df"]
if "uploaded_actual_df" in st.session_state:
	frames["actual"] = frames["actual"] if frames.get("actual") is not None else st.session_state["uploaded_actual_df"]
joined = compute_joined(frames.get("planned"), frames.get("optimized"), frames.get("actual"))

if joined.empty:
	st.info("No data loaded. Add CSVs to data folder or set path in Home page.")
	st.stop()

# derive delay for visuals if possible
if "scheduled_departure" in joined and "actual_departure" in joined:
	joined["dep_delay_min"] = (joined["actual_departure"] - joined["scheduled_departure"]).dt.total_seconds() / 60.0

routes = sorted([r for r in joined["route_id"].dropna().unique()]) if "route_id" in joined else []
selected_routes = st.multiselect("Filter routes", options=routes, default=routes)

filtered = joined[joined["route_id"].isin(selected_routes)] if selected_routes else joined

agg = compute_route_aggregates(filtered)
st.download_button("Download route aggregates", data=agg.to_csv(index=False), file_name="route_aggregates.csv")
st.subheader("Route-level performance")
st.dataframe(agg)

fig = bar_on_time_by_route(filtered)
if fig is not None:
	st.plotly_chart(fig, use_container_width=True)
else:
	st.caption("Provide actual and scheduled departure to see on-time bars.")


