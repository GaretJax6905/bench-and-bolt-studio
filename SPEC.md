# Bench & Bolt repair inquiry queue: evolving spec

Fictional customer (Maya Chen, Bench & Bolt bike repair) from the IS218 customer kit.
All data is synthetic. Customer agreements live in
[customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md); this file holds the
engineering spec.

Legend: **Proposed** = drafted, not yet agreed · **Agreed** = team and simulated customer
agreed · **Implemented** = code exists · **Checked** = a real test or run shows it.

## Scope

- **Agreed (simulated customer, 2026-12-06; Mo confirmed in [#1](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/1)):** Option A · Staff intake. The coordinator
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
| status | canonical lowercase only: `pending_review`, `accepted`, `declined`, `completed`. The database CHECK rejects anything else (e.g. `Accepted`). | CHECK and transitions implemented and verified |
| created_at | set by the database | Implemented |

**Queue sort order:** `created_at` ascending (oldest first), `id` ascending as the tie-break for
same-second inserts. Implemented, Checked (`test_queue_is_oldest_first`).

## Statuses (kit rules, agreed)

`Pending review` → `Accepted` or `Declined`; `Accepted` → `Completed`.
`Completed` and `Declined` are final. Accepted means the shop agreed to take the job.
It does not reserve a time or charge anything.

### Route contract: **implemented by Mo as proposed** ([PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2))

The tests in `tests/test_transitions.py` were written against this draft ahead of agreement.
If Mo changes the route, field name or codes, we update the contract here first, then the
tests, then the code.

`POST /inquiries/<id>/status` with form field `to` = `accepted` | `declined` | `completed`.
- `to` is trimmed and lowercased before lookup, so `Accepted` becomes `accepted`. Only canonical
  values are ever written; the database CHECK is the backstop.
- Allowed transition → save, then `303` redirect to the inquiry page.
- Disallowed transition → `409 Conflict` that re-renders the page with the shared inline error
  banner (`_error_banner.html`, `role="alert"`, `data-banner="error"`), not raw text;
  **stored record unchanged**.
- Unknown id → `404`. Unknown target status → `400` (same banner).
The rule must be checked on the server against the *saved* status, in one place
(an `ALLOWED_TRANSITIONS` map: the "workflow state boundary" pattern the course suggests).

### Planned: `needs_follow_up` flag (change request, deferred Dec 6)

Documented now so Mo's state boundary doesn't need a rewrite. If the team agrees to it later:
a boolean column, default `false`, separate from `status` (not a fifth status). Can be set or
cleared only while `pending_review`. On Accept or Decline, the transition does **not** touch the
flag; it stays saved and visible but read-only. So `ALLOWED_TRANSITIONS` only governs `status`,
and a separate guard ("flag editable only when status is pending_review") governs the flag.

| Transition | Status |
|---|---|
| new → Pending review | Implemented, Checked (Tom) |
| Pending review → Accepted / Declined | Implemented by Mo, verified by Tom in [PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2) |
| Accepted → Completed | Implemented by Mo, verified by Tom in [PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2) |
| Pending review → Completed **rejected**, store unchanged | Implemented by Mo, verified by Tom in [PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2) |
| any change from Completed / Declined **rejected** | Implemented by Mo, verified by Tom in [PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2) |

## Stories

Agreed with the simulated customer on 2026-12-06 (Mo confirmed in #1). Agreement is not proof
it works; the checks are.

1. **Capture.** A new request saves as Pending review. A missing or invalid field saves nothing.
   The preferred day is shown only as a preference.
   Checks: `tests/test_intake.py` (all). **Implemented, Checked (Tom).**
2. **Decide.** The coordinator moves a Pending review request to Accepted or Declined.
   Checks: `tests/test_transitions.py::test_allowed_transition`. **Implemented and checked in PR #2.**
3. **Complete, server-enforced.** An Accepted job moves to Completed. Skipped steps and changes
   to a final status are rejected by the server; the saved record doesn't change.
   Checks: `tests/test_transitions.py::test_rejected_transition_leaves_record_unchanged`. **Implemented and checked in PR #2.**
4. **Same status everywhere + restart**, split into two explicit rules:
   - **4a · One source for display.** The queue and the request page both read the same saved
     record and render the next step through one shared helper, `display.next_step(status)`.
     No booking or price wording.
     Checks: `test_queue_and_request_page_use_same_next_step`,
     `test_next_step_never_promises_booking_or_price`, `test_queue_and_receipt_show_same_status`.
     **Implemented, Checked** for Pending review; after transitions: verified in PR #2.
   - **4b · Restart durability.** Records live in a file-backed SQLite database
     (`instance/benchbolt.db` or `BENCHBOLT_DB`), never in memory. A new app process on the same
     file sees the same records and statuses.
     Checks: `test_record_survives_app_restart` (**Checked**);
     `test_status_change_survives_restart` (**verified in PR #2**); browser journey across a real restart
     (`checks/integrated_journey.py`, 13/13, Dec 6).

## Change request (kit)

"Needs follow-up" boolean flag, settable only while Pending review. **Introduced Dec 6 and Deferred**:
first reached during the protected finishing week (Dec 2–11), so we finish the agreed four stories
instead. Impact estimate and reason are in CUSTOMER-NOTES. The planned behavior is kept below for later.

## Team plan

| Part | Owner | Reviewer | Status |
|---|---|---|---|
| A · Intake form, validation, success/error states, receipt, tests | Tom | Mo | Implemented, Checked by tests; AI-assisted intake check for Mo: 14 intake tests passed locally |
| B · Accept/decline/complete, server-side transition rules, tests pass | Mo | Tom | Implemented, checked and merged in PR #2. Tom reviewed it and verified all 39 tests. |
| Discovery and story agreement | Tom ran it; Mo confirmed | Mo | Agreed with the simulated customer; Mo agreed on [#1](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/1) (Dec 6) |
| Real classmate review → issue → fix → retest | Both | Both | Done: [#3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3) → 57eea39 → classmate retry passed (Dec 8) |

## Design decisions

- **Validator strategy (Tom, slice A).** Each field rule is its own small function in
  `benchbolt/validation.py`, and `validate_inquiry` runs them all and collects every error.
  The simpler design is one if/elif block in the route. The strategy list makes each rule
  testable on its own and shows every error at once. The cost is a bit more indirection for
  four fields.
  - *AI suggestion:* Claude proposed and drafted the strategy list and the tests.
  - *Tom's inspection (2026-12-06):* Reviewing the spec and tests, Tom said he would have
    agreed on the `POST /inquiries/<id>/status` contract **before** writing tests; enforced
    canonical lowercase statuses in the database so casing mismatches can't break transitions;
    split Story 4 into a shared next-step helper (4a) and file-backed SQLite durability (4b);
    required a 409 to render an inline error banner instead of raw text; documented queue sort
    order (`created_at` ascending); and specified how the upcoming `needs_follow_up` flag behaves
    on Accept so the state boundary doesn't need a rewrite.
  - *What changed because of it:* status CHECK constraint, `display.next_step`, the
    `_error_banner.html` partial, `ORDER BY created_at, id`, the contract marked "Mo to agree",
    the flag section above, plus tests in `tests/test_rules.py` and `tests/test_transitions.py`.
- **Persistence.** SQLite file (`instance/benchbolt.db`, or `BENCHBOLT_DB`). The queue and the
  receipt both read the same table. Mo owns this module going forward.
- **Pattern B (Mo): workflow state boundary.** `ALLOWED_TRANSITIONS` maps each saved status to its legal next
  statuses; SQLite saves the status change and its history entry together (see the project record, Review 3).

## Accessibility / phone checks

See the project record "Review 2" for results.
