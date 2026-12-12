#!/usr/bin/env python3
"""Regenerate AstraOS original visual assets; requires Pillow and NumPy."""
from pathlib import Path
from math import cos, pi, sin
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1] / "overlay/usr/share"


def wallpaper():
    width, height = 2400, 1500
    y, x = np.ogrid[0:height, 0:width]
    u, v = x / width, y / height
    # A still, hand-shaped atlas of a dry lake. Distant shorelines curl around
    # the copper sun. Keep most of the central field clear for windows.
    boundary = (0.88 + 0.14 * np.sin(u * 5.1 - 0.4)
                - 0.14 * np.exp(-((u - 0.85) / 0.31) ** 2))
    terrain = v - boundary + 0.078 * np.sin(u * 8.4 - v * 3.7)
    glow = np.exp(-((u - 0.2) / 0.8) ** 2 - ((v - 0.33) / 0.55) ** 2)
    hue = np.clip(0.12 + 0.63 * u + 0.16 * v - 0.16 * glow, 0, 1)
    warm, cool = np.array([248, 245, 231]), np.array([207, 226, 214])
    field = warm + hue[..., None] * (cool - warm)
    coast = np.exp(-((terrain + 0.01) / 0.26) ** 2)
    phase = terrain * 74 + 0.38 * np.sin(v * 15 + u * 11)
    line = np.abs(np.sin(pi * phase))
    weight = (1 - np.clip(line / 0.14, 0, 1)) * coast * 0.26
    field += (np.array([96, 139, 127]) - field) * weight[..., None]
    # A fine paper grain prevents color banding on low-depth displays.
    rng = np.random.default_rng(2197)
    field += rng.normal(0, 0.60, (height, width, 1))
    image = Image.fromarray(np.clip(field, 0, 255).astype("uint8"))
    draw = ImageDraw.Draw(image)
    ox, oy, radius = int(width * 0.205), int(height * 1.065), int(height * 0.169)
    for row in range(max(0, oy - radius), height):
        dy = (row - oy) / radius
        dx = int(radius * (1 - dy * dy) ** 0.5)
        t = (dy + 1) / 2
        draw.line((ox - dx, row, ox + dx, row),
                  fill=(int(244 - 36*t), int(189 - 74*t), int(111 - 45*t)))
    path = ROOT / "backgrounds/astra/dawn.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, quality=91, optimize=True, progressive=True)


def mark():
    scale = 4
    img = Image.new("RGBA", (96*scale, 96*scale))
    draw = ImageDraw.Draw(img)
    def polygon(points, color):
        draw.polygon([(x * scale, y * scale) for x, y in points], fill=color)
    draw.rounded_rectangle((0, 0, img.width-1, img.height-1), 23*scale, "#18313b")
    polygon([(18,71),(47,18),(54,18),(39,57),(30,71)], "#ace8ce")
    polygon([(51,37),(77,71),(59,71),(46,52)], "#f6c88b")
    polygon([(44,61),(49,66),(42,73),(37,68)], "#ecf4e8")
    path = ROOT / "plymouth/themes/astra/mark.png"
    img.resize((118,118), Image.Resampling.LANCZOS).save(path)


def theme(name, face, idle, ink, dim, edge, hover):
    folder = ROOT / "themes" / name / "xfwm4"
    folder.mkdir(parents=True, exist_ok=True)
    for state, bg, fg in (("active", face, ink), ("inactive", idle, dim)):
        surface = Image.new("RGB", (3,30), bg)
        draw = ImageDraw.Draw(surface)
        draw.line((0, 0, 2, 0), fill=edge)
        draw.line((0, 29, 2, 29), fill=edge)
        for n in range(1,6):
            surface.save(folder / f"title-{n}-{state}.png")
        for pos in ("left", "right"):
            side = Image.new("RGB", (3, 4), bg)
            x = 0 if pos == "left" else 2
            ImageDraw.Draw(side).line((x, 0, x, 3), fill=edge)
            side.save(folder / f"{pos}-{state}.png")
            upper = surface.resize((8,30))
            x = 0 if pos == "left" else 7
            ImageDraw.Draw(upper).line((x, 0, x, 29), fill=edge)
            upper.save(folder / f"top-{pos}-{state}.png")
            corner = Image.new("RGB", (3,3), edge)
            corner.save(folder / f"bottom-{pos}-{state}.png")
        Image.new("RGB", (3,3), edge).save(folder / f"bottom-{state}.png")
    for state, bg, fg in (("active", face, ink), ("inactive", idle, dim),
                          ("prelight", face, ink), ("pressed", face, ink)):
        for control in ("menu","hide","maximize","maximize-toggled","close","shade","stick"):
            image = Image.new("RGB", (26,30), bg)
            draw = ImageDraw.Draw(image)
            draw.line((0,0,25,0), fill=edge)
            draw.line((0,29,25,29), fill=edge)
            if state in ("prelight","pressed"):
                draw.rounded_rectangle((2,4,23,25), radius=5, fill=hover)
            if control == "close":
                draw.line((9,11,17,19), fill=fg, width=2)
                draw.line((9,19,17,11), fill=fg, width=2)
            elif control == "hide":
                draw.line((8,18,17,18), fill=fg, width=2)
            elif control == "maximize":
                draw.rectangle((8,10,17,19), outline=fg)
            elif control == "maximize-toggled":
                draw.rectangle((10,10,17,17), outline=fg)
                draw.rectangle((8,12,15,19), fill=bg, outline=fg)
            elif control == "stick":
                draw.ellipse((10,12,16,18), fill=fg)
            else:
                for y in (12,16):
                    draw.line((9,y,17,y), fill=fg)
            image.save(folder / f"{control}-{state}.png")
    (folder / "themerc").write_text(f"""active_text_color={ink}
inactive_text_color={dim}
button_offset=0
button_spacing=0
full_width_title=true
frame_border_top=2
title_horizontal_offset=7
title_vertical_offset_active=0
title_vertical_offset_inactive=0
title_shadow_active=false
title_shadow_inactive=false
show_app_icon=false
""")

if __name__ == "__main__":
    wallpaper()
    mark()
    theme("Astra", "#f6f6ed", "#edf0e8", "#172d34", "#60746e", "#b4c4b9", "#d5e6dc")
    theme("Astra-Dark", "#203338", "#1c2b30", "#e2ece1", "#b3c7c2", "#425b5e", "#3d595b")
