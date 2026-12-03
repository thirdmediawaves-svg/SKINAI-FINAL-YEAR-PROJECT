"""End-to-end browser test of SkinAI with Playwright (Chromium). usage: python tests/ui_test.py http://127.0.0.1:8000"""
import asyncio, json, re, sys, time
from playwright.async_api import async_playwright
BASE = sys.argv[1]
SHOTS = "tests/screenshots"
import os; os.makedirs(SHOTS, exist_ok=True)
errors = []

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900})
        page = await ctx.new_page()
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        email = f"ui{int(time.time())}@example.com"

        # register
        await page.goto(f"{BASE}/register"); await page.fill("#r-name", "UI Tester"); await page.fill("#r-email", email)
        await page.fill("#r-pw", "tester123"); await page.fill("#r-pw2", "tester123"); await page.check("#r-agree")
        await page.click("button.btn-block"); await page.wait_for_url(re.compile("login")); 
        # forgot password link exists on login
        assert await page.locator("a:has-text('Forgot your password?')").count() == 1
        # login
        await page.fill("#l-email", email); await page.fill("#l-pw", "tester123"); await page.click("button.btn-block")
        await page.wait_for_url(re.compile("dashboard"))
        # questionnaire
        for name, val in (("feel", "oily_tzone"), ("breakouts", "often"), ("dry", "never"), ("spots", "some")):
            await page.locator(f"label.choice:has(input[name={name}][value={val}])").click()
        await page.locator("label.check:has-text('Fragrance')").click()
        await page.click("button:has-text('Save and continue')")
        await page.wait_for_selector("text=Continue without a photo")
        await page.click("button:has-text('Continue without a photo')"); await page.wait_for_selector("text=Get my routine")
        await page.click("button:has-text('Get my routine')"); await page.click("button:has-text('Generate my routine')")
        await page.wait_for_selector("text=Was this routine helpful?")
        await page.screenshot(path=f"{SHOTS}/routine.png", full_page=True)
        # rate it
        await page.click(".stars button[aria-label='4 stars']"); await page.fill(".rating textarea", "Clear and simple")
        await page.click("button:has-text('Send feedback')"); await page.wait_for_selector("text=Thanks for your feedback")
        # second analysis with different answers -> compare
        await page.click("nav.steps button:has-text('Questionnaire')"); await page.locator("label.choice:has(input[name=breakouts][value=sometimes])").click(); await page.locator("label.choice:has(input[name=spots][value=none])").click()
        await page.click("button:has-text('Save and continue')"); await page.wait_for_selector("text=Continue without a photo")
        await page.click("button:has-text('Continue without a photo')"); await page.wait_for_selector("text=Get my routine")
        await page.click("nav.steps button:has-text('History')"); await page.wait_for_selector("text=Tick two analyses")
        boxes = page.locator(".hist.pickable input"); assert await boxes.count() == 2
        await boxes.nth(0).check(); await boxes.nth(1).check(); await page.click("button:has-text('Compare the two selected')")
        await page.wait_for_selector("text=Progress comparison"); await page.screenshot(path=f"{SHOTS}/compare.png", full_page=True)
        assert "rated ★★★★" in await page.locator(".card").nth(1).inner_text()
        # account: rename + change password
        await page.click("nav.steps button:has-text('Account')"); await page.fill(".field input >> nth=0", "UI Renamed")
        await page.click("button:has-text('Save name')"); await page.wait_for_selector("text=Profile updated")
        assert "UI" in await page.locator("h1").first.inner_text()
        await page.fill("input[autocomplete=current-password]", "tester123")
        pws = page.locator("input[autocomplete=new-password]"); await pws.nth(0).fill("second456"); await pws.nth(1).fill("second456")
        await page.click("button:has-text('Change password')"); await page.wait_for_selector("text=Password changed")
        await page.screenshot(path=f"{SHOTS}/account.png", full_page=True)
        # logout, forgot password flow
        await page.evaluate("localStorage.clear()")
        await page.goto(f"{BASE}/forgot-password"); await page.fill("#f-email", email); await page.click("button.btn-block")
        await page.wait_for_selector("text=reset link has been prepared"); await page.screenshot(path=f"{SHOTS}/forgot.png")
        # admin: copy link from dashboard
        await page.goto(f"{BASE}/login"); await page.fill("#l-email", "admin@skincare.local"); await page.fill("#l-pw", "Admin@123"); await page.click("button.btn-block")
        await page.wait_for_url(re.compile("admin"))
        await page.click("nav.steps button:has-text('Password resets')"); await page.wait_for_selector("input.mono")
        link = await page.locator("input.mono").first.input_value(); assert "reset-password?token=" in link
        await page.click("nav.steps button:has-text('Feedback')"); await page.wait_for_selector("text=Clear and simple")
        await page.screenshot(path=f"{SHOTS}/admin_feedback.png", full_page=True)
        await page.click("nav.steps button:has-text('Model report')"); await page.wait_for_selector("text=All safety rules hold")
        await page.screenshot(path=f"{SHOTS}/admin_report.png", full_page=True)
        # reset with the link (fresh context = logged out)
        ctx2 = await b.new_context(viewport={"width": 1280, "height": 900}); page2 = await ctx2.new_page(); page2.on("pageerror", lambda e: errors.append(str(e)))
        await page2.goto(link); await page2.wait_for_selector("#n-pw"); await page2.fill("#n-pw", "third789"); await page2.fill("#n-pw2", "third789")
        await page2.screenshot(path=f"{SHOTS}/reset.png"); await page2.click("button.btn-block"); await page2.wait_for_url(re.compile("login"))
        assert "Password changed" in await page2.content()
        await page2.goto(link); await page2.wait_for_selector("text=invalid, already used")
        # mobile viewport sanity
        m = await b.new_context(viewport={"width": 390, "height": 844}); mp = await m.new_page()
        await mp.goto(f"{BASE}/forgot-password"); await mp.screenshot(path=f"{SHOTS}/mobile_forgot.png", full_page=True)
        ow = await mp.evaluate("document.documentElement.scrollWidth"); assert ow <= 390, f"horizontal overflow {ow}"
        await b.close()
    print("UI TEST PASSED; console errors:", errors)

asyncio.run(main())
