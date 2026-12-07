from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8768/index.html?path=C%3A%5CCode%5Cmermaid-editor%5Ctests%5Csample.mmd"

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_timeout(1800)
    print(pg.evaluate("""() => ({
      n: MermaidForge.state.nodes.size,
      labels: [...MermaidForge.state.nodes.values()].map(n => n.label),
      shapes: [...MermaidForge.state.nodes.values()].map(n => n.shape),
      dir: MermaidForge.state.settings.dir,
      svg: !!document.querySelector('#preview svg'),
      prev: document.querySelector('#prevInfo').textContent
    })"""))
    print("errs", errs)
    pg.screenshot(path="tests/shots/11_open_path.png")
    b.close()
