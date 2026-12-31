"""Shift-start health checks on the warehouse database, printed as a handover note."""
import sqlite3, sys
from pathlib import Path

CHECKS = {
    "totes_on_inactive_location": "SELECT t.tote_id FROM totes t JOIN locations l USING(location) WHERE l.active=0",
    "totes_on_unknown_location": "SELECT t.tote_id FROM totes t LEFT JOIN locations l USING(location) WHERE l.location IS NULL",
    "orders_without_tote": "SELECT o.order_id FROM orders o LEFT JOIN totes t USING(order_id) WHERE t.tote_id IS NULL",
}

def run(db):
    con = sqlite3.connect(db)
    out = {k: [r[0] for r in con.execute(q)] for k, q in CHECKS.items()}
    con.close()
    return out

def handover(results):
    lines = ["Shift handover: warehouse system checks"]
    for k, ids in results.items():
        lines.append(f"- {k}: {len(ids)}" + (f" ({', '.join(ids[:5])})" if ids else ""))
    return "\n".join(lines)

if __name__ == "__main__":
    print(handover(run(sys.argv[1] if len(sys.argv) > 1 else "data/wms.db")))
