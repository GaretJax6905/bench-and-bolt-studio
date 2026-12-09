"""Bench & Bolt repair inquiry queue (IS218 Group Customer Studio)."""

import os

from flask import Flask, abort, flash, get_flashed_messages, redirect, render_template, request, url_for

from . import store
from .display import next_step
from .validation import BIKE_TYPES, validate_inquiry


def create_app(db_path=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["DB_PATH"] = db_path or os.environ.get(
        "BENCHBOLT_DB", os.path.join(app.instance_path, "benchbolt.db")
    )
    # Only used for the one-time "Saved" message after logging an inquiry.
    app.secret_key = os.environ.get("BENCHBOLT_SECRET_KEY") or os.urandom(16)
    store.init_db(app.config["DB_PATH"])

    @app.context_processor
    def labels():
        return {"STATUS_LABELS": store.STATUS_LABELS, "next_step": next_step}

    # ---- Slice A: staff intake (owner: Tom) --------------------------------

    @app.get("/")
    def intake_form():
        return render_template("intake.html", bike_types=BIKE_TYPES, form={}, errors=[])

    @app.post("/inquiries")
    def create_inquiry():
        data, errors = validate_inquiry(request.form)
        if errors:
            return (
                render_template("intake.html", bike_types=BIKE_TYPES, form=data, errors=errors),
                400,
            )
        new_id = store.create_inquiry(app.config["DB_PATH"], data)
        flash("saved")
        return redirect(url_for("receipt", inquiry_id=new_id), code=303)

    @app.get("/inquiries/<int:inquiry_id>")
    def receipt(inquiry_id):
        return render_receipt(inquiry_id, just_saved="saved" in get_flashed_messages())

    def render_receipt(inquiry_id, banner_error=None, just_saved=False):
        db_path = app.config["DB_PATH"]
        inquiry = store.get_inquiry(db_path, inquiry_id)
        if inquiry is None:
            abort(404)
        return render_template(
            "receipt.html",
            inquiry=inquiry,
            banner_error=banner_error,
            just_saved=just_saved,
            allowed_statuses=store.ALLOWED_TRANSITIONS[inquiry["status"]],
            history=store.list_status_history(db_path, inquiry_id),
        )

    # ---- Slice B: coordinator queue (owner: Mo) ----------------------------
    @app.post("/inquiries/<int:inquiry_id>/status")
    def update_status(inquiry_id):
        target = request.form.get("to", "").strip().lower()
        outcome = store.change_status(app.config["DB_PATH"], inquiry_id, target)
        if outcome == 404:
            abort(404)
        if outcome == 400:
            return render_receipt(inquiry_id, "Choose a valid status."), 400
        if outcome == 409:
            return render_receipt(inquiry_id, "That status change is unavailable."), 409
        return redirect(url_for("receipt", inquiry_id=inquiry_id), code=303)

    @app.get("/queue")
    def queue():
        return render_template("queue.html", inquiries=store.list_inquiries(app.config["DB_PATH"]))

    return app
