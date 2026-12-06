# Bench & Bolt repair inquiry queue: evolving spec

Fictional customer (Maya Chen, Bench & Bolt bike repair) from the IS218 customer kit.
All data is synthetic. Customer agreements live in
[customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md); this file holds the
engineering spec.

Legend: **Proposed** = drafted, not yet agreed · **Agreed** = team and simulated customer
agreed · **Implemented** = code exists · **Checked** = a real test or run shows it.

## Scope

- **Agreed (simulated customer, 2026-12-06; Mo to confirm):** Option A · Staff intake. The coordinator
  enters walk-in inquiries, sees the queue and updates status. Runs locally for a trusted
  coordinator (not publicly hosted), so no sign-in is needed. If we ever host it publicly,
  coordinator actions need real server-side sign-in first.
- Deferred: status filter on the queue; Option B rider intake.
- Out of scope: booking or appointments, payments, quotes, inventory, messages to riders,
  outside systems, real contact details.

## Data (kit fixture fields)

| Field | Rule | Status |
|---|---|---|
| id | generated integer | Implemented, Checked |
| rider_label | synthetic label, required, ≤ 40 chars (*Tom's assumption, Pending confirmation*) | Implemented, Checked |
| bike_type | `city`, `road` or `other` | Implemented, Checked |
| problem | 1–240 non-blank characters | Implemented, Checked |
| preferred_day | optional, ≤ 40 chars, never shown as confirmed | Implemented, Checked |
| status | see below | Pending review implemented; rest Pending (Mo) |
| created_at / creation order | set by the database | Implemented |

## Statuses (kit rules, agreed)

`Pending review` → `Accepted` or `Declined`; `Accepted` → `Completed`.
`Completed` and `Declined` are final. Accepted means the shop agreed to take the job.
It does not reserve a time or charge anything.

**Proposed route contract for Mo's slice** (Mo may change it; update the tests to match):
`POST /inquiries/<id>/status` with form field `to` = `accepted` | `declined` | `completed`.
- Allowed transition → save, then `303` redirect to the inquiry page.
- Disallowed transition → `409 Conflict` with a clear message; **stored record unchanged**.
- Unknown id → `404`. Unknown target status → `400`.
The rule must be checked on the server against the *saved* status, in one place
(e.g. an `ALLOWED_TRANSITIONS` map: the "workflow state boundary" pattern the course suggests).

| Transition | Status |
|---|---|
| new → Pending review | Implemented, Checked (Tom) |
| Pending review → Accepted / Declined | Pending (Mo); test written by Tom (expected failure until built) |
| Accepted → Completed | Pending (Mo); test written |
| Pending review → Completed **rejected**, store unchanged | Pending (Mo); test written |
| any change from Completed / Declined **rejected** | Pending (Mo); test written |

## Stories

Agreed with the simulated customer on 2026-12-06 (Mo to confirm). Agreement is not proof
it works; the checks are.

1. **Capture.** A new request saves as Pending review. A missing or invalid field saves nothing.
   The preferred day is shown only as a preference.
   Checks: `tests/test_intake.py` (all). **Implemented, Checked (Tom).**
2. **Decide.** The coordinator moves a Pending review request to Accepted or Declined.
   Checks: `tests/test_transitions.py::test_allowed_transition`. **Pending (Mo).**
3. **Complete, server-enforced.** An Accepted job moves to Completed. Skipped steps and changes
   to a final status are rejected by the server; the saved record doesn't change.
   Checks: `tests/test_transitions.py::test_rejected_transition_leaves_record_unchanged`. **Pending (Mo).**
4. **Same status everywhere + restart.** The queue and the request page show the same saved
   status and next step, with no booking or price cues, after a full app restart.
   Checks: `test_record_survives_app_restart`, `test_queue_and_receipt_show_same_status`
   (Pending review: **Checked**); after a transition: `test_status_change_survives_restart` (**Pending, Mo**).

## Change request (kit)

"Needs follow-up" boolean flag, settable only while Pending review. **Not introduced yet.**
Introduce it only after the first working slice, and before the protected finishing week.

## Team plan

| Part | Owner | Reviewer | Status |
|---|---|---|---|
| A · Intake form, validation, success/error states, receipt, tests | Tom | Mo | Implemented, Checked by tests; Mo's review Pending |
| B · Accept/decline/complete, server-side transition rules, tests pass | Mo | Tom | Pending; Tom wrote the expected tests as reviewer/QA |
| Discovery and story agreement | Tom ran it; Mo confirms | Mo | Agreed with the simulated customer; Mo Pending |
| Real classmate review → issue → fix → retest | Both | Both | Pending |

## Design decisions

- **Validator strategy (Tom, slice A).** Each field rule is its own small function in
  `benchbolt/validation.py`, and `validate_inquiry` runs them all and collects every error.
  The simpler design is one if/elif block in the route. The strategy list makes each rule
  testable on its own and shows every error at once. The cost is a bit more indirection for
  four fields.
  - *AI suggestion:* Claude proposed and drafted the strategy list and the tests.
  - *Tom's inspection:* Pending. Tom to record in his own words what he checked and what
    he'd do differently.
- **Persistence.** SQLite file (`instance/benchbolt.db`, or `BENCHBOLT_DB`). The queue and the
  receipt both read the same table. Mo owns this module going forward.
- **Pattern B (Mo):** Pending. Suggested: one `ALLOWED_TRANSITIONS` map checked on the server.

## Accessibility / phone checks

See the project record "Review 2" for results.
