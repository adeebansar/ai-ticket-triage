"""IT service-desk ticket triage engine.

Transparent, rules-based triage: each ticket is classified for severity,
priority, SLA risk, the queue it should route to, the owning team, and a
recommended next action. Pure functions — easy to test and to explain in an
interview (no black-box model, no API key, runs fully offline).
"""

from __future__ import annotations

import pandas as pd

CRIT_KW = ("breach", "ransomware", "compromised", "data leak", "leak", "encrypted")
OUTAGE_KW = ("outage", "system down", " down", "unavailable", "not working for everyone")
SEC_KW = ("phishing", "malware", "unauthorized", "suspicious", "spoof")

SEV_PRIORITY = {"Critical": "P1", "High": "P2", "Medium": "P3", "Low": "P4"}
SLA_HOURS = {"P1": 1, "P2": 4, "P3": 24, "P4": 72}
ROUTE_BY_CAT = {
    "Network": "NETWORK_SUPPORT",
    "Access": "ACCESS_SUPPORT",
    "Reporting": "DATA_REPORTING_SUPPORT",
    "Hardware": "HARDWARE_SUPPORT",
    "Onboarding": "ONBOARDING",
}
OWNER = {
    "CRITICAL_INCIDENT": "Incident Commander",
    "SECURITY_REVIEW": "Security Operations",
    "NETWORK_SUPPORT": "Network Team",
    "ACCESS_SUPPORT": "Access Management",
    "DATA_REPORTING_SUPPORT": "BI & Reporting",
    "HARDWARE_SUPPORT": "Desktop Support",
    "ONBOARDING": "IT Onboarding",
    "GENERAL_SUPPORT": "Service Desk",
}
ACTION = {
    "CRITICAL_INCIDENT": "Open a major-incident bridge, page on-call, and notify stakeholders.",
    "SECURITY_REVIEW": "Contain the account/host, preserve evidence, and engage security on-call.",
    "NETWORK_SUPPORT": "Check link/VPN status and recent network changes; assign to network queue.",
    "ACCESS_SUPPORT": "Verify identity and entitlements; reset or re-provision access.",
    "DATA_REPORTING_SUPPORT": "Validate the data source and refresh; assign to BI/reporting.",
    "HARDWARE_SUPPORT": "Triage the device; arrange repair or swap via desktop support.",
    "ONBOARDING": "Run the onboarding/offboarding checklist; provision or revoke accounts and equipment.",
    "GENERAL_SUPPORT": "Acknowledge, gather details, and assign to the service desk.",
}


def _has(text: str, words) -> bool:
    t = " " + str(text).lower() + " "
    return any(w in t for w in words)


def severity(category: str, affected_users: int, text: str) -> str:
    if _has(text, CRIT_KW):
        return "Critical"
    if category == "Outage" or _has(text, OUTAGE_KW) or affected_users >= 50:
        return "Critical"
    if category == "Security" or _has(text, SEC_KW) or affected_users >= 10:
        return "High"
    if affected_users >= 2:
        return "Medium"
    return "Low"


def route(category: str, text: str, sev: str) -> str:
    if category == "Security" or _has(text, SEC_KW) or _has(text, CRIT_KW):
        return "SECURITY_REVIEW"
    if sev == "Critical" or category == "Outage":
        return "CRITICAL_INCIDENT"
    return ROUTE_BY_CAT.get(category, "GENERAL_SUPPORT")


def sla_status(priority: str, hours_open: float) -> str:
    target = SLA_HOURS[priority]
    if hours_open >= target:
        return "Breached"
    if hours_open >= 0.75 * target:
        return "At risk"
    return "On track"


def classify(ticket: dict) -> dict:
    """Triage a single ticket dict (category, affected_users, hours_open, text)."""
    category = str(ticket.get("category", "")).strip()
    text = f"{ticket.get('subject', '')} {ticket.get('description', '')}"
    users = int(float(ticket.get("affected_users", 1) or 1))
    hours = float(ticket.get("created_hours_ago", 0) or 0)

    sev = severity(category, users, text)
    pri = SEV_PRIORITY[sev]
    rte = route(category, text, sev)
    return {
        "severity": sev,
        "priority": pri,
        "sla_target_h": SLA_HOURS[pri],
        "sla_status": sla_status(pri, hours),
        "route": rte,
        "owner": OWNER[rte],
        "next_action": ACTION[rte],
    }


def triage_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Triage every row; returns a new frame with the triage columns appended."""
    if df is None or df.empty:
        raise ValueError("No tickets to triage: the dataset is empty.")
    results = [classify(row) for row in df.to_dict("records")]
    return pd.concat([df.reset_index(drop=True), pd.DataFrame(results)], axis=1)


def evaluate_routing(df: pd.DataFrame) -> dict:
    """Compare engine routing against the labelled 'expected_route' gold column."""
    if "expected_route" not in df.columns:
        return {"scored": 0, "correct": 0, "accuracy": None}
    triaged = triage_frame(df)
    correct = int((triaged["route"] == triaged["expected_route"]).sum())
    scored = int(len(triaged))
    return {"scored": scored, "correct": correct, "accuracy": round(100 * correct / scored, 1)}
