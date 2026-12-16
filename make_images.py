#!/usr/bin/env python3
"""Makes the two images the structured data and link previews point to:

  assets/logo.png  512x512, the favicon mark (Organization.logo)
  assets/og.png    1200x630, brand + the four app icons (og:image, primaryImageOfPage)

Run once after an app icon changes: python3 make_images.py
"""
import json
from PIL import Image, ImageDraw, ImageFont

S = 4  # draw at 4x, then downsample for smooth edges
INK, PARCH, MUTED = (29, 29, 31), (245, 245, 247), (122, 122, 122)
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"


def mark(size):
    """The favicon: a dark rounded square with four tiles."""
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = size * S / 64
    d.rounded_rectangle((0, 0, 64 * u, 64 * u), 14 * u, fill=INK)
    for x, y, a in ((14, 14, 1), (35, 14, .75), (14, 35, .75), (35, 35, .5)):
        c = tuple(round(INK[i] + (255 - INK[i]) * a) for i in range(3))
        d.rounded_rectangle((x * u, y * u, (x + 15) * u, (y + 15) * u), 4 * u, fill=c)
    return im.resize((size, size), Image.LANCZOS)


def rounded(icon, size, radius):
    icon = icon.convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * S, size * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size * S - 1, size * S - 1), radius * S, fill=255)
    icon.putalpha(m.resize((size, size), Image.LANCZOS))
    return icon


def main():
    hub = json.load(open("hub.json", encoding="utf-8"))
    apps = json.load(open("content.json", encoding="utf-8"))["apps"]

    mark(512).save("assets/logo.png")

    W, H = 1200, 630
    og = Image.new("RGB", (W, H), PARCH)
    d = ImageDraw.Draw(og)
    m = mark(96)
    og.paste(m, (100, 100), m)
    d.text((100, 230), hub["brand"], font=ImageFont.truetype(FONT, 76), fill=INK)
    d.text((100, 330), hub["text"]["en"][1], font=ImageFont.truetype(FONT_REG, 34), fill=MUTED)
    size, gap, y = 120, 36, 430
    for i, app in enumerate(apps):
        ic = rounded(Image.open(f"assets/apps/{app['key']}/icon.png"), size, 27)
        x = 100 + i * (size + gap)
        og.paste(ic, (x, y), ic)
    og.save("assets/og.png")
    print("made assets/logo.png, assets/og.png")


if __name__ == "__main__":
    main()
