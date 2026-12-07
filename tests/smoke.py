import json
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "shots"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:8768/index.html"


def run():
    errors = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        page.on("console", lambda m: errors.append("CONSOLE " + m.type + ": " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
        page.goto(URL)
        page.wait_for_timeout(1600)

        boot = page.evaluate("""() => ({nodes:MermaidForge.state.nodes.size, edges:MermaidForge.state.edges.length,
            svg:!!document.querySelector('#preview svg'), prev:document.querySelector('#prevInfo').textContent})""")
        print("BOOT", boot)
        page.screenshot(path=str(OUT / "01_wide.png"))

        # drag a node
        before = page.evaluate("() => ({...MermaidForge.state.nodes.get('N2')})")
        box = page.locator('.node[data-id="N2"]').bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] / 2 + 80, box["y"] + box["height"] / 2 + 40, steps=8)
        page.mouse.up()
        after = page.evaluate("() => ({...MermaidForge.state.nodes.get('N2')})")
        print("DRAG NODE", before["x"], before["y"], "->", after["x"], after["y"])

        # drag a palette shape onto the canvas
        tile = page.locator('.tile[data-shape="hexagon"]').bounding_box()
        stage = page.locator('#stageWrap').bounding_box()
        page.mouse.move(tile["x"] + tile["width"] / 2, tile["y"] + tile["height"] / 2)
        page.mouse.down()
        page.mouse.move(stage["x"] + 120, stage["y"] + 120, steps=10)
        page.mouse.up()
        page.wait_for_timeout(400)
        print("PALETTE DROP", page.evaluate("() => ({nodes:MermaidForge.state.nodes.size, last:[...MermaidForge.state.nodes.values()].pop().shape})"))
        page.screenshot(path=str(OUT / "02_drop.png"))

        # change its shape via inspector
        page.locator('.node').last.click()
        page.locator('#sg button[data-shape=hexagon]').click()
        page.wait_for_timeout(250)
        print("SHAPE", page.evaluate("() => [...MermaidForge.state.nodes.values()].pop().shape"))

        # connect N1 -> N3 with a port
        n1 = page.locator('.node[data-id="N1"]')
        n1.click()
        n1.hover()
        page.wait_for_timeout(120)
        pb = page.locator('.node[data-id="N1"] .p-r').bounding_box()
        target = page.locator('.node[data-id="N3"]').bounding_box()
        page.mouse.move(pb["x"] + 5, pb["y"] + 5)
        page.mouse.down()
        page.mouse.move(target["x"] + target["width"] / 2, target["y"] + target["height"] / 2, steps=8)
        page.mouse.up()
        page.wait_for_timeout(500)
        print("EDGE", page.evaluate("() => MermaidForge.state.edges.length"))
        page.screenshot(path=str(OUT / "03_edge.png"))

        # labels via inspector and inline
        page.locator('.node[data-id="N3"]').click()
        page.fill("#iLabel", "EXPORT .MMD")
        page.wait_for_timeout(400)
        print("LABEL", page.evaluate("() => MermaidForge.state.nodes.get('N3').label"))

        # inline label edit
        node = page.locator('.node[data-id="N1"]')
        node.dblclick()
        page.wait_for_timeout(200)
        page.keyboard.press("Control+A")
        page.keyboard.type("BEGIN")
        page.keyboard.press("Enter")
        page.wait_for_timeout(400)
        print("INLINE", page.evaluate("() => MermaidForge.state.nodes.get('N1').label"))
        page.screenshot(path=str(OUT / "04_edited.png"))

        # paper theme
        page.locator('#themeBtns button[data-theme=paper]').click()
        page.wait_for_timeout(700)
        print("PAPER", page.evaluate("() => [MermaidForge.state.settings.theme, getComputedStyle(document.querySelector('#preview')).backgroundColor]"))
        page.screenshot(path=str(OUT / "05_paper.png"))

        # code tab
        page.locator('#themeBtns button[data-theme=purple]').click()
        page.locator('.tabs button[data-tab=code]').click()
        page.wait_for_timeout(250)
        page.screenshot(path=str(OUT / "06_code.png"))

        # download
        with page.expect_download() as dl_info:
            page.locator("#bDl").click()
        dl = dl_info.value
        dpath = OUT / "download.mmd"
        dl.save_as(str(dpath))
        print("DOWNLOAD", dl.suggested_filename, dpath.stat().st_size)

        # load sample
        sample = """graph LR
    A[Start] --> B{Is it working?}
    B -->|Yes| C[/Ship it/]
    B -->|No| D[(Debug log)]
    D -.-> B
    C ==> E((Done))
"""
        page.evaluate("s => MermaidForge.applyLoad(s, 'sample.mmd')", sample)
        page.wait_for_timeout(800)
        print("LOAD", page.evaluate("() => ({n:MermaidForge.state.nodes.size,e:MermaidForge.state.edges.length,dir:MermaidForge.state.settings.dir})"))
        page.screenshot(path=str(OUT / "07_loaded.png"))
        page.locator('.tabs button[data-tab=preview]').click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUT / "08_loaded_preview.png"))

        # narrow
        page.set_viewport_size({"width": 380, "height": 800})
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT / "09_narrow.png"))

        # short strip
        page.set_viewport_size({"width": 1440, "height": 300})
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUT / "10_strip.png"))

        print("ERRORS", errors)
        browser.close()


run()
