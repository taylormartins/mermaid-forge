import json
import time

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8768/index.html"

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_timeout(1600)
    print("BOOT", pg.evaluate("() => ({n:MermaidForge.state.nodes.size, labels:[...MermaidForge.state.nodes.values()].map(n=>n.label)})"))
    pg.evaluate("() => MermaidForge.addNode('diamond', 500, 420, 'SAVED?')")
    pg.wait_for_timeout(900)
    print("AFTER ADD", pg.evaluate("() => MermaidForge.state.nodes.size"))
    pg.reload()
    pg.wait_for_timeout(1800)
    print("RELOAD", pg.evaluate("() => ({n:MermaidForge.state.nodes.size, labels:[...MermaidForge.state.nodes.values()].map(n=>n.label)})"))
    print("ERRORS", errs)
    b.close()
