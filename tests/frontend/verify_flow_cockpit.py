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

        # Initial Canvas Screenshot
        init_shot = screenshot_path("flow_initial_canvas.png")
        page.screenshot(path=init_shot)
        print(f"Captured initial canvas screenshot: {init_shot}")

        # Trigger Run button or Scenario button
        print("Clicking 'SHP-4711 Hub Delay & SOP' scenario button...")
        scenario_btn = page.locator("text=SHP-4711 Hub Delay & SOP").first
        if scenario_btn.is_visible():
            scenario_btn.click()
        else:
            print("Fallback: clicking Run Pipeline button...")
            page.locator("text=Run Pipeline").first.click()

        # Wait for live pipeline run to progress
        print("Waiting for pipeline run to progress...")
        for i in range(35):
            time.sleep(1)
            # Check if execution events or advice appeared
            advice = page.locator("text=Synthesized Resolution")
            if advice.count() > 0:
                print(f"Synthesized Resolution appeared after {i+1}s!")
                break

        time.sleep(3)

        # Click on Shipment Agent node on canvas to activate Node Inspector
        print("Clicking on Shipment Agent node...")
        try:
            shipment_node = page.locator("text=Shipment Agent").first
            if shipment_node.is_visible():
                shipment_node.click()
                time.sleep(1)
        except Exception as e:
            print(f"Node click error: {e}")

        # Capture live execution & inspector screenshot
        exec_shot = screenshot_path("flow_live_execution.png")
        page.screenshot(path=exec_shot)
        print(f"Captured live execution screenshot: {exec_shot}")

        browser.close()

if __name__ == "__main__":
    run()
