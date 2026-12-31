"""Build a sample warehouse database (orders, totes, conveyor locations) and a
ServiceNow-style incident export. All data is synthetic."""
import csv, random, sqlite3, datetime as dt
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
random.seed(7)

def build_db(path=DATA / "wms.db"):
    DATA.mkdir(exist_ok=True)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    con.executescript("""
    CREATE TABLE orders(order_id TEXT PRIMARY KEY, status TEXT, created_at TEXT);
    CREATE TABLE totes(tote_id TEXT PRIMARY KEY, order_id TEXT, location TEXT, updated_at TEXT);
    CREATE TABLE locations(location TEXT PRIMARY KEY, zone TEXT, active INTEGER);
    """)
    locs = [(f"CONV-{z}{i:02d}", z, 1) for z in "ABC" for i in range(1, 11)]
    con.executemany("INSERT INTO locations VALUES (?,?,?)", locs)
    base = dt.datetime(2026, 12, 1, 6)
    for n in range(1, 201):
        oid = f"ORD{n:05d}"
        status = random.choice(["PICKING", "PACKED", "SHIPPED", "SHIPPED", "SHIPPED"])
        con.execute("INSERT INTO orders VALUES (?,?,?)", (oid, status, str(base + dt.timedelta(minutes=7 * n))))
        loc = random.choice([l for l in locs if l[0] != "CONV-B07"])[0]
        con.execute("INSERT INTO totes VALUES (?,?,?,?)", (f"T{n:05d}", oid, loc, str(base + dt.timedelta(minutes=7 * n + 30))))
    # planted faults: stuck totes on an inactive location, totes on shipped orders still on conveyor
    con.execute("UPDATE locations SET active=0 WHERE location='CONV-B07'")
    con.execute("UPDATE totes SET location='CONV-B07' WHERE tote_id IN ('T00011','T00042','T00077')")
    con.execute("UPDATE totes SET location='GHOST-01' WHERE tote_id='T00150'")
    con.commit()
    con.close()
    return path

def build_incidents(path=DATA / "incidents.csv", n=120):
    DATA.mkdir(exist_ok=True)
    cats = ["Conveyor stoppage", "Tote stuck", "Label printer", "WCS interface", "Order not released", "Scanner"]
    sla_h = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}
    start = dt.datetime(2026, 12, 1)
    rows = []
    for i in range(1, n + 1):
        pri = random.choices(list(sla_h), weights=[1, 3, 6, 4])[0]
        opened = start + dt.timedelta(hours=random.randint(0, 24 * 28))
        hrs = random.uniform(0.2, sla_h[pri] * 1.6)
        rows.append({"number": f"INC{100000 + i}", "priority": pri, "category": random.choice(cats),
                     "opened_at": opened.isoformat(sep=" ", timespec="minutes"),
                     "resolved_at": (opened + dt.timedelta(hours=hrs)).isoformat(sep=" ", timespec="minutes"),
                     "assignment_group": random.choice(["L2 App Support", "WCS Team", "Site IT"])})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)
    return path

if __name__ == "__main__":
    print(build_db(), build_incidents())
