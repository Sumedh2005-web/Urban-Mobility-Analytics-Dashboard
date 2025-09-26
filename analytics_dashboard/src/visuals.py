from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px


def timeseries_delay(df: pd.DataFrame) -> Optional[object]:
	if df.empty or "scheduled_departure" not in df or "dep_delay_min" not in df:
		return None
	work = df.dropna(subset=["scheduled_departure", "dep_delay_min"]).copy()
	work["hour"] = work["scheduled_departure"].dt.floor("H")
	agg = work.groupby("hour")["dep_delay_min"].mean().reset_index()
	fig = px.line(agg, x="hour", y="dep_delay_min", title="Average Departure Delay Over Time (min)")
	fig.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10))
	return fig


def bar_on_time_by_route(df: pd.DataFrame) -> Optional[object]:
	if df.empty or "route_id" not in df or "dep_delay_min" not in df:
		return None
	agg = (
		df.dropna(subset=["dep_delay_min"]) 
		.groupby("route_id")
		.apply(lambda g: (g["dep_delay_min"].abs() <= 5).mean())
		.reset_index(name="on_time_pct")
	)
	agg["on_time_pct"] = agg["on_time_pct"] * 100
	fig = px.bar(agg, x="route_id", y="on_time_pct", title="On-time Performance by Route (%)")
	fig.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10))
	return fig


