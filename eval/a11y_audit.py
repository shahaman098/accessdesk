"""Accessibility checks: axe-core (WCAG 2.2 AA + best practice) in four display modes,
reflow at 200% text, keyboard order and offline use. Needs the app on :8765,
`npm i axe-core` and `pip install playwright`. Writes JSON to stdout."""
import json, sys
from playwright.sync_api import sync_playwright
import os
AXE = open(os.environ.get("AXE_JS", "node_modules/axe-core/axe.min.js")).read()
EXE = os.environ.get("CHROME")  # optional path to a local Chromium
URL = os.environ.get("ACCESSDESK_URL", "http://localhost:8765/")
report = {}
def run_axe(page, label):
    page.add_script_tag(content=AXE)
    res = page.evaluate("async () => await axe.run(document, {runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")
    report[label] = {"violations": [{"id": v["id"], "impact": v["impact"], "nodes": len(v["nodes"]), "help": v["help"], "targets": [n["target"] for n in v["nodes"][:3]]} for v in res["violations"]], "passes": len(res["passes"])}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE) if EXE else p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page(); pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_load_state("networkidle")
    run_axe(pg, "default, empty")
    pg.click("#sample"); pg.click("#simplify"); pg.click("#plan-make"); pg.wait_for_selector("#plan-list li")
    pg.get_by_role("button", name="My lecturer talks too fast and I can't keep up").click(); pg.wait_for_selector("text=Who can help:")
    run_axe(pg, "default, results and plan shown")
    pg.check("#opt-contrast"); run_axe(pg, "high contrast, results and plan shown")
    pg.uncheck("#opt-contrast"); pg.check("#opt-readable"); run_axe(pg, "easier-to-read, results and plan shown")
    # 200% text: horizontal overflow check at 1280 and 375 wide
    pg.evaluate("document.documentElement.style.setProperty('--scale', 2)")
    report["200% text, 1280px: horizontal scroll"] = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
    pg.set_viewport_size({"width": 375, "height": 800})
    report["200% text, 375px: horizontal scroll"] = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
    pg.evaluate("document.documentElement.style.setProperty('--scale', 1)")
    report["100% text, 375px: horizontal scroll"] = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
    # keyboard: tab order reaches brief box and Make it clear
    pg.set_viewport_size({"width": 1280, "height": 900}); pg.goto(URL); pg.wait_for_load_state("networkidle")
    order = []
    for _ in range(14):
        pg.keyboard.press("Tab")
        order.append(pg.evaluate("(()=>{const a=document.activeElement; return (a.id||a.tagName)+':'+(a.innerText||a.getAttribute('aria-label')||a.value||'').slice(0,30)})()"))
    report["keyboard tab order"] = order
    # keyboard only: from the hand-in date field, Tab reaches "Make a plan" and Enter makes the plan
    pg.click("#sample"); pg.click("#simplify"); pg.focus("#plan-due")
    for _ in range(4):  # a date box takes a Tab per part (day, month, year) before focus leaves it
        pg.keyboard.press("Tab")
        if pg.evaluate("document.activeElement.id") != "plan-due": break
    report["keyboard: Tab from hand-in date reaches"] = pg.evaluate("document.activeElement.id")
    pg.keyboard.press("Enter")
    report["keyboard: Enter makes the plan"] = pg.inner_text("#brief-status")
    # offline: SW cached, then offline reload still renders and simplifies
    pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_load_state("networkidle")
    ctx.set_offline(True); pg.reload()
    pg.click("#sample"); pg.click("#simplify")
    report["offline after first load: brief works"] = pg.inner_text("#brief-status")
    pg.get_by_role("button", name="My internet is bad at home, can I still do the course?").click(); pg.wait_for_selector("text=Who can help:")
    report["offline: access question works"] = pg.inner_text("#result")[:80]
    b.close()
print(json.dumps(report, indent=1))
