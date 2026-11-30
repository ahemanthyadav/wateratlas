"""Browser smoke test for the built site.

Usage:  python3 tests/smoke.py [base_url] [screenshot_dir]

Needs Playwright for Python with Chromium (`playwright install chromium`) and
a running site (`npm run preview` in site/, default http://127.0.0.1:4173).
Walks the main journeys and fails on any page error or missing content.
"""
import asyncio
import sys

from playwright.async_api import async_playwright, expect

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
# Headless Chromium has no GPU; SwiftShader gives MapLibre a WebGL context.
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


async def main() -> int:
    errors: list[str] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=ARGS)
        page = await browser.new_page(viewport={"width": 1400, "height": 900})
        page.on("pageerror", lambda e: errors.append(f"page error: {e}"))
        page.on("console", lambda m: errors.append(f"console: {m.text}")
                if m.type == "error" and "favicon" not in m.text else None)

        async def shot(name: str) -> None:
            if SHOTS:
                await page.screenshot(path=f"{SHOTS}/{name}.png")

        async def step(name: str, coro) -> None:
            try:
                await coro
                print(f"  ok   {name}")
            except Exception as e:  # noqa: BLE001
                errors.append(f"{name}: {str(e).splitlines()[0]}")
                print(f"  FAIL {name}")

        # Landing: address-first.
        await page.goto(BASE + "/")
        await step("landing: headline", expect(page.get_by_role("heading", level=1)).to_contain_text("tap water"))
        await step("landing: national standing", expect(page.locator(".standing")).to_contain_text("Needs attention"))
        await step("landing: figures are numbers", expect(page.locator("#main")).not_to_contain_text("NaN"))
        await shot("landing")

        # Address -> straight to the utility's report (calls the Census geocoder).
        box = page.get_by_role("combobox", name="Search by street address")
        await box.fill("200 E Washington St, Indianapolis, IN")
        await page.get_by_role("button", name="Check my water").click()
        try:
            await expect(page.get_by_role("heading", level=1)).to_contain_text("Citizens Water", timeout=30000)
            await step("address: pinned to the utility", expect(page.locator(".spot")).to_contain_text("inside this utility"))
            await page.wait_for_timeout(5000)
            await shot("address")
        except AssertionError:
            print("  skip address search (geocoder unreachable?)")

        # ZIP -> looked up in the browser; several candidate utilities -> county page.
        await page.goto(BASE + "/")
        box = page.get_by_role("combobox", name="Search by street address")
        await box.fill("48502")
        await box.press("Enter")
        await step("zip: county page", expect(page.get_by_role("heading", level=1)).to_contain_text("Genesee County", timeout=20000))
        await step("zip: candidates listed", expect(page.locator(".spot")).to_contain_text("ZIP 48502"))

        # Utility report: bottom line, contaminant cards, actions.
        await page.goto(BASE + "/utility/TX1010013")
        await step("report: heading", expect(page.get_by_role("heading", level=1)).to_have_text("City Of Houston", timeout=20000))
        await step("report: bottom line", expect(page.get_by_label("Bottom line")).to_contain_text("Worth knowing"))
        await step("report: contaminant cards", expect(page.locator("article.card").first).to_be_visible())
        await step("report: measured level with limit", expect(page.locator(".grid")).to_contain_text("limit 10"))
        await step("report: what you can do", expect(page.get_by_role("heading", name="What you can do")).to_be_visible())
        await step("report: map canvas", expect(page.locator(".maplibregl-canvas")).to_be_visible(timeout=30000))
        await page.wait_for_timeout(5000)
        await shot("report")

        # Header search by utility name.
        box = page.get_by_role("combobox", name="Search by street address")
        await box.fill("flint, city")
        await page.locator(".suggest a", has_text="Flint").first.click()
        await step("search: utility by name", expect(page.get_by_role("heading", level=1)).to_have_text("Flint, City Of", timeout=15000))
        await step("report: timeline chart", expect(page.locator("details.section figure svg").first).to_be_attached())

        # A small utility (not pre-rendered) still loads.
        await page.goto(BASE + "/utility/MI0002615")
        await step("report: small utility direct link", expect(page.get_by_role("heading", level=1)).to_contain_text("Genesee County Water", timeout=20000))

        # Map explorer: layers, then a county by search.
        await page.goto(BASE + "/map")
        await step("map: canvas", expect(page.locator(".maplibregl-canvas")).to_be_visible(timeout=30000))
        await page.get_by_label("PFAS").check()
        await step("map: layer legend changes", expect(page.locator(".legend")).to_contain_text("No systems tested"))
        await page.wait_for_timeout(3000)
        await shot("map")
        box = page.get_by_role("combobox", name="Search by street address")
        await box.fill("genesee county, mi")
        await page.locator(".suggest a").first.click()
        await step("county: heading", expect(page.get_by_role("heading", level=1)).to_have_text("Genesee County, MI", timeout=15000))
        await step("county: systems listed", expect(page.locator("details.sys").first).to_be_visible())
        await page.wait_for_timeout(5000)
        await shot("county")

        # Click the map in the open county -> which utility covers the spot.
        canvas = await page.locator(".maplibregl-canvas").bounding_box()
        await page.mouse.click(canvas["x"] + canvas["width"] / 2, canvas["y"] + canvas["height"] / 2)
        await step("county: spot lookup answers", expect(page.locator(".spot")).to_contain_text("the spot you clicked", timeout=10000))
        await shot("spot")

        # Content pages.
        for path, text in [("/state/MI", "Genesee County"), ("/states", "Michigan"),
                           ("/contaminants", "Lead"), ("/contaminants/lead", "action level"),
                           ("/wells", "private well"), ("/changes", "What’s new"),
                           ("/data", "Parquet"), ("/about", "Sources"), ("/corrections", "Report an error")]:
            await page.goto(BASE + path)
            await step(f"page {path}", expect(page.locator("#main")).to_contain_text(text, timeout=15000))

        # Phone layout.
        await page.set_viewport_size({"width": 390, "height": 800})
        await page.goto(BASE + "/")
        await step("phone: landing", expect(page.get_by_role("button", name="Check my water")).to_be_visible())
        await shot("phone-landing")
        await page.goto(BASE + "/utility/TX1010013")
        await step("phone: report heading", expect(page.get_by_role("heading", level=1)).to_have_text("City Of Houston", timeout=15000))
        await page.wait_for_timeout(3000)
        await shot("phone-report")
        await browser.close()

    for e in errors:
        print("  !", e)
    print(f"\n  {'FAILED' if errors else 'all passed'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
