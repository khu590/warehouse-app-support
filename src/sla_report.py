"""SLA and recurrence report from a ServiceNow-style incident export."""
import csv, sys, datetime as dt
from collections import Counter, defaultdict

SLA_HOURS = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}

def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def hours(r):
    p = lambda s: dt.datetime.fromisoformat(s)
    return (p(r["resolved_at"]) - p(r["opened_at"])).total_seconds() / 3600

def report(rows):
    by_pri = defaultdict(lambda: [0, 0])
    for r in rows:
        met = hours(r) <= SLA_HOURS[r["priority"]]
        by_pri[r["priority"]][0] += met
        by_pri[r["priority"]][1] += 1
    sla = {k: round(100 * m / t, 1) for k, (m, t) in sorted(by_pri.items())}
    breaches = [r["number"] for r in rows if hours(r) > SLA_HOURS[r["priority"]]]
    top = Counter(r["category"] for r in rows).most_common(3)
    return {"sla_met_pct": sla, "breaches": len(breaches), "top_categories": top}

if __name__ == "__main__":
    print(report(load(sys.argv[1] if len(sys.argv) > 1 else "data/incidents.csv")))
