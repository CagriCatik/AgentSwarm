import time
from playwright.sync_api import sync_playwright
from screenshot_utils import screenshot_path

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1600, 'height': 960})
    page.goto('http://127.0.0.1:8006', wait_until='networkidle')
    page.wait_for_timeout(1000)

    # Click on Escalation Specialist in the left panel
    page.click('text=Escalation Specialist')
    page.wait_for_timeout(500)
    page.screenshot(path=screenshot_path("flow_v5_escalation_agent_inspected.png"))
    print("Captured flow_v5_escalation_agent_inspected.png successfully!")
    browser.close()
