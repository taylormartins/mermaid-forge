from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "shots"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:8768/index.html"

SIZES = [
    ("wide", 1440, 900),
    ("mid", 1200, 700),
    ("small", 1024, 640),
    ("narrow", 420, 760),
    ("tiny", 340, 700),
    ("short", 1440, 300),
]

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    for name, w, h in SIZES:
        page = b.new_page(viewport={"width": w, "height": h})
        page.goto(URL)
        page.wait_for_timeout(900)
        page.screenshot(path=str(OUT / ("L_" + name + ".png")))
        boxes = page.evaluate("""() => {
          const ids=['top','left','palette','inspector','settings','stageWrap','right','stats'];
          const o={};
          for(const id of ids){const e=document.getElementById(id); if(!e)continue; const r=e.getBoundingClientRect();
            o[id]=[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height),getComputedStyle(e).display];}
          o.docScroll=[document.documentElement.scrollWidth, innerWidth];
          return o;
        }""")
        print(name, boxes)
        page.close()
    # empty canvas
    page = b.new_page(viewport={"width": 1440, "height": 900})
    page.goto(URL)
    page.wait_for_timeout(700)
    page.locator("#bNew").click()
    page.wait_for_timeout(200)
    page.locator("#mYes").click()
    page.wait_for_timeout(700)
    page.screenshot(path=str(OUT / "L_empty.png"))
    print("empty", page.evaluate("() => ({n:MermaidForge.state.nodes.size, hint:getComputedStyle(document.querySelector('#hint')).display, preview:document.querySelector('#preview').innerText.slice(0,60)})"))
    page.close()
    b.close()
