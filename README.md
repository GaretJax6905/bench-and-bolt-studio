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

1. Log a city-bike inquiry with a preferred day, then find it in **Coordinator queue**.
2. Try saving with a blank problem. Nothing should be saved.
3. Restart the app and check that the inquiry is still there.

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
