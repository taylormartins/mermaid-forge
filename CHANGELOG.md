# Changelog

## 1.2 - 2026-12-09

- Diagram text now uses bundled VT323 (clear uppercase and lowercase) instead of Silkscreen; the app chrome keeps Silkscreen.
- The preview panel is resizable by dragging the divider; double-click resets it. A BIG/BACK button expands the preview to most of the window at 100%.
- TIDY now orders each layer by the average position of its neighbours, centres each layer, and uses tighter spacing.
- Preview starts at 90% instead of 75%; FIT still shows the whole diagram.
- Added a cleaned Project Request example to the Downloads folder (not in the repo).

## 1.1 - 2026-12-07

- Header now reads "FLOWCHART EDITOR" without the "PIXEL" label. No functional changes.
- Published to GitHub with a downloadable EXE release.

## 1.0 - 2026-12-07

- First release: pixel-styled visual Mermaid flowchart editor.
- Drag shapes from the palette, drag nodes, drag ports to create edges.
- Inline and inspector label editing; 13 standard Mermaid node shapes.
- Edge styles: arrow, line, dotted, thick, circle, cross, both.
- Node tones and three embedded preview themes (Purple, Paper, Ink).
- Live Mermaid preview, read-only code tab, copy, download `.mmd`.
- Load `.mmd` / `.mermaid` / `.txt` with a permissive flowchart parser and depth layout; cycles handled.
- Autosave: desktop writes `%LOCALAPPDATA%\MermaidForge\autosave.json`, browser uses local storage; restored on launch.
- Preview zoom controls; fit-to-diagram button.
- Tidy layout; top-down / left-right flow.
- Ships as `dist\MermaidForge.exe`; registers `.mmd` and `.mermaid` per-user on first run.
