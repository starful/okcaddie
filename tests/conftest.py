import pytest


@pytest.fixture(autouse=True)
def _isolated_click_log(tmp_path, monkeypatch):
    """/go/ redirects append to WORK_ROOT/data/affiliate_clicks.jsonl; keep tests away from the real one."""
    monkeypatch.setenv("WORK_ROOT", str(tmp_path))
