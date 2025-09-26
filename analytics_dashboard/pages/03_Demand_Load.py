import os
import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_loader import load_datasets, normalize
from src.metrics import compute_joined


st.title("Demand & Load")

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

if "capacity" in joined and "ridership" in joined:
	joined["load_factor"] = (joined["ridership"].astype(float)) / (joined["capacity"].replace(0, pd.NA).astype(float))

st.subheader("Load factor by route")
if "route_id" in joined and "load_factor" in joined:
	agg = joined.groupby("route_id")["load_factor"].mean().reset_index()
	agg["load_factor"] = agg["load_factor"].round(2)
	fig = px.bar(agg, x="route_id", y="load_factor", title="Average Load Factor by Route")
	st.plotly_chart(fig, use_container_width=True)
	st.download_button("Download demand sample", data=joined.to_csv(index=False), file_name="demand_sample.csv")
else:
	st.caption("Provide capacity and ridership columns to compute load factor.")

with st.expander("Sample demand records"):
	cols = [c for c in ["trip_id", "route_id", "stop_id", "ridership", "capacity", "load_factor"] if c in joined]
	st.dataframe(joined[cols].head(200))


