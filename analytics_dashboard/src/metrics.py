from __future__ import annotations

from typing import Dict, Optional

import pandas as pd


def compute_joined(planned: Optional[pd.DataFrame], optimized: Optional[pd.DataFrame], actual: Optional[pd.DataFrame]) -> pd.DataFrame:
	frames = []
	if planned is not None:
		p = planned.copy()
		p = p[[c for c in p.columns if c in {"trip_id", "route_id", "stop_id", "scheduled_arrival", "scheduled_departure", "capacity"}]]
		frames.append(("planned", p))
	if optimized is not None:
		o = optimized.copy()
		o = o[[c for c in o.columns if c in {"trip_id", "route_id", "stop_id", "opt_arrival", "opt_departure", "bus_assignment"}]]
		frames.append(("optimized", o))
	if actual is not None:
		a = actual.copy()
		a = a[[c for c in a.columns if c in {"trip_id", "route_id", "stop_id", "actual_arrival", "actual_departure", "ridership"}]]
		frames.append(("actual", a))

	if not frames:
		return pd.DataFrame()

	# progressive join on keys trip_id, route_id, stop_id
	base_name, base = frames[0]
	joined = base
	for name, df in frames[1:]:
		joined = joined.merge(df, on=["trip_id", "route_id", "stop_id"], how="outer", suffixes=("", f"_{name}"))
	return joined


def compute_kpis(joined: pd.DataFrame) -> Dict[str, float]:
	if joined.empty:
		return {"n_trips": 0, "avg_departure_delay_min": 0.0, "on_time_pct": 0.0, "avg_load_factor": 0.0}

	df = joined.copy()
	if "scheduled_departure" in df and "actual_departure" in df:
		df["dep_delay_min"] = (df["actual_departure"] - df["scheduled_departure"]).dt.total_seconds() / 60.0
	else:
		df["dep_delay_min"] = pd.NA

	if "capacity" in df and "ridership" in df:
		df["load_factor"] = (df["ridership"].astype(float)) / (df["capacity"].replace(0, pd.NA).astype(float))
	else:
		df["load_factor"] = pd.NA

	avg_delay = float(df["dep_delay_min"].dropna().mean()) if df["dep_delay_min"].notna().any() else 0.0
	on_time = float((df["dep_delay_min"].abs() <= 5).mean()) if df["dep_delay_min"].notna().any() else 0.0
	avg_load = float(df["load_factor"].dropna().mean()) if df["load_factor"].notna().any() else 0.0

	return {
		"n_trips": int(df.shape[0]),
		"avg_departure_delay_min": round(avg_delay, 2),
		"on_time_pct": round(on_time * 100, 1),
		"avg_load_factor": round(avg_load, 2),
	}


def compute_route_aggregates(joined: pd.DataFrame) -> pd.DataFrame:
	if joined.empty:
		return pd.DataFrame(columns=["route_id", "n_trips", "avg_delay_min", "on_time_pct", "avg_load_factor"])

	df = joined.copy()
	if "scheduled_departure" in df and "actual_departure" in df:
		df["dep_delay_min"] = (df["actual_departure"] - df["scheduled_departure"]).dt.total_seconds() / 60.0
	if "capacity" in df and "ridership" in df:
		df["load_factor"] = (df["ridership"].astype(float)) / (df["capacity"].replace(0, pd.NA).astype(float))

	agg = (
		df.groupby("route_id", dropna=False)
		.agg(
			n_trips=("trip_id", "count"),
			avg_delay_min=("dep_delay_min", "mean"),
			on_time_pct=("dep_delay_min", lambda s: (s.abs() <= 5).mean()),
			avg_load_factor=("load_factor", "mean"),
		)
		.reset_index()
	)
	agg["avg_delay_min"] = agg["avg_delay_min"].round(2)
	agg["on_time_pct"] = (agg["on_time_pct"] * 100).round(1)
	agg["avg_load_factor"] = agg["avg_load_factor"].round(2)
	return agg


