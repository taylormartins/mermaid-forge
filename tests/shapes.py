import json

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8768/index.html"

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    page = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL)
    page.wait_for_timeout(800)
    result = page.evaluate("""async () => {
      const F = MermaidForge;
      F.state.nodes = new Map(); F.state.edges = []; F.state.nextId = 1; F.state.nextE = 1;
      const ids = [];
      let i = 0;
      for (const s of F.SHAPES) {
        const n = {id:'N'+(i+1), shape:s.k, label:'SHAPE '+s.k, x:100+i*150, y:120, tone:(i===0?'acc':i===1?'soft':i===2?'dark':''), w:0,h:0};
        const sized = {w: 160, h: s.k==='diamond'?90:64}; n.w=sized.w; n.h=sized.h;
        F.state.nodes.set(n.id,n); ids.push(n.id); i++;
      }
      F.state.nextId = i+1;
      const styles = ['arrow','line','dotted','thick','circle','cross','both'];
      styles.forEach((st,k) => F.state.edges.push({id:'E'+(k+1),from:ids[k],to:ids[k+1],label:'edge '+st,style:st}));
      F.state.nextE = styles.length+1;
      F.renderAll();
      const code = F.generate();
      const parsed = F.parseMermaid(code);
      const round = parsed ? {
        shapes: [...parsed.nodes.values()].map(n=>n.shape),
        labels: [...parsed.nodes.values()].map(n=>n.label),
        edges: parsed.edges.map(e=>[e.style,e.label])
      } : null;
      let renderError = null;
      try { await window.mermaid.parse(code); } catch(e) { renderError = String(e); }
      await new Promise(r=>setTimeout(r, 800));
      return {code, round, renderError, previewSvg: !!document.querySelector('#preview svg'),
              previewErr: document.querySelector('#preview .perr')?.textContent || null};
    }""")
    print("CODE\n" + result["code"])
    print("ROUND", json.dumps(result["round"], indent=2))
    print("RENDER ERROR", result["renderError"])
    print("PREVIEW", result["previewSvg"], result["previewErr"])
    print("PAGEERRORS", errs)
    page.screenshot(path="tests/shots/shapes.png", full_page=False)
    b.close()
