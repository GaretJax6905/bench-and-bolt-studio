"""Slice A checks (owner: Tom). Story 1 Intake + Story 2 restart persistence."""

import pytest

from benchbolt import create_app, store
from benchbolt.validation import validate_inquiry

VALID = {
    "rider_label": "Rider 12",
    "bike_type": "city",
    "problem": "Rear brake squeals and the chain skips in third gear.",
    "preferred_day": "Tuesday",
}


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def client(db_path):
    return create_app(db_path).test_client()


# ---- unit: validator rules ------------------------------------------------

@pytest.mark.unit
def test_valid_inquiry_has_no_errors():
    data, errors = validate_inquiry(VALID)
    assert errors == []
    assert data["bike_type"] == "city"


@pytest.mark.unit
@pytest.mark.parametrize(
    ("field", "value", "message_part"),
    [
        ("problem", "", "can't be blank"),
        ("problem", "   ", "can't be blank"),
        ("problem", "x" * 241, "240"),
        ("bike_type", "unicycle", "city, road or other"),
        ("bike_type", "", "city, road or other"),
        ("preferred_day", "d" * 41, "40"),
        ("rider_label", "", "required"),
    ],
)
def test_invalid_field_is_reported(field, value, message_part):
    _, errors = validate_inquiry({**VALID, field: value})
    assert any(message_part in e for e in errors)


@pytest.mark.unit
def test_boundary_lengths_are_allowed():
    _, errors = validate_inquiry({**VALID, "problem": "x" * 240, "preferred_day": "d" * 40})
    assert errors == []


# ---- integration: real routes and real SQLite store -----------------------

@pytest.mark.integration
def test_valid_inquiry_is_saved_pending_and_appears_in_queue(client, db_path):
    resp = client.post("/inquiries", data=VALID)
    assert resp.status_code == 303
    receipt = client.get(resp.headers["Location"]).get_data(as_text=True)
    assert 'data-status="pending_review"' in receipt
    assert "Pending review" in receipt
    assert "not confirmed" in receipt  # preferred day is never shown as booked

    queue = client.get("/queue").get_data(as_text=True)
    assert "Rider 12" in queue
    assert VALID["problem"] in queue
    assert store.count_inquiries(db_path) == 1


@pytest.mark.integration
@pytest.mark.parametrize(
    "bad",
    [
        {**VALID, "problem": "   "},
        {**VALID, "bike_type": "unicycle"},
        {**VALID, "problem": "x" * 241},
    ],
)
def test_invalid_inquiry_creates_no_record(client, db_path, bad):
    resp = client.post("/inquiries", data=bad)
    assert resp.status_code == 400
    assert "Nothing was saved" in resp.get_data(as_text=True)
    assert store.count_inquiries(db_path) == 0


@pytest.mark.integration
def test_record_survives_app_restart(db_path):
    first = create_app(db_path).test_client()
    location = first.post("/inquiries", data=VALID).headers["Location"]

    restarted = create_app(db_path).test_client()  # new app instance, same store
    page = restarted.get(location).get_data(as_text=True)
    assert "Rider 12" in page
    assert VALID["problem"] in page
    assert 'data-status="pending_review"' in page


@pytest.mark.integration
def test_pages_say_who_they_are_for_and_save_points_to_queue(client):
    """Issue #3: a classmate couldn't tell which role they were playing or what 'Rider label' meant."""
    form = client.get("/").get_data(as_text=True)
    assert "For shop staff" in form
    assert "Customer reference" in form
    assert "Rider label" not in form

    location = client.post("/inquiries", data=VALID).headers["Location"]
    receipt = client.get(location).get_data(as_text=True)
    assert "A coordinator will see this in the" in receipt
    assert 'href="/queue"' in receipt

    # The saved message is only for the fresh save, not every later visit.
    later = client.get(location).get_data(as_text=True)
    assert "data-saved" not in later

    queue = client.get("/queue").get_data(as_text=True)
    assert "For the shop coordinator" in queue
    assert "Mo's slice (pending)" not in queue
