"""Like records hold an IP address, so each one must carry the date Firestore deletes it (privacy policy: one year)."""
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock

import pytest

SRC = (Path(__file__).resolve().parents[1] / "app" / "reactions.py").read_text(encoding="utf-8")
FUNCS = SRC[SRC.index("def expire_at"):SRC.index("@reactions_bp.get")]
KEEP_DAYS = int(re.search(r"^KEEP_DAYS = (\d+)", SRC, re.M)[1])


def press(stored, new_type):
    db, firestore = MagicMock(), MagicMock()
    firestore.Increment = lambda n: n
    doc = db.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value
    doc.exists = stored is not None
    doc.to_dict.return_value = {"type": stored}
    scope = {"datetime": datetime, "timedelta": timedelta, "timezone": timezone, "firestore": firestore, "KEEP_DAYS": KEEP_DAYS}
    exec(FUNCS, scope)
    scope["sync_process_reaction"](db, "site", "slug", "1_2_3_4", new_type)
    return db.batch.return_value


def about_a_year(data):
    return abs(data["expire_at"] - datetime.now(timezone.utc) - timedelta(days=365)) < timedelta(minutes=1)


@pytest.mark.parametrize("stored, method", [(None, "set"), ("dislike", "update")])
def test_new_and_changed_reactions_expire_in_a_year(stored, method):
    data = getattr(press(stored, "like"), method).call_args_list[0].args[1]
    assert data["type"] == "like" and about_a_year(data)


def test_totals_never_expire():
    totals = press(None, "like").set.call_args_list[-1].args[1]
    assert totals == {"likes_count": 1, "dislikes_count": 0}


def test_pressing_again_deletes_the_record():
    assert press("like", "like").delete.called
