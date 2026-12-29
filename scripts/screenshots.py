"""Capture the README screenshots. Backend and frontend must be running.

Usage:  python scripts/screenshots.py assets
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

assets = Path(sys.argv[1])
chrome = {"executable_path": sys.argv[2]} if len(sys.argv) > 2 else {"channel": "chrome"}
WIDTH, HEIGHT = 1600, 900
PAGES = {
    "Dashboard": "Dashboard.png",
    "Strategy Explorer": "Strategy Explorer.png",
    "Alpha Lab": "AlphaLab.png",
    "Market View": "Market_View.png",
    "Portfolio": "Portfolio.png",
}

if not assets.is_dir():
    sys.exit(f"Folder not found: {assets}")

with sync_playwright() as p:
    browser = p.chromium.launch(**chrome)
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=2)
    page.goto("http://localhost:5173")
    page.get_by_text("Last Price").wait_for(timeout=120000)
    page.wait_for_load_state("networkidle", timeout=120000)
    for name, filename in PAGES.items():
        page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
        page.locator("nav button", has_text=name).click()
        page.wait_for_function("!document.body.innerText.includes('Loading')", timeout=120000)
        # Grow the window to the page height so nothing is cut off.
        height = page.evaluate("document.documentElement.scrollHeight")
        page.set_viewport_size({"width": WIDTH, "height": max(HEIGHT, height)})
        page.mouse.move(WIDTH - 5, 5)
        page.wait_for_timeout(2500)  # let chart animations finish
        page.screenshot(path=str(assets / filename))
        print("saved", filename)
    browser.close()
