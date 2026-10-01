"""Playwright browser verification of E2E realistic scenarios in AgentSwarm UI."""

import asyncio
import re
from playwright.async_api import async_playwright
from screenshot_utils import screenshot_path, screenshots_dir


async def verify_ui():
    screenshots_dir()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1600, "height": 950})
        page = await context.new_page()

        try:
            print("[UI-TEST] Navigating to AgentSwarm Cockpit on http://localhost:8006...")
            await page.goto("http://localhost:8006", wait_until="networkidle")
            await page.wait_for_timeout(2000)

            # 1. Capture initial state
            initial_shot = screenshot_path("flow_v7_e2e_initial.png")
            await page.screenshot(path=str(initial_shot))
            print(f"[UI-TEST] Saved initial cockpit state to {initial_shot}")

            # 2. Check for scenario starter buttons
            starter_cards = page.locator(".scenario-card")
            count = await starter_cards.count()
            print(f"[UI-TEST] Found {count} scenario quick-starter cards.")
            assert count == 5, f"Expected 5 scenario cards, found {count}"

            # 3. Click Incident Triage scenario
            scenario_triage = page.locator("#scenario-incidenttriage")
            print("[UI-TEST] Clicking INCIDENT-TRIAGE (Service Incident & Outage Triage)...")
            await scenario_triage.click()

            # 4. Wait until execution finishes:
            print("[UI-TEST] Waiting for multi-agent pipeline execution to complete...")
            try:
                await page.wait_for_selector("button:has-text('Executing Triage...')", timeout=5000)
                print("[UI-TEST] Pipeline is running...")
            except Exception:
                pass

            # Wait until 'Executing Triage...' is gone and 'Execute Pipeline' is back
            await page.wait_for_selector("button:has-text('Execute Pipeline'):not([disabled])", timeout=60000)
            print("[UI-TEST] Pipeline completed successfully!")
            await page.wait_for_timeout(2000)

            # 5. Capture completed execution screenshot with synthesized resolution
            completed_shot = screenshot_path("flow_v7_e2e_7701_completed.png")
            await page.screenshot(path=str(completed_shot))
            print(f"[UI-TEST] Saved completed scenario run to {completed_shot}")

            # 6. Switch to Component Inspector tab
            tab_inspector = page.locator("#tab-inspector")
            if await tab_inspector.is_visible():
                await tab_inspector.click()
                await page.wait_for_timeout(1000)

            # 7. Click on Analyst Agent Node to inspect telemetry & anomalies payload
            analyst_card = page.locator("#agent-card-analyst-agent")
            if await analyst_card.is_visible():
                await analyst_card.click()
            else:
                analyst_node = page.locator(".react-flow__node-agent:has-text('Analyst')").first
                await analyst_node.click()
            await page.wait_for_timeout(1000)
            inv_shot = screenshot_path("flow_v7_e2e_inventory_inspected.png")
            await page.screenshot(path=str(inv_shot))
            print(f"[UI-TEST] Saved analyst inspector to {inv_shot}")

            # 8. Click on Reviewer Agent Node to inspect compliance & audit ticket
            reviewer_card = page.locator("#agent-card-reviewer-agent")
            if await reviewer_card.is_visible():
                await reviewer_card.click()
            else:
                reviewer_node = page.locator(".react-flow__node-agent:has-text('Reviewer')").first
                await reviewer_node.click()
            await page.wait_for_timeout(1000)
            esc_shot = screenshot_path("flow_v7_e2e_escalation_inspected.png")
            await page.screenshot(path=str(esc_shot))
            print(f"[UI-TEST] Saved reviewer inspector to {esc_shot}")

            # 9. Check for zero emojis across entire DOM
            page_text = await page.inner_text("body")
            emoji_pattern = re.compile(r"[\U00010000-\U0010ffff\uD800-\uDFFF\u2600-\u27BF]")
            emojis_in_dom = emoji_pattern.findall(page_text)
            assert not emojis_in_dom, f"Emojis detected in DOM: {emojis_in_dom}"
            print(f"[UI-TEST] Zero emojis verified across UI DOM: {len(emojis_in_dom)} emojis found.")

            # 10. Switch back to resolution tab and maximize to full screen width
            tab_resolution = page.locator("#tab-resolution")
            await tab_resolution.click()
            await page.wait_for_timeout(1000)

            maximize_btn = page.locator("#toggle-maximize-button")
            if await maximize_btn.is_visible():
                await maximize_btn.click()
                await page.wait_for_timeout(1000)
                max_shot = screenshot_path("flow_v7_e2e_resolution_maximized.png")
                await page.screenshot(path=str(max_shot))
                print(f"[UI-TEST] Saved maximized resolution to {max_shot}")

            print("[SUCCESS] All UI E2E Scenario verifications passed perfectly!")
        except Exception:
            failure_shot = screenshot_path("failure.png")
            await page.screenshot(path=str(failure_shot), full_page=True)
            print(f"[UI-TEST] Saved failure screenshot to {failure_shot}")
            raise
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_ui())
