import time
import re
from playwright.sync_api import sync_playwright
from screenshot_utils import screenshot_path

def test_workflow_and_adjustable_panel():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1600, 'height': 960})
        page = context.new_page()

        print("[1] Navigating to LogiLink Cockpit on http://127.0.0.1:8006 ...")
        page.goto('http://127.0.0.1:8006', wait_until='networkidle')
        page.wait_for_timeout(1000)

        # 1. Emoji audit
        body_text = page.inner_text('body')
        emoji_pattern = re.compile(r'[\U0001F300-\U0001F9FF\U00002600-\U000026FF\U00002700-\U000027BF]')
        emojis_found = emoji_pattern.findall(body_text)
        print(f"[2] Emoji audit in initial DOM text: {len(emojis_found)} found -> {emojis_found}")
        assert len(emojis_found) == 0, f"Emojis found: {emojis_found}"

        # Capture initial layout (block diagram check)
        page.screenshot(path=screenshot_path("flow_v5_clean_diagram.png"))
        print("[3] Captured initial block diagram: flow_v5_clean_diagram.png")

        # Check nodes are rendered
        agent_nodes = page.locator('.react-flow__node-agent').count()
        print(f"[4] Agent nodes on canvas: {agent_nodes} (expected 4)")
        assert agent_nodes == 4, f"Expected 4 agent nodes, got {agent_nodes}"

        # Check resize handle presence
        resize_handle = page.locator('div[title*="Drag horizontally"]')
        assert resize_handle.count() > 0, "Resize splitter handle not found!"
        print("[5] Resize splitter handle confirmed present.")

        # 2. Trigger Scenario SHP-7701
        print("[6] Triggering Scenario SHP-7701 (Cold Chain Breach)...")
        # Clicking the scenario automatically starts the pipeline run
        page.click('text=SHP-7701 Pharma Cold Chain Breach')

        # Wait for resolution to render (stream completes)
        print("[7] Waiting for workflow execution and synthesized resolution (up to 75s)...")
        page.wait_for_selector('text=Operational Synthesis & Action Guidance', timeout=75000)
        page.wait_for_selector('.markdown-body table', timeout=15000)
        page.wait_for_timeout(1500)

        # Check emoji audit after execution
        exec_text = page.inner_text('body')
        exec_emojis = emoji_pattern.findall(exec_text)
        print(f"[8] Emoji audit after execution: {len(exec_emojis)} found -> {exec_emojis}")
        assert len(exec_emojis) == 0, f"Emojis found after execution: {exec_emojis}"

        # Measure panel width before drag
        inspector_box = page.locator('div:has(> #tab-resolution)').first.bounding_box()
        # Find the actual right panel container
        right_panel = page.locator('div:has(> div[title*="Drag horizontally"])').first
        panel_box_before = right_panel.bounding_box()
        print(f"[9] Right panel width before drag: {panel_box_before['width']}px")

        page.screenshot(path=screenshot_path("flow_v5_resolution_initial.png"))
        print("[10] Captured initial resolution: flow_v5_resolution_initial.png")

        # 3. Drag the resize splitter to expand the panel
        handle_box = resize_handle.bounding_box()
        print(f"[11] Dragging resize handle from x={handle_box['x']}, y={handle_box['y'] + 100} ...")
        
        # Start drag
        page.mouse.move(handle_box['x'] + handle_box['width'] / 2, handle_box['y'] + 200)
        page.mouse.down()
        # Drag left by 280px to make the panel 280px wider
        page.mouse.move(handle_box['x'] - 280, handle_box['y'] + 200, steps=10)
        page.mouse.up()
        page.wait_for_timeout(500)

        panel_box_after = right_panel.bounding_box()
        print(f"[12] Right panel width after drag: {panel_box_after['width']}px")
        assert panel_box_after['width'] > panel_box_before['width'] + 200, "Panel width did not increase as expected!"

        # Check table headers and content visibility
        table_headers = page.locator('.markdown-body th').all_inner_texts()
        print(f"[13] Markdown table headers visible: {table_headers}")
        assert "Schritt" in table_headers and "Maßnahme" in table_headers, "Table headers not properly found!"

        page.screenshot(path=screenshot_path("flow_v5_resolution_resized.png"))
        print("[14] Captured resized resolution: flow_v5_resolution_resized.png")

        # 4. Test Double-click maximize
        print("[15] Testing double-click maximize on handle...")
        handle_box_now = resize_handle.bounding_box()
        page.mouse.dblclick(handle_box_now['x'] + handle_box_now['width'] / 2, handle_box_now['y'] + 150)
        page.wait_for_timeout(500)
        panel_box_max = right_panel.bounding_box()
        print(f"[16] Right panel width after double-click maximize: {panel_box_max['width']}px")
        assert panel_box_max['width'] >= 1000, f"Expected maximized width >= 1000, got {panel_box_max['width']}"

        page.screenshot(path=screenshot_path("flow_v5_resolution_maximized.png"))
        print("[17] Captured maximized resolution: flow_v5_resolution_maximized.png")

        # 5. Restore standard width
        page.click('#toggle-maximize-button')
        page.wait_for_timeout(400)

        # 6. Test Component Inspector tab with Agent selection
        print("[18] Inspecting Escalation Agent...")
        page.click('button:has-text("Escalation Specialist")')
        page.wait_for_timeout(500)
        page.screenshot(path=screenshot_path("flow_v5_escalation_agent_inspected.png"))
        print("[19] Captured Escalation Agent inspection: flow_v5_escalation_agent_inspected.png")

        browser.close()
        print("ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    test_workflow_and_adjustable_panel()
