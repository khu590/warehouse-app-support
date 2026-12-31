# Warehouse application support toolkit

A practice project for L2 application support in a warehouse setting. All data is synthetic.

What it does:

- `src/generate_data.py` builds a small warehouse database (orders, totes, conveyor locations) with planted faults, plus a ServiceNow-style incident export.
- `src/health_check.py` runs shift-start SQL checks (totes on inactive or unknown locations, orders with no tote) and prints a handover note.
- `src/change_runner.py` runs an approved UPDATE/INSERT/DELETE inside a transaction. It saves the affected rows first, commits only if the row count matches what the change record expects, and rolls back otherwise. Every run is written to an audit log.
- `src/sla_report.py` reports SLA met % by priority, breach count and the most common incident categories.
- `sql/fix_stuck_totes.sql` shows the same fix as a manual check, fix, verify script.

Run:

```
cd src && python generate_data.py && cd ..
python src/health_check.py
python src/sla_report.py
pytest -q
```

Sample output: 3 totes on an inactive conveyor location, 1 on an unknown location; P1 SLA met 38.5% on the random sample.

Not covered: real ServiceNow, AS400 (IBM i) or a real warehouse control system. These are simulated.
