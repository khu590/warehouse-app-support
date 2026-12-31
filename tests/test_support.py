import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import generate_data, health_check, change_runner, sla_report

def test_health_checks_find_planted_faults(tmp_path):
    db = generate_data.build_db(tmp_path / "w.db")
    r = health_check.run(db)
    assert len(r["totes_on_inactive_location"]) == 3
    assert r["totes_on_unknown_location"] == ["T00150"]

def test_change_commits_when_count_matches(tmp_path):
    db = generate_data.build_db(tmp_path / "w.db")
    ok, n = change_runner.run_change(db, "CHG1", "SELECT * FROM totes WHERE location='CONV-B07'",
        "UPDATE totes SET location='CONV-A01' WHERE location='CONV-B07'", 3, tmp_path / "a.log")
    assert ok and n == 3
    assert health_check.run(db)["totes_on_inactive_location"] == []

def test_change_rolls_back_when_count_wrong(tmp_path):
    db = generate_data.build_db(tmp_path / "w.db")
    ok, _ = change_runner.run_change(db, "CHG2", "SELECT * FROM totes",
        "UPDATE totes SET location='CONV-A01'", 3, tmp_path / "a.log")
    assert not ok
    assert len(health_check.run(db)["totes_on_inactive_location"]) == 3

def test_sla_report(tmp_path):
    rows = sla_report.load(generate_data.build_incidents(tmp_path / "i.csv"))
    rep = sla_report.report(rows)
    assert set(rep["sla_met_pct"]) <= {"P1", "P2", "P3", "P4"}
    assert rep["breaches"] > 0
