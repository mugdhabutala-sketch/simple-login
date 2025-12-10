# tools.py
import requests
from playwright.sync_api import sync_playwright

def fetch_url(url):
    r = requests.get(url, timeout=10)
    return {"status": r.status_code, "title_snippet": r.text[:400]}

def browse_and_check(url, selector):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=15000)
        found = page.query_selector(selector) is not None
        text = page.inner_text(selector) if found else ""
        browser.close()
        return {"selector_found": found, "text": text}
