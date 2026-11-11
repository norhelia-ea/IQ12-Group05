"""Offline GPT-5.4 migration guards; never construct a live client."""
from pathlib import Path

from iq12.ai.model import GENERATION_MODEL, model_cache_key


def test_generation_deployment_is_exact_gpt54_and_cache_namespaced():
    assert GENERATION_MODEL == "gpt-5.4"
    assert model_cache_key("2026-11-10") == "2026-11-10|gpt-5.4"


def test_application_generation_paths_have_no_mini_fallback():
    root = Path(__file__).resolve().parents[1] / "backend" / "iq12" / "ai"
    application = [root / "service.py", root / "daily_tip.py", root / "reports.py"]
    assert all("gpt-5-mini" not in path.read_text() for path in application)
    assert all("GENERATION_MODEL" in path.read_text() for path in application)
