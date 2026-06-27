"""Generate a synthetic IT service-desk ticket set with a labelled gold route.

Each ticket carries an `expected_route` — the queue a human analyst would assign.
The triage engine is then scored against this gold set (see tests + the
dashboard's evaluation view). Deterministic: no randomness.

Run:  python sample_data/generate_tickets.py
"""

from __future__ import annotations

import csv
from pathlib import Path

OUTPUT = Path(__file__).with_name("tickets.csv")
HEADER = ["ticket_id", "subject", "category", "description",
          "affected_users", "created_hours_ago", "reported_by", "expected_route"]

TICKETS = [
    ("T-1001", "Payment portal is down", "Outage", "Customers report the payment portal is unavailable and system down for everyone.", 500, 0.5, "NOC", "CRITICAL_INCIDENT"),
    ("T-1002", "Suspected phishing email", "Security", "User received a phishing email and clicked the link.", 1, 2, "End user", "SECURITY_REVIEW"),
    ("T-1003", "Ransomware alert on file server", "Security", "Antivirus flagged ransomware; files appear encrypted.", 30, 0.2, "SOC", "SECURITY_REVIEW"),
    ("T-1004", "VPN keeps disconnecting", "Network", "Remote team reports VPN timeout and frequent drops.", 8, 3, "Team lead", "NETWORK_SUPPORT"),
    ("T-1005", "Locked out of account", "Access", "Single user cannot log in after a password change.", 1, 1, "End user", "ACCESS_SUPPORT"),
    ("T-1006", "New hire needs system access", "Access", "Provision application access for a new joiner.", 1, 5, "HR", "ACCESS_SUPPORT"),
    ("T-1007", "Sales dashboard shows wrong numbers", "Reporting", "Power BI report figures do not match finance.", 3, 6, "Analyst", "DATA_REPORTING_SUPPORT"),
    ("T-1008", "Laptop will not power on", "Hardware", "Device appears dead and will not boot.", 1, 8, "End user", "HARDWARE_SUPPORT"),
    ("T-1009", "Set up workstation for new analyst", "Onboarding", "Onboarding: prepare equipment and accounts.", 1, 10, "Manager", "ONBOARDING"),
    ("T-1010", "Office wifi outage on 3rd floor", "Network", "Wifi is down and unavailable for the floor.", 40, 1, "Facilities", "CRITICAL_INCIDENT"),
    ("T-1011", "Unauthorized access attempt", "Security", "Multiple failed logins flagged as unauthorized.", 1, 0.5, "SOC", "SECURITY_REVIEW"),
    ("T-1012", "Team cannot access shared drive", "Access", "Twelve users lost access to the shared drive.", 12, 2, "Team lead", "ACCESS_SUPPORT"),
    ("T-1013", "Monthly KPI export failing", "Reporting", "The ETL job failed and the report is missing.", 5, 20, "Finance", "DATA_REPORTING_SUPPORT"),
    ("T-1014", "Monitor flickering", "Hardware", "Single user reports a flickering display.", 1, 30, "End user", "HARDWARE_SUPPORT"),
    ("T-1015", "Email service unavailable", "Outage", "Exchange is down and unavailable for everyone.", 800, 0.3, "NOC", "CRITICAL_INCIDENT"),
    ("T-1016", "Slow internet across the branch", "Network", "Network is very slow for the whole branch site.", 60, 2, "Branch lead", "CRITICAL_INCIDENT"),
    ("T-1017", "Password reset needed", "Access", "User forgot their password and needs a reset.", 1, 0.2, "End user", "ACCESS_SUPPORT"),
    ("T-1018", "Possible data leak in export", "Security", "A shared report may contain a data leak.", 1, 1, "Analyst", "SECURITY_REVIEW"),
    ("T-1019", "Dashboard not refreshing", "Reporting", "The Tableau extract is stale and not refreshing.", 4, 50, "Ops", "DATA_REPORTING_SUPPORT"),
    ("T-1020", "Shared printer offline on floor 2", "Hardware", "The shared printer is offline for the team.", 15, 4, "Office admin", "HARDWARE_SUPPORT"),
    ("T-1021", "Offboard departing employee", "Onboarding", "Revoke access and collect equipment for a leaver.", 1, 12, "HR", "ONBOARDING"),
    ("T-1022", "DNS resolution failures", "Network", "Users cannot resolve internal hostnames.", 25, 1, "Network", "NETWORK_SUPPORT"),
    ("T-1023", "MFA not sending codes", "Access", "MFA codes are not being received by users.", 20, 0.8, "Service desk", "ACCESS_SUPPORT"),
    ("T-1024", "Malware detected on laptop", "Security", "Endpoint protection flagged malware on a laptop.", 1, 3, "SOC", "SECURITY_REVIEW"),
]


def write_csv() -> Path:
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(TICKETS)
    return OUTPUT


if __name__ == "__main__":
    path = write_csv()
    routes = {}
    for t in TICKETS:
        routes[t[-1]] = routes.get(t[-1], 0) + 1
    print(f"Wrote {path} ({len(TICKETS)} tickets)")
    for r, n in sorted(routes.items()):
        print(f"  {r}: {n}")
