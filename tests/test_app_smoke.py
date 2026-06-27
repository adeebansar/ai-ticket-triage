"""Smoke test: the Streamlit app boots and renders on the sample queue."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_app_boots_on_sample():
    at = AppTest.from_file(str(APP)).run(timeout=60)
    assert not at.exception, f"App raised: {at.exception}"
    assert any("Triage" in str(m.value) for m in at.markdown)
