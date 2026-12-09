# Bench & Bolt · repair inquiry queue

IS218 Group Customer Studio. Team: Tom Moylan, Mo. A fictional customer with synthetic data.

- Project record (review sections): https://garetjax6905.github.io/bench-and-bolt-studio/
- Spec: [SPEC.md](SPEC.md) · Customer notes: [customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md)

## Setup (reproducible)

```bash
git clone https://github.com/GaretJax6905/bench-and-bolt-studio.git
cd bench-and-bolt-studio
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # open http://127.0.0.1:5000
```

Run the checks:

```bash
pytest -v
```

Records are saved in `instance/benchbolt.db`. Stop and restart `python run.py`, and saved
inquiries are still in the queue.

## Try this task

About 10 minutes. You play two roles at the same shop. Each page says at the top who it's for.

1. **As shop staff**, open **New inquiry** and log a made-up customer's request: a customer
   reference like `Rider 12`, a bike type, a problem, and an optional preferred day. After you
   save, the page should say it's saved and link to the coordinator queue.
2. Try saving with a blank problem. Nothing should be saved, and you should see what to fix.
3. **As the coordinator**, open **Coordinator queue**, find your inquiry, and open it by its ID.
   Click **Accept**, then **Complete**. Check that the **Status history** shows both changes and
   that the queue shows the same status.
4. Stop and restart `python run.py`. The inquiry, its status and its history should still be there.

Found something confusing? [Open an issue](https://github.com/GaretJax6905/bench-and-bolt-studio/issues/new)
with what you tried, what you expected, and what happened.

## Layout

```
benchbolt/__init__.py     routes (slice A intake: Tom · slice B queue: Mo)
benchbolt/validation.py   intake validator rules (Tom)
benchbolt/store.py        SQLite store (shared scaffold, Mo owns going forward)
benchbolt/templates/      pages
tests/                    pytest checks
docs/                     project record (GitHub Pages)
customer-kit/             simulated-customer notes (unzip the course kit here)
```
