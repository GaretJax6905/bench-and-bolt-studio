"""Intake validation (slice A, owner: Tom).

Design pattern tried: a small *validator strategy* list. Each rule is its own
function that takes the cleaned form data and returns an error message or None.
`validate_inquiry` runs every rule and collects all errors, so the form can show
every problem at once.

Simpler alternative it was compared against: one long if/elif block inside the
Flask route. See SPEC.md "Design decisions" for the comparison.
"""

BIKE_TYPES = ("city", "road", "other")
PROBLEM_MAX = 240
PREFERRED_DAY_MAX = 40
RIDER_LABEL_MAX = 40


def clean(form):
    """Pull the four fields out of a form/dict and strip surrounding whitespace."""
    return {
        "rider_label": (form.get("rider_label") or "").strip(),
        "bike_type": (form.get("bike_type") or "").strip().lower(),
        "problem": (form.get("problem") or "").strip(),
        "preferred_day": (form.get("preferred_day") or "").strip(),
    }


def rider_label_rule(data):
    if not data["rider_label"]:
        return "Customer reference is required (a made-up label like 'Rider 12')."
    if len(data["rider_label"]) > RIDER_LABEL_MAX:
        return f"Customer reference must be {RIDER_LABEL_MAX} characters or fewer."
    return None


def bike_type_rule(data):
    if data["bike_type"] not in BIKE_TYPES:
        return "Bike type must be city, road or other."
    return None


def problem_rule(data):
    if not data["problem"]:
        return "Describe the problem (it can't be blank)."
    if len(data["problem"]) > PROBLEM_MAX:
        return f"Problem description must be {PROBLEM_MAX} characters or fewer."
    return None


def preferred_day_rule(data):
    if len(data["preferred_day"]) > PREFERRED_DAY_MAX:
        return f"Preferred day must be {PREFERRED_DAY_MAX} characters or fewer."
    return None


RULES = (rider_label_rule, bike_type_rule, problem_rule, preferred_day_rule)


def validate_inquiry(form):
    """Return (cleaned_data, errors). An empty errors list means it is safe to save."""
    data = clean(form)
    errors = [msg for rule in RULES if (msg := rule(data))]
    return data, errors
