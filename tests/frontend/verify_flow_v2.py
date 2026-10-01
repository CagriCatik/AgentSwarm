import sys
import time
from playwright.sync_api import sync_playwright
from screenshot_utils import screenshot_path

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        print("Navigating to http://localhost:8006...")
        page.goto("http://localhost:8006", wait_until="networkidle", timeout=30000)
        time.sleep(2)

        # 1. Initial State (Check no white box behind Output)
        init_shot = screenshot_path("flow_v2_initial.png")
        page.screenshot(path=init_shot)
        print(f"Captured initial canvas screenshot: {init_shot}")

        # 2. Click preset scenario
        print("Clicking 'SHP-4711 Hub Delay & SOP' scenario button...")
        scenario_btn = page.locator("text=SHP-4711 Hub Delay & SOP").first
        if scenario_btn.is_visible():
            scenario_btn.click()
        else:
            page.locator("text=Run Pipeline").first.click()

        # 3. Wait for resolution to render
        print("Waiting for pipeline run to progress...")
        for i in range(40):
            time.sleep(1)
            advice = page.locator(".markdown-body")
            if advice.count() > 0:
                print(f"Markdown resolution rendered after {i+1}s!")
                break

        time.sleep(3)

        # 4. Click Shipment Agent node on canvas
        try:
            shipment_node = page.locator("text=Shipment Agent").first
            if shipment_node.is_visible():
                shipment_node.click()
                time.sleep(1)
        except Exception as e:
            print(f"Node click error: {e}")

        # 5. Capture final view showing rendered markdown + clean graph + inspector
        final_shot = screenshot_path("flow_v2_live_markdown.png")
        page.screenshot(path=final_shot)
        print(f"Captured final view screenshot: {final_shot}")

        browser.close()

if __name__ == "__main__":
    run()
