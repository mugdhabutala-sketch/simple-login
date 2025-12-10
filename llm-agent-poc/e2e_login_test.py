import asyncio
from playwright.async_api import async_playwright

APP_URL = "http://127.0.0.1:5000/login"

async def run_test():
    print("\n=== Starting End-to-End Login Test ===")
    
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False) 
        page = await browser.new_page()

        print(f"Opening: {APP_URL}")
        await page.goto(APP_URL)

        # --- CORRECTED SELECTORS ---
        await page.fill("input[name='username']", "Mugdha")
        await page.fill("input[name='password']", "zcpl@123")

        await page.click("button[type='submit']")

        await page.wait_for_timeout(1000)

        # Verify redirect
        current_url = page.url
        print("Current URL:", current_url)

        if "/dashboard" in current_url:
            print("✅ Login Test Passed — Dashboard Loaded!")
        else:
            print("❌ Login Test Failed — Did NOT redirect to dashboard")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_test())
