Transit Ops & Optimization Dashboard

Quick start
1. Create a Python 3.10+ venv.
2. Install requirements: `pip install -r requirements.txt`.
3. Run: `streamlit run app.py`.

Data schema (CSV files in `analytics_dashboard/data`):
- planned.csv: trip_id, route_id, stop_id, scheduled_arrival, scheduled_departure, capacity
- optimized.csv: trip_id, route_id, stop_id, opt_arrival, opt_departure, bus_assignment
- actual.csv: trip_id, route_id, stop_id, actual_arrival, actual_departure, ridership

Datetime columns should be ISO 8601. The app coerces them when reading.

Integration with Public-Transport-System-Optimization
- Route Optimization: export optimized schedules to `optimized.csv` with `opt_arrival`/`opt_departure` and `trip_id`/`route_id`/`stop_id` keys.
- Dynamic Timetable: export planned baseline to `planned.csv`.
- Actuals: use GTFS-RT or synthetic data to populate `actual.csv`.

KPIs shown
- Trips count, average departure delay, on-time percentage (±5 min), average load factor.

Pages
- Operations Monitor: overview KPIs and delay timeseries.
- Route Analytics: per-route aggregates and on-time bar chart.
- Demand & Load: load factor by route and sample table.


