import os
import streamlit as st
import pandas as pd


st.set_page_config(
	page_title="Transit Ops & Optimization Dashboard",
	page_icon="🚌",
	layout="wide",
)


def ensure_data_dir() -> str:
	default_dir = os.path.join(os.path.dirname(__file__), "data")
	if not os.path.isdir(default_dir):
		os.makedirs(default_dir, exist_ok=True)
	return default_dir


with st.sidebar:
	st.markdown("**Data directory**")
	default_data_dir = ensure_data_dir()
	data_dir = st.text_input("Path to data folder", value=default_data_dir)
	st.session_state["data_dir"] = data_dir
	st.caption("Expected CSVs: planned.csv, optimized.csv, actual.csv. Or upload below.")

	st.divider()
	st.markdown("**Upload CSVs (optional)**")
	upload_planned = st.file_uploader("planned.csv", type=["csv"], key="upl_planned")
	upload_optimized = st.file_uploader("optimized.csv", type=["csv"], key="upl_optimized")
	upload_actual = st.file_uploader("actual.csv", type=["csv"], key="upl_actual")
	if st.button("Use uploaded files"):
		if upload_planned is not None:
			st.session_state["uploaded_planned_df"] = pd.read_csv(upload_planned)
		if upload_optimized is not None:
			st.session_state["uploaded_optimized_df"] = pd.read_csv(upload_optimized)
		if upload_actual is not None:
			st.session_state["uploaded_actual_df"] = pd.read_csv(upload_actual)
		st.success("Uploaded data applied. Open pages to explore.")

st.title("Transit Operations & Optimization")
st.markdown(
	"Use the pages in the left sidebar to explore operations, route analytics, and demand/load."
)

st.info("Tip: Use the sidebar to pick a data folder or upload CSVs per session.")


