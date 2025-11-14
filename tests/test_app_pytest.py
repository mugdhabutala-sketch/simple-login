# tests/test_app_pytest.py
# Playwright pytest tests for the simple-login Flask app.
#
# Requirements:
#   pip install pytest pytest-playwright
#   python -m playwright install
#
# Run:
#   pytest -q
#
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

BASE = "http://127.0.0.1:5000"
DB_PATH = Path("users.db").resolve()


def ensure_test_user(username="Mugdha", password="zcpl@123"):
    """
    Ensure a test user exists in the sqlite users.db used by the Flask app.
    Creates the 'user' table if it doesn't exist (simple fallback).
    """
    # Ensure DB file exists and table exists
    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    # Create table if missing (schema matches the SQLAlchemy User model used in app.py)
    cur.execute(
        """CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE,
            password_hash VARCHAR(200)
        )"""
    )
    conn.commit()

    # Insert if not exists
    cur.execute("SELECT id FROM user WHERE username = ?", (username,))
    if not cur.fetchone():
        pw_hash = generate_password_hash(password)
        cur.execute("INSERT INTO user (username, password_hash) VALUES (?, ?)", (username, pw_hash))
        conn.commit()

    conn.close()


def login_via_ui(page, username="Mugdha", password="zcpl@123"):
    """
    Helper to log in via the UI. Assumes login page at /login and 'button[type=submit]' submits form.
    """
    page.goto(f"{BASE}/login")
    page.wait_for_selector('input[name="username"]', timeout=8000)
    page.fill('input[name="username"]', username)
    page.fill('input[name="password"]', password)
    # Click the login button (adjust selector if your login button differs)
    page.click('button[type="submit"]')
    # Wait for redirect to dashboard
    page.wait_for_url("**/dashboard", timeout=10000)


def test_login_and_dashboard(page):
    """
    1) Ensure test user exists.
    2) Visit login, perform login, assert we land on /dashboard.
    """
    ensure_test_user()
    login_via_ui(page)
    assert page.url.startswith(f"{BASE}/dashboard"), f"Expected to be on dashboard but on {page.url}"


def test_users_page_navigation(page):
    """
    1) Ensure user exists and perform login.
    2) From dashboard, click the Users link in the sidebar.
    3) Verify we end up on /users and the table exists with at least one row.
    """
    ensure_test_user()
    login_via_ui(page)

    # Wait for sidebar link and click it. Uses href which is stable.
    page.wait_for_selector('a[href="/users"]', timeout=8000)
    page.click('a[href="/users"]')

    # Wait for users page to load and table to appear
    page.wait_for_url("**/users", timeout=10000)
    page.wait_for_selector('table.users-table', timeout=8000)

    # Check at least one row in tbody
    rows = page.locator('table.users-table tbody tr').count()
    assert rows >= 1, f"Expected at least 1 user row, found {rows}"


def test_project_details_link(page):
    """
    1) Ensure user exists and perform login.
    2) From dashboard click Project Details link.
    3) Verify the Google Sheet button/link exists and points to docs.google.com.
    """
    ensure_test_user()
    login_via_ui(page)

    page.wait_for_selector('a[href="/project_details"]', timeout=8000)
    page.click('a[href="/project_details"]')

    page.wait_for_url("**/project_details", timeout=10000)
    # wait for the excel/google sheet button
    page.wait_for_selector('a.excel-btn', timeout=8000)
    btn = page.locator('a.excel-btn').first
    href = btn.get_attribute('href')
    assert href and "docs.google.com" in href, f"Expected google sheet link but got: {href}"

def test_testimonial_page(page):
    """4) Verify Testimonial page loads correctly, shows both Client & Team sections."""
    ensure_test_user()
    login_via_ui(page)

    page.wait_for_selector('a[href="/testimonial"]', timeout=8000)
    page.click('a[href="/testimonial"]')
    page.wait_for_url("**/testimonial", timeout=10000)

    # Check heading
    heading = page.locator("h1, h2").first.inner_text().lower()
    assert "testimonial" in heading, "Heading does not contain 'testimonial'"

    # Check client testimonial text
    assert "Working with Mugdha" in page.locator("body").inner_text()

    # Check Team section if exists
    team_tab = page.locator("button:has-text('Team'), .tab:has-text('Team')")
    if team_tab.count() > 0:
        team_tab.first.click()
        page.wait_for_timeout(1000)
        assert (
            "Hardworking and dedicated" in page.locator("body").inner_text()
        ), "Team testimonial text not found"