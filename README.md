# 🚦 AI Ticket Triage & Routing

Triage IT service-desk tickets the way a service-management team does — score each one for **severity, priority, SLA risk, and the queue it should route to**, with the owning team and a recommended next action — then validate the routing against a labelled gold set.

> **Live demo:** _add your Streamlit Cloud link here after deploy_
> **Built with:** Python · pandas · Streamlit · pytest — **rules-based, no external APIs, no keys; runs fully offline.**

---

## Why this exists

A service desk lives or dies on triage: a critical outage and a single-user password reset cannot sit in the same queue. This tool makes triage explicit and measurable — every ticket gets a transparent severity, an SLA clock, and a routing decision you can explain, and the engine is scored against a labelled set so you can trust it.

## What it does

- **Triages every ticket** into:
  - **Severity** (Critical / High / Medium / Low) from category, blast radius (affected users), and keywords (outage, breach, ransomware, …)
  - **Priority** (P1–P4) and an **SLA clock** (target hours per priority; flags *At risk* and *Breached*)
  - **Route** to the right queue — `CRITICAL_INCIDENT`, `SECURITY_REVIEW`, `NETWORK_SUPPORT`, `ACCESS_SUPPORT`, `DATA_REPORTING_SUPPORT`, `HARDWARE_SUPPORT`, `ONBOARDING`
  - **Owning team** and a **recommended next action**
- **Shows a routing dashboard** — KPI cards, severity mix, routing destinations, and a colour-coded, filterable queue.
- **Evaluates itself** — routing is scored against a labelled gold set (the bundled sample scores 24/24).
- **Works on your own data** — upload a CSV with `subject, category, description, affected_users, created_hours_ago`.

## Screenshots

![AI Ticket Triage & Routing — overview](screenshots/01-overview.png)

Premium dark layout: KPIs, severity mix (critical → low), routing destinations, and a colour-coded triaged queue with SLA flags.

## Quickstart

```bash
git clone https://github.com/adeebansar/AI-Ticket-Triage-Routing.git
cd AI-Ticket-Triage-Routing

python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

Regenerate the sample tickets (optional): `python sample_data/generate_tickets.py`

## Testing

```bash
python -m pytest -q
```

The triage engine is tested against the labelled gold set (routing accuracy) and on its severity, routing, and SLA rules; a smoke test boots the Streamlit app.

## How it's built

```
app.py                 # Streamlit dashboard (premium dark UI)
triage.py              # Rules-based triage engine (pure functions)
sample_data/           # Synthetic labelled ticket set + generator
tests/                 # Engine tests (gold-set + rules) + app smoke test
```

The engine is rules-based and separated from the UI: every decision is transparent and explainable (no black-box model, no API key), and the same engine can power a CLI or a scheduled job.

## License

MIT — see [LICENSE](LICENSE).
