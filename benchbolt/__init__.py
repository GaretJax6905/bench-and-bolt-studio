"""Bench & Bolt repair inquiry queue (IS218 Group Customer Studio)."""

import os

from flask import Flask, abort, redirect, render_template, request, url_for

from . import store
from .display import next_step
from .validation import BIKE_TYPES, validate_inquiry


def create_app(db_path=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["DB_PATH"] = db_path or os.environ.get(
        "BENCHBOLT_DB", os.path.join(app.instance_path, "benchbolt.db")
    )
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
        return redirect(url_for("receipt", inquiry_id=new_id), code=303)

    @app.get("/inquiries/<int:inquiry_id>")
    def receipt(inquiry_id):
        inquiry = store.get_inquiry(app.config["DB_PATH"], inquiry_id)
        if inquiry is None:
            abort(404)
        return render_template("receipt.html", inquiry=inquiry)

    # ---- Slice B: coordinator queue (owner: Mo) ----------------------------
    # Read-only starting point so a saved inquiry shows up in the queue.
    # Mo adds: accept / decline / complete transitions, rejected transitions,
    # status history, and the queue/receipt consistency checks.

    @app.get("/queue")
    def queue():
        return render_template("queue.html", inquiries=store.list_inquiries(app.config["DB_PATH"]))

    return app
