"""Keyboard-only walk through AccessDesk, recording what a screen reader is given at each stop.

For every focus stop it prints the role, accessible name and state from Chromium's accessibility
tree (the data VoiceOver, NVDA and JAWS read), plus anything written to the live regions.
This is not a real screen reader: wording, verbosity and live-region timing differ by reader.

Usage: ACCESSDESK_URL=http://localhost:8766/ [CHROME=/path/to/chrome] python eval/screen_reader_walkthrough.py
"""
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("ACCESSDESK_URL", "http://localhost:8765/")
EXE = os.environ.get("CHROME")


def describe(cdp, pg) -> str:
    obj = cdp.send("Runtime.evaluate", {"expression": "document.activeElement"})["result"]
    nodes = cdp.send("Accessibility.getPartialAXTree", {"objectId": obj["objectId"], "fetchRelatives": False})["nodes"]
    node = next((n for n in nodes if not n.get("ignored")), nodes[0])
    role = node.get("role", {}).get("value", "?")
    name = node.get("name", {}).get("value", "")
    props = {p["name"]: p["value"].get("value") for p in node.get("properties", [])}
    state = ", ".join(k if v is True else f"{k}={v}" for k, v in props.items()
                      if k in ("checked", "expanded", "pressed", "required", "invalid", "disabled") and v not in (False, "false"))
    return f"{role} \"{name[:90]}\"" + (f" ({state})" if state else "")


def live(pg) -> str:
    return " | ".join(t for t in pg.eval_on_selector_all(
        "[aria-live], [role=status], [role=alert]", "els => els.map(e => e.innerText.trim().slice(0, 140))") if t)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE) if EXE else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(URL)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_load_state("networkidle")
    cdp = pg.context.new_cdp_session(pg)
    cdp.send("Accessibility.enable")
    out = [f"Page title: {pg.title()}"]

    def tab(n=1, label="Tab"):
        for _ in range(n):
            pg.keyboard.press(label)
            out.append(f"{label:>10} -> {describe(cdp, pg)}")

    def press(key, what):
        pg.keyboard.press(key)
        pg.wait_for_timeout(400)
        out.append(f"{key:>10} on {what} -> focus: {describe(cdp, pg)}")
        if live(pg):
            out.append(f"{'':>10}    live region: {live(pg)}")

    tab(1)
    press("Enter", "skip link")
    while "Use an example brief" not in describe(cdp, pg):
        tab(1)
    press("Enter", "Use an example brief")
    pg.focus("#simplify")
    out.append(f"{'(focus)':>10} -> {describe(cdp, pg)}")
    press("Enter", "Make it clear")
    for _ in range(40):
        tab(1)
        if "Make a plan" in out[-1]:
            break
    press("Enter", "Make a plan")
    tab(1)
    # on to the question box and a suggested question
    while "Your question" not in describe(cdp, pg):
        pg.keyboard.press("Tab")
    out.append(f"{'Tab...':>10} -> {describe(cdp, pg)}")
    pg.keyboard.type("Can I get extra time in exams for dyslexia?")
    press("Enter", "question box")
    pg.keyboard.press("Shift+Tab")
    out.append("\n".join(["", "Live regions on the page:"] + [
        f"  {r}" for r in pg.eval_on_selector_all("[aria-live], [role=status], [role=alert]",
                                                     "els => els.map(e => (e.id || e.tagName) + ' ' + (e.getAttribute('aria-live') || e.getAttribute('role')))")]))
    print("\n".join(out))
    b.close()
