"""Draws app.ico (purple + white pixel flowchart) without any smoothing.

Run: python make_icon.py
"""
import io
import struct
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
BG = "#160f21"
EDGE = "#5c3f7d"
ACC = "#b57bff"
WHITE = "#f7f2ff"

W = 16
px = [[BG for _ in range(W)] for _ in range(W)]


def put(x, y, c):
    if 0 <= x < W and 0 <= y < W:
        px[y][x] = c


def rect(x0, y0, x1, y1, fill, border):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, fill)
    for x in range(x0, x1 + 1):
        put(x, y0, border)
        put(x, y1, border)
    for y in range(y0, y1 + 1):
        put(x0, y, border)
        put(x1, y, border)


# window frame
for i in range(W):
    put(i, 0, EDGE)
    put(i, W - 1, EDGE)
    put(0, i, EDGE)
    put(W - 1, i, EDGE)

# top two nodes + bottom accent node
rect(1, 2, 6, 5, WHITE, ACC)
rect(9, 2, 14, 5, WHITE, ACC)
rect(4, 10, 11, 14, ACC, WHITE)

# A -> B
for x in range(7, 9):
    put(x, 3, ACC)
put(7, 2, ACC)
put(7, 4, ACC)

# bus from A and B down to the lower node
for y in range(6, 8):
    put(3, y, ACC)
    put(12, y, ACC)
for x in range(3, 13):
    put(x, 7, ACC)
for y in range(8, 10):
    put(6, y, ACC)
    put(9, y, ACC)
for x, y in ((5, 9), (7, 9), (8, 9), (10, 9)):
    put(x, y, ACC)

img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
for y in range(W):
    for x in range(W):
        img.putpixel((x, y), tuple(int(px[y][x][i:i + 2], 16) for i in (1, 3, 5)) + (255,))

sizes = [16, 32, 48, 64, 128, 256]
entries = []
blobs = []
for s in sizes:
    im = img.resize((s, s), Image.Resampling.NEAREST)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    blobs.append(buf.getvalue())
    entries.append((s, len(blobs[-1])))

img.resize((128, 128), Image.Resampling.NEAREST).save(HERE / "icon.png")

header = struct.pack("<HHH", 0, 1, len(sizes))
offset = 6 + 16 * len(sizes)
directory = b""
for (s, n) in entries:
    directory += struct.pack(
        "<BBBBHHII",
        0 if s == 256 else s,
        0 if s == 256 else s,
        0, 0, 1, 32, n, offset
    )
    offset += n

(HERE / "app.ico").write_bytes(header + directory + b"".join(blobs))
print("app.ico + icon.png written", [s for s, _ in entries])
