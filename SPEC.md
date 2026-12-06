# Bench & Bolt repair inquiry queue: evolving spec

Fictional customer (Maya Chen, Bench & Bolt bike repair) from the IS218 customer kit.
All data is synthetic. Customer agreements live in
[customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md); this file holds the
engineering spec.

Legend: **Proposed** = drafted, not yet agreed · **Agreed** = team and simulated customer
agreed · **Implemented** = code exists · **Checked** = a real test or run shows it.

## Scope

- **Proposed:** Option A · Staff intake. The coordinator enters walk-in inquiries, sees the
  queue and updates status. Runs locally for a trusted coordinator (not publicly hosted),
  so no sign-in is needed. If we ever host it publicly, coordinator actions need real
  server-side sign-in first.
- Out of scope (from the kit): booking or appointments, payments, quotes, inventory,
  messages to riders, real contact details.

## Data (kit fixture fields)

| Field | Rule | Status |
|---|---|---|
| id | generated integer | Implemented, Checked |
| rider_label | synthetic label, required, ≤ 40 chars (*our assumption, Pending agreement*) | Implemented, Checked |
| bike_type | `city`, `road` or `other` | Implemented, Checked |
| problem | 1–240 non-blank characters | Implemented, Checked |
| preferred_day | optional, ≤ 40 chars, never shown as confirmed | Implemented, Checked |
| status | see below | Pending review only so far |
| created_at / creation order | set by the database | Implemented |

## Statuses (kit rules)

`Pending review` → `Accepted` or `Declined`; `Accepted` → `Completed`.
`Completed` and `Declined` are terminal. Accepted means the shop agreed to take the job.
It does not reserve a time or charge anything.

| Transition | Status |
|---|---|
| new → Pending review | Implemented, Checked (Tom) |
| Pending review → Accepted / Declined | Pending (Mo) |
| Accepted → Completed | Pending (Mo) |
| Pending review → Completed **rejected**, store unchanged | Pending (Mo) |
| any change from Completed / Declined **rejected** | Pending (Mo) |

## Stories (Proposed, from the kit; agree 3–5 with the customer)

1. **Intake.** The coordinator creates a valid inquiry and gets its ID marked Pending review.
   A blank problem, an unsupported bike type or overlong input creates no record. The preferred
   day is never shown as confirmed.
   Checks: `tests/test_intake.py` (Tom). **Implemented, Checked.**
2. **Review.** The coordinator finds the saved inquiry with its exact values in the queue. A new
   app instance on the same store finds the same record.
   Checks: `test_valid_inquiry_is_saved_pending_and_appears_in_queue`,
   `test_record_survives_app_restart`. **Implemented (read-only queue), Checked.**
3. **Decision.** Accept/decline a pending inquiry and complete an accepted one. Completing a
   Pending review inquiry, or editing a terminal one, is rejected without changing the store.
   **Pending (Mo).**
4. **Handoff.** The queue and the receipt show the same status with a clear next step and no
   booking or payment claim. Repeat end to end on the chosen revision.
   **Partly implemented** (receipt next-step text); full check Pending.

## Change request (kit)

"Needs follow-up" boolean flag, settable only while Pending review. **Not introduced yet.**
Introduce it only after the first working slice, and before the protected finishing week.

## Team plan

| Part | Owner | Reviewer | Status |
|---|---|---|---|
| A · Intake form, validation, success/error states, tests | Tom | Mo | Implemented, Checked by tests; Mo's review Pending |
| B · Queue actions, status transitions, history, persistence rules, tests | Mo | Tom | Pending |
| Discovery, story agreement, integration, peer review | Both | Both | Pending |

## Design decisions

- **Validator strategy (Tom, slice A).** Each field rule is its own small function in
  `benchbolt/validation.py`, and `validate_inquiry` runs them all and collects every error.
  The simpler design is one if/elif block in the route. The strategy list makes each rule
  testable on its own and shows every error at once. The cost is a bit more indirection
  for four fields. *Tom to record: AI suggestion vs. own inspection, and what he'd change.*
- **Persistence.** SQLite file (`instance/benchbolt.db`, or `BENCHBOLT_DB`). The queue and the
  receipt both read the same table. Mo owns this module going forward.
- **Pattern B (Mo):** Pending. The course suggests a workflow state boundary (one place that
  decides allowed transitions).

## Accessibility / phone checks

Planned: keyboard-only intake (Tab through fields, Enter submits), skip link, visible focus,
errors announced with `role="alert"`, phone-width layout. **Not yet run by a person.**
