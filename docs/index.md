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

- **Customer:** Bench & Bolt (`scenarios/repair-shop.md`). Picked by Tom; Mo to confirm.
- **Two options:** A · Staff intake vs. B · Rider intake. **Proposed:** A, local only, because it has one operating role and no public permission boundary to build in the time left. *Team reason and simulated-customer agreement: Pending.*
- **Stories:** four proposed from the kit (see SPEC). *Agreement: Pending.*
- **Data and statuses:** see SPEC "Data" and "Statuses".
- **Owners and reviewers:** Tom = A (intake), reviewed by Mo; Mo = B (queue/status), reviewed by Tom.
- **Story → feature → check:** Story 1 Intake → `POST /inquiries` + `validation.py` → `tests/test_intake.py::test_invalid_inquiry_creates_no_record`.
- **Planned checks:** keyboard and phone, synthetic data only (privacy), measure = valid inquiries saved vs. invalid ones rejected with zero records.
- **Real peer review:** Pending (issue link).
- Changed: · Checked: · Next:

## Review 2 — First Working Slice {#review-2}

- **Slice:** a valid inquiry is saved as Pending review and appears in the coordinator queue. Invalid input saves nothing. The record survives a restart.
- **Evidence:** `tests/test_intake.py` (14 passing locally on 2026-12-06; see Actions for CI).
- **Built by:** Tom: intake form, validator strategy, receipt, read-only queue starter, SQLite scaffold. Mo: Pending.
- **Checked by:** Pending (Mo).
- **Design pattern:** validator strategy (see SPEC "Design decisions").
- **Real classmate try:** Pending (issue link).
- Changed: · Checked: · Next:

## Review 3 — Integrated Build {#review-3}

- Request stored → queue → status change → handoff: Pending (Mo's slice B).
- Rejected action (e.g. complete a Pending review inquiry): Pending.
- Restart check: Pending.
- Customer change request ("Needs follow-up" flag), implement or defer: Not introduced.
- Real peer observations: Pending · Teammate check: Pending.
- Changed: · Checked: · Next:

## Review 4 — Improve and Hand Off {#review-4}

- Setup steps and one task to try: [README](https://github.com/GaretJax6905/bench-and-bolt-studio#try-this-task).
- Real peer issue → fix → retest: Pending.
- Stories checked with the simulated customer (labeled separately): Pending.
- Tests, each teammate's contribution, who checked it, what still needs work: Pending.
- Changed: · Checked: · Next:
