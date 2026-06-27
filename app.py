"""AI Ticket Triage & Routing — Streamlit dashboard (premium dark theme).

Loads IT service-desk tickets (a bundled synthetic set, or your own CSV),
triages each one for severity, priority, SLA risk, and the queue it should
route to, and shows the result as a routing dashboard. The engine is rules-based
and runs fully offline — no API keys.

Security note: values derived from the uploaded file are rendered through native
Streamlit widgets or HTML-escaped; raw HTML is built from our own constants.
"""

from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import streamlit as st

import triage

SAMPLE = Path(__file__).with_name("sample_data") / "tickets.csv"

st.set_page_config(page_title="AI Ticket Triage & Routing", page_icon="🚦", layout="wide")

SEV_HEX = {"Critical": "#F26D6D", "High": "#F39B5A", "Medium": "#E5B567", "Low": "#5CC9A7"}
SLA_HEX = {"Breached": "#F26D6D", "At risk": "#F39B5A", "On track": "#5CC9A7"}
SEV_ORDER = ["Critical", "High", "Medium", "Low"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Fira+Sans:wght@300;400;500;600;700&family=Great+Vibes&display=swap');
:root{
  --bg:#0B0A08; --surface:rgba(255,255,255,.035); --surface-2:#16130E;
  --line:rgba(255,255,255,.08); --line-strong:rgba(255,255,255,.15);
  --text:#F4F1EA; --muted:#A39B8B; --dim:#6E665A;
  --gold:#E5B567; --crit:#F26D6D; --high:#F39B5A; --med:#E5B567; --low:#5CC9A7;
}
.stApp{ background:
  radial-gradient(1100px 520px at 10% -8%, rgba(229,181,103,.10), transparent 60%),
  radial-gradient(900px 480px at 100% 0%, rgba(242,109,109,.10), transparent 55%), var(--bg); }
html, body, [class*="css"], .stApp, .stMarkdown{ font-family:'Fira Sans', system-ui, sans-serif; }
.block-container{ padding-top:1.6rem; max-width:1240px; }
.mono{ font-family:'Fira Code', monospace; font-variant-numeric:tabular-nums; }
[data-testid="stHeader"], [data-testid="stToolbar"]{ display:none; }
.hero{ position:relative; border:1px solid var(--line); border-radius:20px; padding:1.7rem 1.9rem;
  margin-bottom:1.4rem; overflow:hidden;
  background:linear-gradient(135deg, rgba(242,109,109,.12) 0%, rgba(229,181,103,.10) 30%, rgba(11,10,8,.85) 100%); }
.hero::before{ content:""; position:absolute; left:0; top:0; bottom:0; width:3px;
  background:linear-gradient(180deg,var(--gold),var(--crit)); }
.hero .eyebrow{ color:var(--gold); font-size:.72rem; font-weight:600; letter-spacing:.22em; text-transform:uppercase; }
.hero h1{ margin:.35rem 0 0; font-size:1.78rem; font-weight:700; letter-spacing:-.02em; color:var(--text); }
.hero .meta{ margin-top:.45rem; color:var(--muted); font-size:.92rem; }
.card{ border:1px solid var(--line); border-radius:16px; padding:1rem 1.15rem; background:var(--surface);
  height:100%; transition:border-color .2s ease, transform .2s ease; backdrop-filter:blur(6px); }
.card:hover{ border-color:var(--line-strong); transform:translateY(-2px); }
.lbl{ font-size:.7rem; text-transform:uppercase; letter-spacing:.12em; color:var(--muted); font-weight:600; }
.val{ font-size:1.95rem; font-weight:700; line-height:1.05; margin-top:.3rem; font-family:'Fira Code',monospace; font-variant-numeric:tabular-nums; }
.sub{ color:var(--dim); font-size:.8rem; margin-top:.25rem; }
.section{ font-size:1.05rem; font-weight:600; color:var(--text); margin:.4rem 0 .5rem; }
.section .hint{ color:var(--dim); font-weight:400; font-size:.85rem; }
.bar-row{ display:flex; align-items:center; gap:10px; margin-bottom:9px; }
.bar-row .name{ flex:0 0 200px; font-size:13px; color:var(--text); }
.bar-track{ flex:1; height:9px; background:var(--surface-2); border-radius:999px; overflow:hidden; }
.bar-fill{ height:100%; }
.bar-row .num{ flex:0 0 30px; text-align:right; font-size:14px; font-weight:600; font-family:'Fira Code',monospace; }
.footer-sign{ margin-top:1.4rem; padding-top:1.1rem; border-top:1px solid var(--line);
  display:flex; align-items:flex-end; justify-content:space-between; flex-wrap:wrap; gap:.8rem; }
.footer-sign .meta-cap{ color:var(--dim); font-size:.8rem; max-width:60%; }
.sign-label{ color:var(--muted); font-size:.68rem; letter-spacing:.14em; text-transform:uppercase; text-align:right; }
.signature{ font-family:'Great Vibes', cursive; color:var(--gold); font-size:2.5rem; line-height:1;
  text-shadow:0 0 20px rgba(229,181,103,.28); text-align:right; }
hr{ border-color:var(--line) !important; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def load_tickets() -> tuple[pd.DataFrame, str]:
    st.sidebar.markdown("### Ticket source")
    choice = st.sidebar.radio(
        "source", ["Sample: 24 IT tickets", "Upload my own CSV"], label_visibility="collapsed")
    if choice.startswith("Sample"):
        return pd.read_csv(SAMPLE), "Sample service-desk queue"
    up = st.sidebar.file_uploader("Upload a tickets CSV", type=["csv"])
    if up is None:
        st.info("⬅️ Upload a CSV (with subject, category, description, affected_users, created_hours_ago), "
                "or switch to the sample queue.")
        st.stop()
    return pd.read_csv(up), up.name


def render_hero(source_label: str, triaged: pd.DataFrame) -> None:
    st.markdown(
        f"""<div class="hero"><div class="eyebrow">IT Service Desk · Severity · Routing</div>
        <h1>🚦 AI Ticket Triage &amp; Routing</h1>
        <div class="meta">Source <b style="color:var(--text)">{html.escape(source_label)}</b> ·
        <span class="mono">{len(triaged)}</span> tickets triaged · rules-based, runs offline</div></div>""",
        unsafe_allow_html=True)


def _metric(col, label, value, color, sub):
    col.markdown(
        f"""<div class="card"><div class="lbl">{label}</div>
        <div class="val" style="color:{color}">{value}</div><div class="sub">{sub}</div></div>""",
        unsafe_allow_html=True)


def render_kpis(triaged: pd.DataFrame, ev: dict) -> None:
    crit = int((triaged["severity"] == "Critical").sum())
    sla = int(triaged["sla_status"].isin(["Breached", "At risk"]).sum())
    acc = "n/a" if ev["accuracy"] is None else f"{ev['accuracy']:g}%"
    c1, c2, c3, c4 = st.columns(4)
    _metric(c1, "Tickets in queue", len(triaged), "var(--text)", "triaged this run")
    _metric(c2, "Critical (P1)", crit, "var(--crit)", "need an incident bridge")
    _metric(c3, "SLA at risk / breached", sla, "var(--high)", "approaching or past target")
    _metric(c4, "Routing accuracy", acc, "var(--low)", f"{ev['correct']}/{ev['scored']} vs labelled set")


def _bar_block(title, hint, items, color_for):
    st.markdown(f'<div class="section">{title} <span class="hint">— {hint}</span></div>', unsafe_allow_html=True)
    total = max(sum(n for _, n in items), 1)
    rows = "".join(
        f'<div class="bar-row"><span class="name">{html.escape(str(k))}</span>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{round(100*n/total)}%;background:{color_for(k)}"></div></div>'
        f'<span class="num mono" style="color:{color_for(k)}">{n}</span></div>'
        for k, n in items)
    st.markdown(rows, unsafe_allow_html=True)


def render_distributions(triaged: pd.DataFrame) -> None:
    left, right = st.columns(2)
    with left:
        sev_counts = [(s, int((triaged["severity"] == s).sum())) for s in SEV_ORDER]
        _bar_block("Severity mix", "critical to low", sev_counts, lambda k: SEV_HEX.get(k, "#888"))
    with right:
        rc = triaged["route"].value_counts()
        items = [(k, int(v)) for k, v in rc.items()]
        _bar_block("Routing destinations", "where tickets are sent", items, lambda k: "var(--gold)")


def render_queue(triaged: pd.DataFrame) -> None:
    st.markdown('<div class="section">Triaged queue '
                '<span class="hint">— filter in the sidebar; severity and SLA are colour-coded</span></div>',
                unsafe_allow_html=True)
    view = triaged.rename(columns={
        "ticket_id": "Ticket", "subject": "Subject", "category": "Category",
        "severity": "Severity", "priority": "Priority", "sla_status": "SLA",
        "route": "Route", "owner": "Owner", "next_action": "Recommended action",
    })[["Ticket", "Subject", "Category", "Severity", "Priority", "SLA", "Route", "Owner", "Recommended action"]]

    def _sev(v):
        return f"color:{SEV_HEX.get(v, '')}; font-weight:600"

    def _sla(v):
        return f"color:{SLA_HEX.get(v, '')}; font-weight:600"

    styler = view.style.map(_sev, subset=["Severity"]).map(_sla, subset=["SLA"])
    st.dataframe(styler, hide_index=True, use_container_width=True)


def main() -> None:
    df, source_label = load_tickets()
    try:
        triaged = triage.triage_frame(df)
        ev = triage.evaluate_routing(df)
    except Exception as exc:  # noqa: BLE001 — surface any failure to the user
        st.error(f"Could not triage this file: {exc}")
        st.stop()

    sev_pick = st.sidebar.multiselect("Severity", SEV_ORDER, default=SEV_ORDER)
    route_pick = st.sidebar.multiselect("Route", sorted(triaged["route"].unique()),
                                        default=sorted(triaged["route"].unique()))
    sla_pick = st.sidebar.multiselect("SLA status", ["Breached", "At risk", "On track"],
                                      default=["Breached", "At risk", "On track"])

    render_hero(source_label, triaged)
    render_kpis(triaged, ev)
    st.write("")
    render_distributions(triaged)
    st.divider()

    shown = triaged[
        triaged["severity"].isin(sev_pick)
        & triaged["route"].isin(route_pick)
        & triaged["sla_status"].isin(sla_pick)
    ]
    render_queue(shown)

    st.download_button("⬇️ Download triaged queue (CSV)", data=shown.to_csv(index=False),
                       file_name="triaged_tickets.csv", mime="text/csv")
    st.markdown(
        """<div class="footer-sign">
        <div class="meta-cap">Rules-based severity, SLA, and routing · validated against a labelled gold set · no external APIs.</div>
        <div><div class="sign-label">Built by</div><div class="signature">Adeeb Syed</div></div></div>""",
        unsafe_allow_html=True)


if __name__ == "__main__":
    main()
