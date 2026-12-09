# Mermaid Forge

A visual editor for Mermaid flowcharts. Drag shapes onto the canvas, drag a port to connect two nodes, type labels, and watch the Mermaid code and the rendered diagram update live. Download the `.mmd` file, or load one back in.

![Mermaid Forge](docs/screenshot.png)

**[Download the Windows EXE](https://github.com/taylormartins/mermaid-forge/releases/latest)** — one self-contained file (no Python or Node needed).

## Run

- **The EXE:** double-click `dist\MermaidForge.exe`. It also opens `.mmd` and `.mermaid` files (registered per-user on first run).
- **From source:** `python app.py`, or `python app.py path\to\diagram.mmd`.
- **In a browser:** open `web\index.html`. Load/Download then use the browser's own file picker (the EXE uses native Windows dialogs).

## Controls

| Action | How |
|---|---|
| Add a node | Drag a shape from the left palette onto the canvas, or click a shape, or double-click the canvas |
| Move a node | Drag it |
| Connect two nodes | Drag from one of the four ports that appear when you hover/select a node onto another node |
| Rename a node | Double-click it, or select it and edit LABEL in the inspector |
| Label an edge | Select the edge, type LABEL in the inspector |
| Change a shape | Select the node, pick one of the 13 shape icons |
| Change node tone | Select the node, pick DEFAULT / ACCENT / SOFT / DARK |
| Edge style | Select the edge: ARROW, LINE, DOTTED, THICK, CIRCLE, CROSS, BOTH (arrow at each end) |
| Delete | Select a node or edge, press Delete, or use the inspector's DELETE button |
| Tidy | Re-lays the nodes out by how they connect (`TIDY` under the canvas) |
| Flow direction | TOP-DOWN or LEFT-RIGHT (written as `flowchart TD` / `flowchart LR`) |
| Preview theme | PURPLE (default), PAPER, or INK. The theme is embedded in the downloaded code. |
| Download | `DOWNLOAD .MMD` (code is also on the CODE tab; COPY copies it) |
| Load | `LOAD` opens a `.mmd`, `.mermaid` or `.txt` flowchart |
| Preview zoom | `-` and `+` change the preview size; `FIT` shows the whole diagram |
| Resize preview | Drag the divider between the canvas and preview; double-click it to reset. `BIG` expands the preview to most of the window at 100%; `BACK` restores it. |

Every edit is also saved automatically. The EXE writes `%LOCALAPPDATA%\MermaidForge\autosave.json` and restores it on the next launch; the browser version uses local storage. `NEW` clears the canvas after a confirmation.

## Fonts

Diagram text uses **VT323**, bundled offline: it has clearly different uppercase and lowercase letters. The surrounding app chrome stays in the house Silkscreen pixel font. The preview and the exported `.mmd` both name VT323 with a monospace fallback, so another Mermaid renderer still gets a readable diagram if VT323 is not installed.

## Shapes

Process, rounded, stadium/pill, subroutine, cylinder/database, circle, decision/diamond, hexagon, parallelogram (input), reversed parallelogram (output), trapezoid, reversed trapezoid, asymmetric/flag. These map to standard Mermaid node syntax; edge styles map to standard arrow, line, dotted, thick, circle, cross and bidirectional links.

## What the loader understands

The generated code, plus the usual hand-written style: `flowchart TD` / `graph LR`, all node shapes above, `A --> B`, `A --- B`, `A -.-> B`, `A ==> B`, `A --o B`, `A --x B`, `A <--> B`, labels as `-->|text|` or `-- text -->`, quoted labels, `;`-separated statements, comments, `classDef`/`class`/`style` lines (ignored on load), and subgraph bodies. Labels are kept; positions are re-laid out by connection depth. Cycles are detected so a feedback loop does not push the diagram off-canvas.

## Build

```
powershell -File build.ps1
```

The script regenerates `app.ico` and `icon.png` from the 16x16 pixel art in `make_icon.py`, then builds `dist\MermaidForge.exe` with PyInstaller (one file, windowed, no console).

Version: 1.2. Every change bumps `VERSION` in `app.py` and the header in `web/index.html`, with a line in `CHANGELOG.md`.

## Files

- `web/index.html` - the whole editor (UI, canvas, Mermaid generator/parser, live preview)
- `web/mermaid.min.js` - Mermaid, bundled offline (MIT, licence alongside)
- `web/Silkscreen-Regular.ttf` - the house pixel font for the UI (OFL, licence alongside)
- `web/VT323-Regular.ttf` - readable diagram font, clear upper and lower case (OFL, licence alongside)
- `app.py` - local static server, native open/save dialogs, single window, autosave file
- `make_icon.py` - 16x16 flowchart icon, written without smoothing
- `tests/smoke.py`, `tests/layout.py`, `tests/shapes.py`, `tests/autosave.py`, `tests/open_path.py` - Playwright checks, plus `tests/sample.mmd` and PowerShell window helpers

## Notes

- No external network requests: Mermaid, the font and the preview are local. The EXE talks only to its own `127.0.0.1` server.
- No native `<select>` or stock tooltips in the UI; open/save use the OS file dialog, and everything else (confirm box, shape/theme controls) is drawn in the app.
- `.mmd` / `.mermaid` association is per-user (`HKCU\Software\Classes`), set on the first EXE run. `uninstall.ps1` removes it.
- The autosave file can be deleted at any time; the app then starts with the demo diagram.
- Undo is not implemented yet; the canvas autosaves every change.
