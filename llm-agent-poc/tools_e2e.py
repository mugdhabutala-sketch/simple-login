# tools_e2e.py
import asyncio
from playwright.async_api import async_playwright


async def run_e2e_login(
    url: str,
    username: str,
    password: str,
    user_selector: str = "input[name='username']",
    pass_selector: str = "input[name='password']",
    submit_selector: str = "button[type='submit']",
    expected_redirect: str = "/dashboard"
):
    """
    E2E login flow for your Flask app.
    """

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            # Visit login page
            await page.goto(url, timeout=60000)

            # Fill form
            await page.fill(user_selector, username)
            await page.fill(pass_selector, password)

            # Submit form
            await page.click(submit_selector)

            # Wait for redirect
            await page.wait_for_load_state("networkidle")

            current_url = page.url

            # Screenshot
            screenshot_path = "login_result.png"
            await page.screenshot(path=screenshot_path)

            # Validate redirect
            success = expected_redirect in current_url

            await browser.close()

            return {
                "success": success,
                "message": f"Redirected to: {current_url}",
                "expected": expected_redirect,
                "screenshot": screenshot_path,
                "final_url": current_url
            }

        except Exception as e:
            await browser.close()
            return {
                "success": False,
                "message": str(e),
                "screenshot": None
            }


def run_e2e_login_sync(
    url, username, password,
    user_sel="input[name='username']",
    pass_sel="input[name='password']",
    submit_sel="button[type='submit']",
    expected_redirect="/dashboard"
):
    return asyncio.run(
        run_e2e_login(
            url, username, password,
            user_sel, pass_sel, submit_sel,
            expected_redirect
        )
    )
