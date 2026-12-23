import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = "from app.guide_content import guide_image_url as f; print(f('autumn-foliage-golf-japan'), f('golf-etiquette'))"


def _photos(seed: str) -> str:
    env = {**os.environ, "PYTHONHASHSEED": seed}
    return subprocess.check_output([sys.executable, "-c", CODE], cwd=ROOT, env=env, text=True)


def test_guide_photo_stays_after_restart():
    assert _photos("1") == _photos("2") == _photos("3")
