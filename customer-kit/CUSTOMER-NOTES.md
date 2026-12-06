# Our simulated customer agreement

This is fictional customer practice, not a real client interview. One file per
team. Replace Pending only after a real team decision or observed result.

Kit source: [IS218 simulated-customer kit](https://keithwilliams.org/is218-studio/projects/customer-simulator.html).
Unzip the kit into this `customer-kit/` folder; keep this one notes file.

- Team members / shared repository: Tom Moylan (GaretJax6905), Mo (moo29-sketch) · https://github.com/GaretJax6905/bench-and-bolt-studio
- Selected scenario file and customer: `scenarios/repair-shop.md`, Maya Chen, Bench & Bolt (picked by Tom on 2026-12-06; **Mo to confirm**).
- Current stage / next conversation: Discovery and scope agreement held 2026-12-06 (Tom, with Claude playing the customer). Next: after the first working slice, "Resume customer mode; read our notes" and ask for the one change request.
- Authoritative spec link: [SPEC.md](../SPEC.md)
- Protected finishing week starts: Pending; check the section schedule.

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
- **Agreed stories (simulated customer agreed 2026-12-06; Mo to confirm):**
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
- **Mo's confirmation:** Pending. Comment on the team issue to agree or propose changes.

## Change request: Not introduced

- First working slice and actual check links: Tom's intake slice checked by `tests/test_intake.py`
  (CI: GitHub Actions). Full first slice (with Mo's review): Not yet evidenced.
- Change introduced / team impact estimate: Pending.
- Implement / defer decision and reason: Pending.
- Customer's simulated scope agreement: Pending.
- Actual implementation / check evidence: Not yet evidenced.

## Final acceptance: Pending

- Chosen revision / reproducible setup: Pending.
- Happy path, rejected action and restart evidence: Not yet evidenced.
- Simulated customer's acceptance / remaining gaps: Pending.
- Real peer issue, meaningful change and retest: Not yet evidenced; AI is not a peer.
- Each member's actual contribution and AI/starter help: Pending.

Keep proposed, agreed, implemented and checked distinct. A recorded agreement
is not a passing test. A passing test is not evidence of a real human review.
