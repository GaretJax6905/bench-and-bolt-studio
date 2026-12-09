---
title: Bench & Bolt · Project record
---

# Bench & Bolt · Group Customer Studio project record

IS218 · Team: Tom Moylan, Mo · Fictional customer: Maya Chen, Bench & Bolt bike repair (simulated, synthetic data).

- Repository: <https://github.com/GaretJax6905/bench-and-bolt-studio>
- Spec: [SPEC.md](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/SPEC.md)
- Customer notes: [CUSTOMER-NOTES.md](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/customer-kit/CUSTOMER-NOTES.md)
- Automated checks: [GitHub Actions](https://github.com/GaretJax6905/bench-and-bolt-studio/actions)
- Run it: see [setup in the README](https://github.com/GaretJax6905/bench-and-bolt-studio#setup-reproducible)

Legend: **Proposed**, **Agreed**, **Implemented**, **Checked**. "Simulated customer" statements are labeled. Real peer feedback is recorded separately in GitHub issues.

---

## Review 1 — Plan {#review-1}

- **Customer:** Bench & Bolt (`scenarios/repair-shop.md`). Picked by Tom; Mo confirmed in [issue #1](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/1).
- **Discovery (2026-12-06):** Tom interviewed the simulated customer (Claude playing Maya from the course kit; Tom's messages drafted with AI help and reviewed by Tom). Need: lost requests, so one coordinator queue with an honest status.
- **Two options compared:** A · Staff intake vs. B · Rider intake. **Chose A, local:** it fixes dropped requests fastest with one screen, skips building a public form with sign-in and permissions, and keeps the preferred day from looking like a booking. *Simulated customer agreed.* Option B is deferred.
- **Stories (agreed with the simulated customer; Mo confirmed in issue #1):** 1 Capture · 2 Decide · 3 Complete, server-enforced · 4 Same status everywhere + restart. Details and checks are in the [SPEC](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/SPEC.md#stories).
- **Data and statuses:** Pending review → Accepted | Declined; Accepted → Completed; Completed and Declined are final. Accepted ≠ booked or charged.
- **Deferred:** status filter, rider intake. **Open questions:** daily volume, rider channels, rush rules, floor devices.
- **Owners and reviewers:** Tom = A (intake), reviewed by Mo; Mo = B (transitions), reviewed by Tom.
- **Story → feature → check:** Story 1 Capture → `POST /inquiries` + `validation.py` → `tests/test_intake.py::test_invalid_inquiry_creates_no_record`.
- **Planned checks:** keyboard and phone (run, see Review 2), synthetic data only (privacy), measure = valid inquiries saved vs. invalid ones rejected with zero records saved.
- **Real classmate review:** A classmate (Jefferson2036-droid, Dec 8) tried our stories in the running app and filed [issue #3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3). Capture, Decide, Complete and the status history worked as planned. The plan didn't make roles clear: who fills in the form (staff or customer), what "Rider label" meant, and how the form relates to the coordinator queue. **Response: act.** Fixed in [57eea39](https://github.com/GaretJax6905/bench-and-bolt-studio/commit/57eea39). Classmate retry requested on #3.
- **Changed:** customer chosen, Option A agreed, 4 stories agreed with the simulated customer. **Checked:** stories mapped to tests in the SPEC. **Next:** classmate retry on #3, then the Review 4 hand-off. (Mo confirmed the plan in [issue #1](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/1).)

## Review 2 — First Working Slice {#review-2}

- **Slice:** a valid inquiry is saved as Pending review and appears in the coordinator queue. Invalid input saves nothing. The record survives an app restart.
- **Automated evidence:** `tests/test_intake.py` + `tests/test_transitions.py::test_queue_and_receipt_show_same_status`: 40 passing on `main` (CI on every push), including a test added for the classmate's issue.
- **Keyboard and phone check (2026-12-06, automated with Playwright, [script](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/checks/a11y_check.py)):** the skip link works; tab order is rider → bike → problem → day → Save; a keyboard-only invalid submit shows `role="alert"` errors and keeps what was typed; a keyboard-only valid submit reaches the receipt; focus is visible; there's no horizontal scroll at 375 px ([phone intake](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/checks/phone_intake.png), [phone queue](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/checks/phone_queue.png)). 10/10 pass. *Automated, not a person on a real phone.*
- **Built by:** Tom: intake form, validator strategy, receipt, read-only queue starter, SQLite scaffold, tests (code drafted with Claude, reviewed by Tom). Mo: reviewed the intake workflow with an AI-assisted local test run and implemented coordinator status actions in the integrated build.
- **Checked by:** CI + Tom's keyboard and phone script. AI-assisted intake check for Mo: all 14 intake tests passed locally.
- **Design pattern:** validator strategy vs. one if/elif block (see [SPEC](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/SPEC.md#design-decisions)).
- **Real classmate try ([issue #3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3), Dec 8):** following the README setup, the classmate logged a request with made-up info and found it in the coordinator queue. Confusing: what "Rider label" was for, and whether they were the customer or staff. **Acted** in [57eea39](https://github.com/GaretJax6905/bench-and-bolt-studio/commit/57eea39): the form now says it's for shop staff, the field is "Customer reference" with an explanation, and saving says the request goes to the coordinator queue. Covered by `tests/test_intake.py::test_pages_say_who_they_are_for_and_save_points_to_queue`. Retry pending on #3. *Simulated-customer input is recorded separately in Review 1 and CUSTOMER-NOTES.*
- **Changed:** intake slice built and pushed. **Checked:** 27 tests + 10 keyboard and phone checks; review notes applied (canonical statuses, shared next step, sort order, 409 banner). **Next:** done: Mo checked the intake slice (14 tests passed) and built the status transitions ([PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2)). Remaining: classmate retry on #3.

## Review 3 — Integrated Build {#review-3}

- **Request stored → queue → status change → handoff:** The Flask intake saves the inquiry and the coordinator can accept or decline it. An accepted inquiry can be completed. Mo implemented the status actions and receipt history in [PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2). Every step appears in the request's status history, and the queue and the request page show the same status.
- **Rejected action:** a forged request to move a Pending review inquiry straight to Completed returns **409** with the inline error banner, and the stored record is unchanged. Covered by `test_rejected_transition_leaves_record_unchanged` (5 cases, written by Tom before the code) and the browser journey below. Verified in the merged PR.
- **Restart check after a status change:** Passed. A new app instance sees the same saved status and history. The browser journey also stopped and restarted the real app on the same database file: the completed inquiry, its history and the still-pending one were unchanged, and the queue matched the request pages.
- **Browser journey (Dec 6, 2026):** [`checks/integrated_journey.py`](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/checks/integrated_journey.py) runs the customer's acceptance path in real Chrome: a city-bike inquiry from creation to Completed, a rejected skip, and a restart. **13/13 pass.** *Automated, not a person.*
- **Customer change request ("Needs follow-up" flag):** introduced Dec 6 and **deferred**. It was first reached in the protected finishing week (demo week Dec 2–11), so we finish the agreed promise. The impact estimate and the simulated customer's agreement are in [CUSTOMER-NOTES](https://github.com/GaretJax6905/bench-and-bolt-studio/blob/main/customer-kit/CUSTOMER-NOTES.md).
- **Real peer observations ([issue #3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3), Dec 8, recorded separately from the simulated customer):** the classmate ran a request through accept → complete → status history. Accept and Complete worked, and the history showed both changes. Confusing: which role they were playing and why the form switched to the queue with no explanation. They also noticed the README task didn't match the task they were sent. **Acted** in [57eea39](https://github.com/GaretJax6905/bench-and-bolt-studio/commit/57eea39); browser journey re-run after the fix: 13/13. Retry pending on #3.
- **Teammate check:** Tom reviewed and approved PR #2 (review prepared with AI assistance; Tom checked the results). All 39 tests passed.
- **Design pattern:** `ALLOWED_TRANSITIONS` is the server-side map from the saved status to its legal next statuses. SQLite saves the status change and history entry together.
- **Changed:** integrated status workflow merged; change request deferred with a reason. **Checked:** 39 tests + 13-step browser journey across a restart + teammate PR review. **Next:** classmate retry on #3 (fix already shipped).

## Review 4 — Improve and Hand Off {#review-4}

- **Setup steps and one task to try:** [README](https://github.com/GaretJax6905/bench-and-bolt-studio#try-this-task).
- **Real peer issue → fix → retest:** A classmate (Jefferson2036-droid) ran the accept → complete → history task in [issue #3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3). Accept, Complete and history worked. Confusing: what "Rider label" meant, which role they were playing, and the jump from the form to the queue; the README task also didn't match. **Acted:** each page now says who it's for, "Rider label" became "Customer reference" with an explanation, saving shows "Saved. A coordinator will see this in the queue" with a link, and the README task matches. Covered by `tests/test_intake.py::test_pages_say_who_they_are_for_and_save_points_to_queue`. **Retest:** Pending (classmate retry on #3).
- **Stories checked with the simulated customer (labeled separately):** Pending.
- **Tests, each teammate's contribution, who checked it, what still needs work:** Pending.
- **Changed:** · **Checked:** · **Next:**
