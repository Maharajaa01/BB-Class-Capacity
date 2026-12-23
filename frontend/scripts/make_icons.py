"""Draws the app icon (SVG and PNGs) from one list of shapes matching AppMark.vue.

Run with the bench's Python (it has Pillow):  ../../env/bin/python frontend/scripts/make_icons.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "bb_classcapacity" / "public" / "pwa"
BG = "#2563EB"
BG_TOP = (59, 123, 246)   # #3B7BF6
BG_BOT = (29, 78, 216)    # #1D4ED8

# (x, y, w, h, radius, colour, opacity)
RECTS = [
    (108, 96, 296, 128, 20, "#FFFFFF", 0.96),
    (132, 128, 144, 16, 8, "#2563EB", 1),
    (132, 160, 96, 14, 7, "#93BBFD", 1),
    (336, 128, 42, 46, 10, "#DBEAFE", 1),
    (100, 272, 136, 44, 14, "#FFFFFF", 1),
    (276, 272, 136, 44, 14, "#FFFFFF", 0.9),
    (100, 352, 136, 44, 14, "#FFFFFF", 0.9),
    (276, 352, 136, 44, 14, "#FFFFFF", 0.72),
]

# (cx, cy, r, colour)
DOTS = [
    (144, 294, 9, "#2563EB"),
    (192, 294, 9, "#2563EB"),
    (316, 294, 9, "#2563EB"),
    (344, 294, 9, "#2563EB"),
    (372, 294, 9, "#2563EB"),
    (144, 374, 9, "#2563EB"),
    (192, 374, 9, "#93BBFD"),
    (316, 374, 9, "#93BBFD"),
    (344, 374, 9, "#93BBFD"),
    (372, 374, 9, "#93BBFD"),
]


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


def svg():
    rects = "\n".join(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"'
        + (f' fill-opacity="{o}"' if o != 1 else "")
        + "/>"
        for x, y, w, h, r, c, o in RECTS
    )
    dots = "\n".join(f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>' for cx, cy, r, c in DOTS)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">\n'
        '  <defs>\n'
        '    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">\n'
        '      <stop offset="0%" stop-color="#3B7BF6"/>\n'
        '      <stop offset="100%" stop-color="#1D4ED8"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
        '  <rect width="512" height="512" rx="112" fill="url(#bg)"/>\n'
        f"{rects}\n{dots}\n</svg>\n"
    )


def _gradient(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    denom = max(1, (size - 1) * 2)
    for y in range(size):
        for x in range(size):
            t = (x + y) / denom
            px[x, y] = (
                round(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t),
                round(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t),
                round(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t),
                255,
            )
    return img


def png(size, rounded=True, inset=0.0):
    scale = 4
    big = 512 * scale
    bg = _gradient(big)
    if rounded:
        mask = Image.new("L", (big, big), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), radius=112 * scale, fill=255)
        img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        img.paste(bg, (0, 0), mask)
    else:
        img = bg

    overlay = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay, "RGBA")
    k = scale * (1 - inset)
    off = big * inset / 2
    for x, y, w, h, r, c, o in RECTS:
        box = (off + x * k, off + y * k, off + (x + w) * k - 1, off + (y + h) * k - 1)
        fill = (*_hex(c), round(255 * o))
        d.rounded_rectangle(box, radius=r * k, fill=fill)
    for cx, cy, r, c in DOTS:
        box = (off + (cx - r) * k, off + (cy - r) * k, off + (cx + r) * k, off + (cy + r) * k)
        d.ellipse(box, fill=(*_hex(c), 255))
    img = Image.alpha_composite(img, overlay)
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "icon.svg").write_text(svg())
    png(192).save(OUT / "icon-192.png")
    png(512).save(OUT / "icon-512.png")
    png(512, rounded=False, inset=0.2).save(OUT / "icon-maskable-512.png")
    png(180, rounded=False).save(OUT / "apple-touch-icon.png")
    png(64).save(OUT / "favicon.png")
    print("icons written to", OUT)
