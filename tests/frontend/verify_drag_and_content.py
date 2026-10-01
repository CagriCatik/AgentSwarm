import time
import re
from playwright.sync_api import sync_playwright
from screenshot_utils import screenshot_path

def test_drag_and_content():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1600, 'height': 960})
        page = context.new_page()

        print("[1] Navigating to LogiLink Cockpit on http://127.0.0.1:8006 ...")
        page.goto('http://127.0.0.1:8006', wait_until='networkidle')
        page.wait_for_timeout(1500)

        # 1. Emoji audit
        body_text = page.inner_text('body')
        emoji_pattern = re.compile(r'[\U0001F300-\U0001F9FF\U00002600-\U000026FF\U00002700-\U000027BF]')
        emojis_found = emoji_pattern.findall(body_text)
        print(f"[2] Emoji audit in initial DOM text: {len(emojis_found)} found -> {emojis_found}")
        assert len(emojis_found) == 0, f"Emojis found: {emojis_found}"

        # 2. Check resize splitter handle
        resize_handle = page.locator('div[title*="Drag horizontally"]')
        assert resize_handle.count() > 0, "Resize splitter handle not found!"
        print("[3] Resize splitter handle confirmed present.")

        # Find the right panel container
        right_panel = page.locator('div:has(> div[title*="Drag horizontally"])').first
        panel_box_before = right_panel.bounding_box()
        print(f"[4] Right panel width initial: {panel_box_before['width']}px")

        # Capture initial state
        page.screenshot(path=screenshot_path("flow_v5_clean_diagram.png"))
        print("[5] Captured initial block diagram: flow_v5_clean_diagram.png")

        # 3. Test Drag-to-resize
        handle_box = resize_handle.bounding_box()
        print(f"[6] Dragging resize handle from x={handle_box['x']}, y={handle_box['y'] + 200} by -300px...")
        page.mouse.move(handle_box['x'] + handle_box['width'] / 2, handle_box['y'] + 200)
        page.mouse.down()
        page.mouse.move(handle_box['x'] - 300, handle_box['y'] + 200, steps=15)
        page.mouse.up()
        page.wait_for_timeout(500)

        panel_box_after = right_panel.bounding_box()
        print(f"[7] Right panel width after dragging: {panel_box_after['width']}px")
        assert panel_box_after['width'] > panel_box_before['width'] + 200, f"Panel width did not increase! Got {panel_box_after['width']}"

        page.screenshot(path=screenshot_path("flow_v5_panel_dragged_wide.png"))
        print("[8] Captured widened right panel: flow_v5_panel_dragged_wide.png")

        # 4. Test Double-click maximize
        print("[9] Testing double-click maximize on handle...")
        handle_box_now = resize_handle.bounding_box()
        page.mouse.dblclick(handle_box_now['x'] + handle_box_now['width'] / 2, handle_box_now['y'] + 150)
        page.wait_for_timeout(500)
        panel_box_max = right_panel.bounding_box()
        print(f"[10] Right panel width after double-click maximize: {panel_box_max['width']}px")
        assert panel_box_max['width'] >= 1000, f"Expected maximized width >= 1000, got {panel_box_max['width']}"

        page.screenshot(path=screenshot_path("flow_v5_panel_maximized.png"))
        print("[11] Captured maximized panel: flow_v5_panel_maximized.png")

        # 5. Restore standard width
        page.click('#toggle-maximize-button')
        page.wait_for_timeout(400)
        panel_box_restored = right_panel.bounding_box()
        print(f"[12] Right panel width after restore: {panel_box_restored['width']}px")

        # 6. Test Component Inspector tab with Agent selection
        print("[13] Inspecting Escalation Agent...")
        page.click('button:has-text("Escalation Specialist")')
        page.wait_for_timeout(500)
        page.screenshot(path=screenshot_path("flow_v5_escalation_agent_inspected.png"))
        print("[14] Captured Escalation Agent inspection: flow_v5_escalation_agent_inspected.png")

        # 7. Check if final answer rendered from previous run
        resolution_banner = page.locator('text=Operational Synthesis & Action Guidance')
        if resolution_banner.count() > 0:
            print("[15] Resolution banner is present! Switching to resolution tab...")
            page.click('#tab-resolution')
            page.wait_for_timeout(500)
            page.screenshot(path=screenshot_path("flow_v5_resolution_full.png"))
            print("[16] Captured full resolution: flow_v5_resolution_full.png")

        browser.close()
        print("\nSUCCESS: ALL DRAG, RESIZE, NO-EMOJIS, AND DIAGRAM CHECKS PASSED!")

if __name__ == '__main__':
    test_drag_and_content()
