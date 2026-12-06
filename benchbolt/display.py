"""Shared display helpers so the queue and the request page never disagree (Story 4a)."""

NEXT_STEPS = {
    "pending_review": "Coordinator reviews this inquiry. Not yet accepted; no time reserved, nothing charged.",
    "accepted": "Shop agreed to take the job. No time reserved, nothing charged. Mark Completed when the repair is done.",
    "declined": "Declined. This is final; no further action.",
    "completed": "Completed. This is final; no further action.",
}


def next_step(status):
    """One sentence for the coordinator, used by both the queue and the request page."""
    return NEXT_STEPS[status]
