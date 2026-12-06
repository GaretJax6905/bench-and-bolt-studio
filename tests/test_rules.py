"""Checks for Tom's review notes: canonical statuses, shared next step, sort order."""

import sqlite3

import pytest

from benchbolt import create_app, store
from benchbolt.display import NEXT_STEPS, next_step

VALID = {"rider_label": "Rider 1", "bike_type": "road", "problem": "Gears slip.", "preferred_day": ""}


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "rules.db")
    store.init_db(path)
    return path


@pytest.mark.unit
@pytest.mark.parametrize("bad", ["Accepted", "PENDING_REVIEW", "Pending review", "booked"])
def test_database_rejects_non_canonical_status(db_path, bad):
    conn = sqlite3.connect(db_path)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO inquiries (rider_label, bike_type, problem, status) VALUES ('R', 'city', 'x', ?)",
            (bad,),
        )
    conn.close()


@pytest.mark.unit
def test_every_canonical_status_has_label_and_next_step():
    assert set(store.STATUSES) == set(store.STATUS_LABELS) == set(NEXT_STEPS)
    assert all(s == s.lower() for s in store.STATUSES)


@pytest.mark.unit
@pytest.mark.parametrize("status", store.STATUSES)
def test_next_step_never_promises_booking_or_price(status):
    text = next_step(status).lower()
    assert "booked" not in text and "appointment" not in text and "$" not in text


@pytest.mark.integration
def test_queue_and_request_page_use_same_next_step(db_path):
    client = create_app(db_path).test_client()
    location = client.post("/inquiries", data=VALID).headers["Location"]
    expected = next_step("pending_review")
    assert expected in client.get(location).get_data(as_text=True)
    assert expected in client.get("/queue").get_data(as_text=True)


@pytest.mark.integration
def test_queue_is_oldest_first(db_path):
    client = create_app(db_path).test_client()
    for label in ("First rider", "Second rider", "Third rider"):
        client.post("/inquiries", data={**VALID, "rider_label": label})
    page = client.get("/queue").get_data(as_text=True)
    assert page.index("First rider") < page.index("Second rider") < page.index("Third rider")
