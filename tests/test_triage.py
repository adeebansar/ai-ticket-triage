"""Tests for the ticket-triage engine, including the gold-set evaluation."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import triage

SAMPLE = ROOT / "sample_data" / "tickets.csv"


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(SAMPLE)


def test_engine_matches_gold_set(df):
    ev = triage.evaluate_routing(df)
    assert ev["scored"] == 24
    assert ev["correct"] == 24
    assert ev["accuracy"] == 100.0


def test_severity_rules():
    assert triage.severity("Outage", 500, "system down unavailable") == "Critical"
    assert triage.severity("Security", 1, "ransomware encrypted") == "Critical"
    assert triage.severity("Network", 8, "vpn timeout") == "Medium"
    assert triage.severity("Access", 1, "forgot password") == "Low"
    assert triage.severity("Hardware", 15, "printer offline") == "High"


def test_routing_rules():
    assert triage.route("Security", "phishing", "High") == "SECURITY_REVIEW"
    assert triage.route("Network", "wifi down", "Critical") == "CRITICAL_INCIDENT"
    assert triage.route("Access", "lost access", "High") == "ACCESS_SUPPORT"
    assert triage.route("Reporting", "etl failed", "Medium") == "DATA_REPORTING_SUPPORT"


def test_sla_status():
    assert triage.sla_status("P1", 2) == "Breached"    # target 1h
    assert triage.sla_status("P3", 20) == "At risk"     # target 24h, 0.75 * 24 = 18
    assert triage.sla_status("P3", 5) == "On track"


def test_classify_shape():
    out = triage.classify({"category": "Outage", "subject": "down",
                           "description": "system down", "affected_users": 300,
                           "created_hours_ago": 0.5})
    assert out["severity"] == "Critical"
    assert out["priority"] == "P1"
    assert out["route"] == "CRITICAL_INCIDENT"
    assert out["owner"] == "Incident Commander"
    assert out["next_action"]


def test_empty_dataframe_raises():
    with pytest.raises(ValueError):
        triage.triage_frame(pd.DataFrame())
