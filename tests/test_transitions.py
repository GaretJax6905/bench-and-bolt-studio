"""Slice B acceptance checks (stories 2-4), written by Tom as reviewer/QA.

Checks cover the live status route and persistence.
"""

import pytest

from benchbolt import create_app, store

VALID = {
    "rider_label": "Rider 7",
    "bike_type": "city",
    "problem": "Flat rear tire and a loose headset.",
    "preferred_day": "Tuesday",
}



@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "transitions.db")


@pytest.fixture
def client(db_path):
    return create_app(db_path).test_client()


def new_inquiry(client):
    location = client.post("/inquiries", data=VALID).headers["Location"]
    return int(location.rstrip("/").split("/")[-1])


@pytest.mark.integration
def test_target_status_is_normalized_to_lowercase(client, db_path):
    inquiry_id = new_inquiry(client)
    assert change_status(client, inquiry_id, "Accepted").status_code == 303
    assert store.get_inquiry(db_path, inquiry_id)["status"] == "accepted"


def change_status(client, inquiry_id, to):
    return client.post(f"/inquiries/{inquiry_id}/status", data={"to": to})


def move_to(client, inquiry_id, path):
    for status in path:
        assert change_status(client, inquiry_id, status).status_code == 303


# ---- Story 4 part that already works (Pending review) ---------------------

@pytest.mark.integration
def test_queue_and_receipt_show_same_status(client):
    inquiry_id = new_inquiry(client)
    receipt = client.get(f"/inquiries/{inquiry_id}").get_data(as_text=True)
    queue = client.get("/queue").get_data(as_text=True)
    assert 'data-status="pending_review"' in receipt
    assert f'data-id="{inquiry_id}"' in queue
    assert 'data-status="pending_review"' in queue
    for page in (receipt, queue):
        assert "booked" not in page.lower()
        assert "$" not in page


# ---- Stories 2-3: allowed transitions -------------------------------------

@pytest.mark.integration
@pytest.mark.parametrize(
    "path",
    [["accepted"], ["declined"], ["accepted", "completed"]],
)
def test_allowed_transition(client, db_path, path):
    inquiry_id = new_inquiry(client)
    move_to(client, inquiry_id, path)
    assert store.get_inquiry(db_path, inquiry_id)["status"] == path[-1]


# ---- Story 3: server rejects disallowed transitions, record unchanged -----

@pytest.mark.integration
@pytest.mark.parametrize(
    ("setup_path", "attempt"),
    [
        ([], "completed"),                         # skip Accept
        (["declined"], "accepted"),                # reopen a final status
        (["declined"], "completed"),
        (["accepted", "completed"], "accepted"),   # change a final status
        (["accepted", "completed"], "declined"),
    ],
)
def test_rejected_transition_leaves_record_unchanged(client, db_path, setup_path, attempt):
    inquiry_id = new_inquiry(client)
    move_to(client, inquiry_id, setup_path)
    before = store.get_inquiry(db_path, inquiry_id)

    resp = change_status(client, inquiry_id, attempt)

    assert resp.status_code == 409
    page = resp.get_data(as_text=True)
    assert 'data-banner="error"' in page          # inline banner, not raw text
    assert "<html" in page.lower()
    assert store.get_inquiry(db_path, inquiry_id) == before


@pytest.mark.integration
def test_unknown_target_status_is_rejected(client, db_path):
    inquiry_id = new_inquiry(client)
    assert change_status(client, inquiry_id, "booked").status_code == 400
    assert store.get_inquiry(db_path, inquiry_id)["status"] == "pending_review"


@pytest.mark.integration
def test_unknown_inquiry_is_404(client):
    assert change_status(client, 9999, "accepted").status_code == 404


# ---- Story 4: a changed status survives restart and matches everywhere ----

@pytest.mark.integration
def test_status_change_survives_restart(db_path):
    first = create_app(db_path).test_client()
    inquiry_id = new_inquiry(first)
    move_to(first, inquiry_id, ["accepted", "completed"])

    restarted = create_app(db_path).test_client()
    receipt = restarted.get(f"/inquiries/{inquiry_id}").get_data(as_text=True)
    queue = restarted.get("/queue").get_data(as_text=True)
    assert 'data-status="completed"' in receipt
    assert 'data-status="completed"' in queue

@pytest.mark.integration
def test_history_records_only_successful_changes_after_restart(db_path):
    client = create_app(db_path).test_client()
    inquiry_id = new_inquiry(client)
    assert change_status(client, inquiry_id, "completed").status_code == 409
    assert change_status(client, inquiry_id, "accepted").status_code == 303
    assert change_status(client, inquiry_id, "completed").status_code == 303

    client = create_app(db_path).test_client()
    response = client.get(f"/inquiries/{inquiry_id}")
    page = response.get_data(as_text=True)
    assert "Status history" in page
    assert "Pending review → Accepted" in page
    assert "Accepted → Completed" in page
    assert len(store.list_status_history(db_path, inquiry_id)) == 2