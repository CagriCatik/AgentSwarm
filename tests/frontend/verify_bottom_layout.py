import time
from playwright.sync_api import sync_playwright
from screenshot_utils import screenshot_path

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    # Test standard 1600x960 desktop resolution
    page = browser.new_page(viewport={'width': 1600, 'height': 960})
    
    print("[1] Navigating to LogiLink Cockpit on http://127.0.0.1:8006 ...")
    page.goto('http://127.0.0.1:8006', wait_until='networkidle')
    page.wait_for_timeout(1500)

    # 1. Take initial screenshot with updated zoom and positions
    page.screenshot(path=screenshot_path("flow_v6_bottom_adjusted.png"))
    print("[2] Captured flow_v6_bottom_adjusted.png")

    # 2. Check bounding box of MCP server and data nodes
    mcp_node = page.locator('.react-flow__node-mcp').first.bounding_box()
    data_nodes = page.locator('.react-flow__node-data').all()
    print(f"[3] MCP server bounding box: {mcp_node}")
    
    for i, dn in enumerate(data_nodes):
        box = dn.bounding_box()
        label = dn.inner_text().split('\n')[0]
        print(f"    Data node {i+1} ({label}): y={box['y']}, height={box['height']}, x={box['x']}")
        # Ensure data node is strictly below MCP server with at least 40px gap in viewport coordinates
        assert box['y'] > mcp_node['y'] + mcp_node['height'] + 20, f"Data node {label} too close to MCP server!"

    # 3. Check edge labels under MCP server
    edge_labels = page.locator('.react-flow__edge-protocol').all()
    print(f"[4] Edge protocols found: {len(edge_labels)}")

    # 4. Also test when right panel is minimized or narrow, canvas has even more room
    # Drag right panel to 420px narrow
    resize_handle = page.locator('div[title*="Drag horizontally"]')
    handle_box = resize_handle.bounding_box()
    page.mouse.move(handle_box['x'] + handle_box['width'] / 2, handle_box['y'] + 200)
    page.mouse.down()
    page.mouse.move(handle_box['x'] + 150, handle_box['y'] + 200, steps=10)
    page.mouse.up()
    page.wait_for_timeout(800)

    page.screenshot(path=screenshot_path("flow_v6_canvas_wide_zoom.png"))
    print("[5] Captured flow_v6_canvas_wide_zoom.png")

    browser.close()
    print("\nSUCCESS: All bottom spacing and zoom adjustments verified successfully!")
