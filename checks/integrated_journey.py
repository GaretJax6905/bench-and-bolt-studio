"""Review 3 end-to-end journey in a real browser against a running app.

The customer's acceptance path: one city-bike inquiry from creation to Completed,
a rejected attempt to complete a Pending review inquiry, and what survives a restart.
Usage: python checks/integrated_journey.py BASE_URL [--chrome PATH] [--phase before|after]
  phase "before" runs the journey and writes checks/journey_state.txt;
  restart the app on the same database, then run phase "after".
"""
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1]
CHROME = sys.argv[sys.argv.index("--chrome") + 1] if "--chrome" in sys.argv else None
PHASE = sys.argv[sys.argv.index("--phase") + 1] if "--phase" in sys.argv else "before"
STATE = "checks/journey_state.txt"
out = []


def check(name, ok, detail=""):
    out.append(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME) if CHROME else p.chromium.launch()
    page = browser.new_page()

    if PHASE == "before":
        # create a city-bike inquiry (A) and a second one left Pending review (B)
        ids = []
        for label in ("Rider 21", "Rider 22"):
            page.goto(BASE + "/")
            page.fill("#rider_label", label)
            page.select_option("#bike_type", "city")
            page.fill("#problem", "Rear derailleur misaligned; chain drops.")
            page.fill("#preferred_day", "Saturday")
            page.click("button:has-text('Save inquiry')")
            ids.append(int(page.url.rstrip("/").split("/")[-1]))
        a, b = ids
        check("New inquiry shows Pending review", 'data-status="pending_review"' in page.content())

        # B: no Complete button while Pending review; forged complete is rejected
        page.goto(f"{BASE}/inquiries/{b}")
        check("No Complete button on a Pending review inquiry",
              page.locator("button:has-text('Complete')").count() == 0)
        resp = page.request.post(f"{BASE}/inquiries/{b}/status", form={"to": "completed"})
        check("Forged Pending review -> Completed returns 409", resp.status == 409, str(resp.status))
        check("409 page shows the inline error banner", 'data-banner="error"' in resp.text())
        page.goto(f"{BASE}/inquiries/{b}")
        check("Rejected inquiry still Pending review", 'data-status="pending_review"' in page.content())

        # A: Accept then Complete through the real buttons
        page.goto(f"{BASE}/inquiries/{a}")
        page.click("button:has-text('Accept')")
        check("Accept -> Accepted", 'data-status="accepted"' in page.content())
        page.click("button:has-text('Complete')")
        check("Complete -> Completed", 'data-status="completed"' in page.content())
        check("No more actions on a Completed inquiry",
              page.locator("form[aria-label='Change inquiry status']").count() == 0)
        check("History shows both steps",
              "Pending review → Accepted" in page.content() and "Accepted → Completed" in page.content())
        open(STATE, "w").write(f"{a} {b}")
    else:
        a, b = map(int, open(STATE).read().split())
        page.goto(f"{BASE}/inquiries/{a}")
        check("After restart: A still Completed with history",
              'data-status="completed"' in page.content() and "Accepted → Completed" in page.content())
        page.goto(f"{BASE}/inquiries/{b}")
        check("After restart: B still Pending review", 'data-status="pending_review"' in page.content())
        page.goto(f"{BASE}/queue")
        html = page.content()
        row_a = page.locator(f'tr[data-id="{a}"] td[data-status]').get_attribute("data-status")
        row_b = page.locator(f'tr[data-id="{b}"] td[data-status]').get_attribute("data-status")
        check("Queue matches request pages after restart",
              row_a == "completed" and row_b == "pending_review", f"{row_a},{row_b}")
        check("No booking or price wording in queue", "booked" not in html.lower() and "$" not in html)
    browser.close()

print("\n".join(out))
