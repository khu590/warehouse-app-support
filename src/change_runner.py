"""Run an approved data fix (UPDATE/INSERT/DELETE) the safe way:
back up the rows, check the expected row count, commit only if it matches,
otherwise roll back. Writes an audit line for the change record."""
import sqlite3, json, datetime as dt
from pathlib import Path

def run_change(db, change_id, select_sql, dml_sql, expected_rows, audit=Path("data/change_audit.log")):
    con = sqlite3.connect(db)
    con.isolation_level = None
    cur = con.cursor()
    cur.execute("BEGIN")
    before = cur.execute(select_sql).fetchall()
    cur.execute(dml_sql)
    changed = cur.rowcount
    ok = changed == expected_rows
    cur.execute("COMMIT" if ok else "ROLLBACK")
    con.close()
    audit.parent.mkdir(exist_ok=True)
    with open(audit, "a") as f:
        f.write(json.dumps({"change": change_id, "at": dt.datetime.now().isoformat(timespec="seconds"),
                            "expected": expected_rows, "changed": changed,
                            "result": "committed" if ok else "rolled back", "backup": before}) + "\n")
    return ok, changed
