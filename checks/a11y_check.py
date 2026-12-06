"""Keyboard-only and phone-width checks of the intake slice against a running app."""
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1]
results = []

def record(name, ok, detail=""):
    results.append((name, ok, detail))

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

    # ---- keyboard only, desktop width ----
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(BASE + "/")
    page.keyboard.press("Tab")
    record("First Tab lands on skip link", page.evaluate("document.activeElement.textContent.trim()") == "Skip to main content")
    page.keyboard.press("Enter")
    record("Skip link moves to #main", page.url.endswith("#main"))

    order = []
    for _ in range(6):
        page.keyboard.press("Tab")
        order.append(page.evaluate("document.activeElement.id || document.activeElement.textContent.trim()"))
    record("Tab order after skip: label, bike, problem, day, submit", order[:5] == ["rider_label", "bike_type", "problem", "preferred_day", "Save inquiry"], str(order[:5]))

    # submit invalid with keyboard only
    page.goto(BASE + "/")
    page.focus("#rider_label")
    page.keyboard.type("Rider 3")
    page.keyboard.press("Tab")
    page.keyboard.press("Tab"); page.keyboard.press("Tab"); page.keyboard.press("Tab")
    record("Focus is on Save button", page.evaluate("document.activeElement.textContent.trim()") == "Save inquiry")
    with page.expect_navigation():
        page.keyboard.press("Enter")  # on submit button
    alert = page.locator("[role=alert]")
    record("Invalid keyboard submit shows role=alert errors", alert.count() == 1 and "Nothing was saved" in alert.inner_text())
    record("Entered rider label kept after error", page.input_value("#rider_label") == "Rider 3")

    # valid submit with keyboard only
    page.focus("#bike_type")
    page.keyboard.press("ArrowDown")  # city
    page.keyboard.press("Tab")
    page.keyboard.type("Chain skips under load.")
    page.keyboard.press("Tab")
    page.keyboard.type("Friday")
    with page.expect_navigation():
        page.keyboard.press("Enter")  # Enter in text input submits form
    if "/inquiries/" not in page.url:
        print("DEBUG errors:", page.locator("[role=alert]").all_inner_texts())
    record("Valid keyboard submit reaches receipt", "/inquiries/" in page.url and "Pending review" in page.content(), page.url)

    # focus visible
    page.goto(BASE + "/")
    page.keyboard.press("Tab")
    outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
    record("Focused element has visible outline", outline not in ("none", ""), outline)
    page.close()

    # ---- phone width ----
    phone = browser.new_page(viewport={"width": 375, "height": 740}, device_scale_factor=2, is_mobile=True)
    for path in ["/", "/queue"]:
        phone.goto(BASE + path)
        overflow = phone.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        record(f"No horizontal scroll at 375px on {path}", not overflow)
    phone.goto(BASE + "/")
    phone.screenshot(path="checks/phone_intake.png", full_page=True)
    phone.goto(BASE + "/queue")
    phone.screenshot(path="checks/phone_queue.png", full_page=True)
    browser.close()

for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
