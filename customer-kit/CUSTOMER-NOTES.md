# Our simulated customer agreement

This is fictional customer practice, not a real client interview. One file per
team. Replace Pending only after a real team decision or observed result.

Kit source: [IS218 simulated-customer kit](https://keithwilliams.org/is218-studio/projects/customer-simulator.html).
Unzip the kit into this `customer-kit/` folder; keep this one notes file.

- Team members / shared repository: Tom Moylan (GaretJax6905), Mo (moo29-sketch) · https://github.com/GaretJax6905/bench-and-bolt-studio
- Selected scenario file and customer: `scenarios/repair-shop.md`, Maya Chen, Bench & Bolt (picked by Tom on 2026-12-06; **Mo confirmed** in issue #1).
- Current stage / next conversation: Integrated build done; change request deferred (Dec 6). Next: final acceptance conversation using the kit's acceptance prompt, after the real classmate review.
- Authoritative spec link: [SPEC.md](../SPEC.md)
- Protected finishing week starts: Dec 2, 2026 (section schedule: demo week Dec 2–11).

## Discovery and scope (session 1 · 2026-12-06 · Tom)

How this session ran: Tom ran it in Claude (claude.ai), with Claude playing Maya from
`AGENTS.md` and `scenarios/repair-shop.md`. Tom's questions and proposals were drafted
with AI help, then reviewed and sent by Tom. Mo was not present and confirms below.

- **Customer need / intended user** (simulated customer): requests arrive on paper scraps and
  in messages and get lost. The shop needs one queue where a **shop coordinator** reviews each
  request and gives an honest status.
- **Two scope options compared:** A · Staff intake (the coordinator types walk-ins, one role, one
  screen) vs. B · Rider intake (public form, receipt, permission boundary between rider and
  coordinator).
- **Selected option and our reason / tradeoff:** **Option A, run locally.** Reason (Tom): it fixes
  dropped requests fastest with one coordinator screen. It skips building a public form with
  sign-in and permissions. It keeps the preferred day from looking like a booking. Tradeoff: riders can't
  submit on their own; that's Option B, deferred. *Simulated customer agreed.*
- **Agreed stories (simulated customer agreed 2026-12-06; Mo confirmed in issue #1):**
  1. **Capture.** A new request saves as Pending review. A missing or invalid field saves nothing.
     The preferred day is shown only as a preference, never a booking.
  2. **Decide.** The coordinator moves a Pending review request to Accepted or Declined.
  3. **Complete, server-enforced.** An Accepted job moves to Completed. Any skipped step
     (e.g. Pending review → Completed) or any change to a Completed or Declined request is
     rejected by the server, and the saved record doesn't change. Hiding buttons alone does not count.
  4. **Same status everywhere + restart.** The queue and the request's own page show the same
     saved status and next step, with no booking or price cues, after a full app restart (a
     browser refresh is not enough).
  Checks for each story: see [SPEC.md](../SPEC.md#stories).
- **Status names, allowed transitions and what each status promises:** Pending review →
  Accepted | Declined; Accepted → Completed; Completed and Declined are final. Accepted = shop
  agreed to take the job; no time reserved, nothing charged. *Agreed (from scenario).*
- **Deferred features / synthetic-data boundary:** Deferred: status filter on the queue;
  Option B rider intake and receipt. Out of scope: automatic texts/emails, quotes, payments,
  inventory, outside systems, real names or contact details. Synthetic rider labels only.
- **Assumptions explicitly agreed, with who agreed:** rider label required, ≤ 40 characters
  (Tom's assumption; not discussed with the customer, so it stays **Pending** confirmation).
- **Open questions** (customer: "Not decided in this simulation"): daily request volume;
  rider messaging channels; priority/rush rules vs. first-in-first-out; shop-floor devices.
- **Design/development/QA owners and cross-reviewers:** Tom = A (intake), reviewed by Mo;
  Mo = B (decisions/transitions), reviewed by Tom. See [SPEC.md](../SPEC.md#team-plan).
- **Mo's confirmation:** Agreed on [issue #1](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/1) (Dec 6).

## Change request: Introduced Dec 6, 2026 — Deferred

- First working slice and actual check links: intake slice (`tests/test_intake.py`) and Mo's
  transitions ([PR #2](https://github.com/GaretJax6905/bench-and-bolt-studio/pull/2), merged Dec 6).
  39 pytest checks pass in CI, and the browser journey `checks/integrated_journey.py` passes 13/13 across an app restart.
- Protected finishing week: **started.** The section schedule makes Dec 2–11 demo week ("build, review,
  fix, and rehearse"), and the Review 3 brief says to freeze new scope before it. The change was first
  requested on Dec 6, inside that week.
- Change introduced (simulated customer): *"Could I mark a pending inquiry **Needs follow-up**, so I
  can find the questions I still need to ask?"* A boolean flag, not another status.
- Team impact estimate (Tom): new column (default false), a toggle on the request page allowed only while
  Pending review and read-only after, shown in the queue and on the request page, plus tests for
  set/clear, a rejected change after Accept/Decline, and restart. About half a day across both slices.
  Design already documented in SPEC.md so the status rules don't need a rewrite.
- **Implement / defer decision and reason: Deferred.** The kit says a change first reached in the
  finishing week is recorded as deferred so the agreed promise gets finished. Our time goes to the
  real classmate review, the fix and retest, and the demo.
- Customer's simulated scope agreement: the simulated customer accepted the deferral. The four agreed stories stay the
  promise; the flag is first on the later list.
- Actual implementation / check evidence: none (deferred). Nothing is claimed as built.

## Final acceptance: Conditionally accepted (simulated)

Run Dec 8, 2026 in customer mode (Claude playing Maya at Tom's request) using the scenario's final
prompt. The customer reviewed the evidence below; she did not run anything herself. *Simulated scope
feedback, not proof the code works and not a real client's endorsement.*

- **Chosen revision / reproducible setup:** `main` @ 3c2edb7; setup in the README ("Setup (reproducible)").
- **Happy path, rejected action and restart evidence (actual checks, Dec 8):** `checks/integrated_journey.py`
  in real Chrome: a city-bike inquiry Pending review → Accept → Complete with both steps in history; a forged
  Pending review → Completed request refused with 409 and the error banner, record unchanged; after stopping and
  restarting the app on the same database, the completed inquiry, its history and a pending inquiry were
  unchanged and the queue matched each request page. **13/13.** Also `pytest` 40 passed and keyboard/phone 10/10.
- **Follow-up flag:** not shown. Deferred Dec 6 (finishing week), as recorded above.
- **Simulated customer's acceptance / remaining gaps:** accepts the four stories for this first version,
  **on condition** that it stays on the shop computer until real sign-in exists and the follow-up flag stays first
  on the later list. Still unverified in her words: a coordinator using it for a real day, and anything about riders
  submitting on their own.
- **Real peer issue, meaningful change and retest:** [issue #3](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/3)
  (classmate Jefferson2036-droid) → 57eea39 (who each page is for, "Customer reference", saved message, README task)
  → classmate retried by hand: *"Nothing confusing this time."*
- **Each member's actual contribution and AI/starter help:** see the project record, Review 4 table. Tom's
  code and checks were drafted with Claude and reviewed by Tom; Tom's PR review and Mo's intake check were
  AI-assisted, as labeled there.

Keep proposed, agreed, implemented and checked distinct. A recorded agreement
is not a passing test. A passing test is not evidence of a real human review.
