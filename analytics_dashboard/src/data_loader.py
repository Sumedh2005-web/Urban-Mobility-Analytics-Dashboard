import os
from typing import Dict, Optional

import pandas as pd


REQUIRED_COLUMNS = {
	"planned": [
		"trip_id",
		"route_id",
		"stop_id",
		"scheduled_arrival",
		"scheduled_departure",
		"capacity",
	],
	"optimized": [
		"trip_id",
		"route_id",
		"stop_id",
		"opt_arrival",
		"opt_departure",
		"bus_assignment",
	],
	"actual": [
		"trip_id",
		"route_id",
		"stop_id",
		"actual_arrival",
		"actual_departure",
		"ridership",
	],
}


def _read_csv_safe(path: str) -> Optional[pd.DataFrame]:
	if not os.path.isfile(path):
		return None
	df = pd.read_csv(path)
	return df


def load_datasets(data_dir: str) -> Dict[str, Optional[pd.DataFrame]]:
	files = {
		"planned": os.path.join(data_dir, "planned.csv"),
		"optimized": os.path.join(data_dir, "optimized.csv"),
		"actual": os.path.join(data_dir, "actual.csv"),
	}

	frames = {name: _read_csv_safe(path) for name, path in files.items()}
	return frames


def coerce_datetime_columns(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
	copy = df.copy()
	for c in cols:
		if c in copy.columns:
			copy[c] = pd.to_datetime(copy[c], errors="coerce")
	return copy


def normalize(frames: Dict[str, Optional[pd.DataFrame]]) -> Dict[str, Optional[pd.DataFrame]]:
	normalized: Dict[str, Optional[pd.DataFrame]] = {}
	if frames.get("planned") is not None:
		p = frames["planned"]
		p = coerce_datetime_columns(p, ["scheduled_arrival", "scheduled_departure"])
		normalized["planned"] = p
	else:
		normalized["planned"] = None

	if frames.get("optimized") is not None:
		o = frames["optimized"]
		o = coerce_datetime_columns(o, ["opt_arrival", "opt_departure"])
		normalized["optimized"] = o
	else:
		normalized["optimized"] = None

	if frames.get("actual") is not None:
		a = frames["actual"]
		a = coerce_datetime_columns(a, ["actual_arrival", "actual_departure"])
		normalized["actual"] = a
	else:
		normalized["actual"] = None

	return normalized


def validate_required_columns(frames: Dict[str, Optional[pd.DataFrame]]) -> Dict[str, list[str]]:
	missing: Dict[str, list[str]] = {}
	for name, df in frames.items():
		if df is None:
			continue
		required = set(REQUIRED_COLUMNS.get(name, []))
		missing_cols = [c for c in required if c not in df.columns]
		if missing_cols:
			missing[name] = missing_cols
	return missing


