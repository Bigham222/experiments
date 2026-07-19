#!/usr/bin/env python3
"""
Run this ONCE to save your Instagram login session.

Usage:
    python setup.py

A browser window will open. Log in to Instagram normally,
then wait — the session saves automatically and the window closes.
You only need to re-run this if Instagram logs you out.
"""

import asyncio
from pathlib import Path

COOKIES_FILE = Path("cookies.json")
TARGET_URL = "https://www.instagram.com"


async def main() -> None:
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized"],
        )
        context = await browser.new_context(no_viewport=True)
        page = await context.new_page()

        print("Opening Instagram...")
        await page.goto(TARGET_URL, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        # Let the page settle so we can check the URL
        await page.wait_for_timeout(2000)

        if "accounts/login" not in page.url:
            print("Already logged in!")
        else:
            print("\nPlease log in to Instagram in the browser window.")

        print("\nOnce you can see your Instagram home feed (stories at the top),")
        print("keep the browser open and press ENTER in THIS terminal window.")
        print("(Do NOT close the browser first!)\n")

        # Run input() in a thread so the asyncio event loop stays alive
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, input, "press ENTER here to save your session >>> ")

        # Save cookies IMMEDIATELY — before touching the page for anything else
        try:
            await context.storage_state(path=str(COOKIES_FILE))
            print(f"\nSession saved to: {COOKIES_FILE.resolve()}")
        except Exception as e:
            print(f"\nERROR saving session: {e}")
            print("The browser was probably closed before pressing Enter.")
            print("Run setup.py again and don't close the browser window.")
            return

        # Optional: dismiss any leftover popups
        for text in ["Not Now", "Not now", "Skip", "Cancel"]:
            try:
                await page.click(f'button:has-text("{text}")', timeout=1000)
            except Exception:
                pass

        print("Closing browser...")
        try:
            await browser.close()
        except Exception:
            pass


if __name__ == "__main__":
    asyncio.run(main())
