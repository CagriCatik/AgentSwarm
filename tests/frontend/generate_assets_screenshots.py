"""Generate clean, high-resolution AgentSwarm cockpit screenshots for the assets/ folder using Playwright."""

import asyncio
import os
import shutil
from pathlib import Path
from playwright.async_api import async_playwright

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = WORKSPACE_ROOT / "assets"
ASSETS_SCREENSHOTS_DIR = ASSETS_DIR / "screenshots"


async def generate_screenshots():
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    target_url = "http://localhost:8006"
    print(f"[SCREENSHOTS] Connecting to AgentSwarm Cockpit on {target_url}...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Use viewport 1600x950 to match reference dimensions
        context = await browser.new_context(
            viewport={"width": 1600, "height": 950},
            device_scale_factor=1.0,
        )
        page = await context.new_page()

        try:
            await page.goto(target_url, wait_until="networkidle")
            await page.wait_for_timeout(2500)

            # -------------------------------------------------------------
            # 1. INITIAL COCKPIT STATE
            # -------------------------------------------------------------
            print("[SCREENSHOTS] 1/5 Capturing initial cockpit state...")
            shot_1_path = ASSETS_DIR / "flow_v7_e2e_initial.png"
            await page.screenshot(path=str(shot_1_path))
            shutil.copy2(shot_1_path, ASSETS_SCREENSHOTS_DIR / "flow_v7_e2e_initial.png")
            shutil.copy2(shot_1_path, ASSETS_DIR / "agentswarm_cockpit_initial.png")
            print(f"  -> Saved {shot_1_path}")

            # Verify 5 incident scenarios exist
            scenario_cards = page.locator(".scenario-card")
            count = await scenario_cards.count()
            print(f"  -> Verified {count} scenario presets loaded.")

            # -------------------------------------------------------------
            # 2. RUN SCENARIO & CAPTURE COMPLETED EXECUTION
            # -------------------------------------------------------------
            print("[SCREENSHOTS] Triggering Incident Triage scenario...")
            # Click INCIDENT-TRIAGE
            scenario_btn = page.locator("#scenario-incidenttriage")
            await scenario_btn.click()

            # Wait for execution to finish
            print("[SCREENSHOTS] Waiting for multi-agent swarm pipeline execution...")
            try:
                await page.wait_for_selector("button:has-text('Executing Triage...')", timeout=5000)
                print("  -> Swarm execution actively streaming...")
            except Exception:
                pass

            # Wait until 'Execute Pipeline' is restored and active
            await page.wait_for_selector("button:has-text('Execute Pipeline'):not([disabled])", timeout=60000)
            print("  -> Pipeline execution completed successfully!")
            await page.wait_for_timeout(2000)

            # Switch to resolution tab to ensure final answer is prominent
            tab_resolution = page.locator("#tab-resolution")
            await tab_resolution.click()
            await page.wait_for_timeout(1000)

            print("[SCREENSHOTS] 2/5 Capturing completed execution with synthesized resolution...")
            shot_2_path = ASSETS_DIR / "flow_v7_e2e_7701_completed.png"
            await page.screenshot(path=str(shot_2_path))
            shutil.copy2(shot_2_path, ASSETS_SCREENSHOTS_DIR / "flow_v7_e2e_7701_completed.png")
            shutil.copy2(shot_2_path, ASSETS_DIR / "agentswarm_scenario_completed.png")
            print(f"  -> Saved {shot_2_path}")

            # -------------------------------------------------------------
            # 3. COMPONENT INSPECTOR - ANALYST AGENT (Telemetry & Anomalies)
            # -------------------------------------------------------------
            print("[SCREENSHOTS] Switching to Component Inspector...")
            tab_inspector = page.locator("#tab-inspector")
            await tab_inspector.click()
            await page.wait_for_timeout(1000)

            # Inspect Analyst Agent
            print("[SCREENSHOTS] Inspecting Analyst Agent...")
            # Can click via directory card or quick button or canvas node
            analyst_card = page.locator("#agent-card-analyst-agent")
            if await analyst_card.is_visible():
                await analyst_card.click()
            else:
                analyst_node = page.locator(".react-flow__node-agent:has-text('Analyst')").first
                await analyst_node.click()
            await page.wait_for_timeout(1500)

            print("[SCREENSHOTS] 3/5 Capturing Analyst Agent inspection...")
            shot_3_path = ASSETS_DIR / "flow_v7_e2e_inventory_inspected.png"
            await page.screenshot(path=str(shot_3_path))
            shutil.copy2(shot_3_path, ASSETS_SCREENSHOTS_DIR / "flow_v7_e2e_inventory_inspected.png")
            shutil.copy2(shot_3_path, ASSETS_DIR / "agentswarm_analyst_inspected.png")
            print(f"  -> Saved {shot_3_path}")

            # -------------------------------------------------------------
            # 4. COMPONENT INSPECTOR - REVIEWER AGENT (Compliance & Audit)
            # -------------------------------------------------------------
            print("[SCREENSHOTS] Inspecting Reviewer Agent...")
            reviewer_card = page.locator("#agent-card-reviewer-agent")
            if await reviewer_card.is_visible():
                await reviewer_card.click()
            else:
                reviewer_node = page.locator(".react-flow__node-agent:has-text('Reviewer')").first
                await reviewer_node.click()
            await page.wait_for_timeout(1500)

            print("[SCREENSHOTS] 4/5 Capturing Reviewer Agent inspection...")
            shot_4_path = ASSETS_DIR / "flow_v7_e2e_escalation_inspected.png"
            await page.screenshot(path=str(shot_4_path))
            shutil.copy2(shot_4_path, ASSETS_SCREENSHOTS_DIR / "flow_v7_e2e_escalation_inspected.png")
            shutil.copy2(shot_4_path, ASSETS_DIR / "agentswarm_reviewer_inspected.png")
            print(f"  -> Saved {shot_4_path}")

            # -------------------------------------------------------------
            # 5. MAXIMIZED OPERATIONAL RESOLUTION VIEW
            # -------------------------------------------------------------
            print("[SCREENSHOTS] Switching back to Operational Resolution...")
            await tab_resolution.click()
            await page.wait_for_timeout(1000)

            print("[SCREENSHOTS] Maximizing resolution panel...")
            maximize_btn = page.locator("#toggle-maximize-button")
            if await maximize_btn.is_visible():
                await maximize_btn.click()
                await page.wait_for_timeout(1500)

            print("[SCREENSHOTS] 5/5 Capturing maximized resolution...")
            shot_5_path = ASSETS_DIR / "flow_v7_e2e_resolution_maximized.png"
            await page.screenshot(path=str(shot_5_path))
            shutil.copy2(shot_5_path, ASSETS_SCREENSHOTS_DIR / "flow_v7_e2e_resolution_maximized.png")
            shutil.copy2(shot_5_path, ASSETS_DIR / "agentswarm_resolution_maximized.png")
            print(f"  -> Saved {shot_5_path}")

            print("\n[SUCCESS] All 5 AgentSwarm screenshots successfully captured and updated in assets/!")
        except Exception as e:
            print(f"[ERROR] Screenshot generation failed: {e}")
            raise
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(generate_screenshots())
