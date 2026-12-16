#!/usr/bin/env python3
"""Regenerate AstraOS original visual assets; requires Pillow and NumPy."""
from pathlib import Path
from math import cos, pi, sin
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / "overlay/usr/share"


def wallpaper(width, height, name):
    # Circular wave fronts share the horizon with the lower edge of the shelf.
    y, x = np.ogrid[:height, :width]
    radius = height * .117
    d = np.hypot(x - width * .156, y - height * .951)
    field = np.clip(.46 * x / width + .42 * y / height + .08, 0, 1)
    sky = np.array([238, 246, 247]) - field[..., None] * [35, 19, 16]
    phase = (d - radius) % (height / 28)
    line = np.maximum(0, 1 - phase / 2.5)
    sky -= line[..., None] * [28, 21, 18]
    glow = np.clip(d / radius, 0, 1)
    sun = np.array([231, 150, 86]) - glow[..., None] * [29, 41, 27]
    mix = np.clip(radius - d, 0, 1)[..., None]
    field = sky * (1 - mix) + sun * mix
    field += np.random.default_rng(2197).normal(0, .5, (height, width, 1))
    path = ROOT / "backgrounds/astra" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(field.astype("uint8")).save(path, quality=94, optimize=True)


def mark():
    scale = 4
    img = Image.new("RGBA", (96*scale, 96*scale))
    draw = ImageDraw.Draw(img)
    def polygon(points, color):
        draw.polygon([(x * scale, y * scale) for x, y in points], fill=color)
    draw.rounded_rectangle((0, 0, img.width-1, img.height-1), 23*scale, "#132c40")
    polygon([(18,71),(47,18),(54,18),(39,57),(30,71)], "#e3f4f8")
    polygon([(51,37),(77,71),(59,71),(46,52)], "#f09454")
    polygon([(44,61),(49,66),(42,73),(37,68)], "#ffe3bc")
    path = ROOT / "plymouth/themes/astra/mark.png"
    logo = Image.new("RGBA", (960, 450))
    logo.alpha_composite(img.resize((160,160), Image.Resampling.LANCZOS), (400, 8))
    font = ImageFont.truetype("DejaVuSerif.ttf", 154)
    ImageDraw.Draw(logo).text((480, 276), "AstraOS", font=font, fill="#eef8fa", anchor="mm")
    logo.resize((320,150), Image.Resampling.LANCZOS).save(path)
    Image.new("RGB", (180, 3), "#314556").save(path.with_name("rail.png"))
    Image.new("RGB", (48, 3), "#e59358").save(path.with_name("beam.png"))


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
    wallpaper(2400, 1350, "dawn.jpg")
    wallpaper(1920, 1440, "dawn-classic.jpg")
    wallpaper(2304, 1440, "dawn-wide.jpg")
    mark()
    theme("Astra", "#e8f2f5", "#f2f7f9", "#153248", "#576f7e", "#a3bac6", "#c6dfe8")
    theme("Astra-Dark", "#223747", "#192b39", "#e5f4fa", "#b4ccd7", "#456073", "#395466")
