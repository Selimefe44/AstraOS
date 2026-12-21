#!/usr/bin/env python3
"""Regenerate AstraOS original visual assets; requires Pillow and NumPy."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / "overlay/usr/share"


def wallpaper(width, height, name):
    """Layer contours in normalized coordinates. Keep pixel memory bounded."""
    canvas = np.empty((height, width, 3), dtype="uint8")
    rng = np.random.default_rng(210)
    for row in range(0, height, 128):
        y, x = np.ogrid[row:min(row+128,height), :width]
        y, x = y / height, x / width
        def tint(base, color, t):
            return base + (np.array(color)-base)*np.clip(t, 0, 1)[..., None]
        radius = np.hypot((x-.275)*width/height,y-.404)
        sky = tint(np.array([92,140,233]), [232,206,245], .25+x*.4+y*.76)
        sky = tint(sky, [255,158,146], np.exp(-radius**2/.123))
        sky = tint(sky, [255,219,170], np.exp(-radius**2/.04))
        sun = tint(np.array([255,255,240]), [255,231,183], (y-.314)*5.6)
        field = tint(sky, sun, (.084-radius)*height+.5)
        for contour, a,b,c, glow in [
            (.37+.088*np.sin(5.4*x+.35)+.024*np.sin(15*x+1),[230,157,176],[162,147,233],[142,115,200],.36),
            (.43+.11*np.sin(5.6*x+.16)+.026*np.sin(12*x+2.8),[223,142,157],[118,110,232],[87,92,211],.51),
            (.48+.155*np.sin(5.2*x+4.6)+.043*np.cos(11*x+.45),[87,113,223],[106,207,255],[23,90,198],.52),
            (.53+.136*np.sin(5.7*x-.71)+.042*np.sin(9*x-1.5),[83,182,255],[100,103,239],[31,71,182],.68),
            (.68+.14*np.sin(5.3*x+3.75)+.056*np.cos(10*x+1.1),[32,99,219],[87,185,255],[41,45,152],.37),
            (.71+.145*np.sin(5.8*x+.14)+.04*np.cos(11*x+1.7),[122,159,250],[42,108,235],[35,65,176],.56),
            (.81+.085*np.sin(8.6*x+3.3)-.07*x,[75,125,233],[110,125,240],[18,46,154],.44),
            (.93+.13*np.sin(5.2*x+1.6),[32,57,159],[33,123,247],[24,36,131],.64)
        ]:
            d = y-contour
            layer = tint(np.array(a), b, x)
            layer = tint(layer,c,1-np.exp(-np.maximum(d,0)*10))
            layer = tint(layer,[252,245,255],glow*np.exp(-abs(d)*58))
            layer = tint(layer,[255,222,202],.45*np.exp(-radius**2/.036))
            field = tint(field, layer, d*height*.72+.5)
        field += rng.normal(0,.72,(*field.shape[:2],1))
        canvas[row:row+len(y)] = np.clip(field,0,255).astype('uint8')
    path = ROOT / "backgrounds/astra" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(canvas).save(path, quality=94, optimize=True)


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
        surface = Image.new("RGB", (3,34), bg)
        draw = ImageDraw.Draw(surface)
        draw.line((0, 0, 2, 0), fill=edge)
        for n in range(1,6):
            surface.save(folder / f"title-{n}-{state}.png")
        for pos in ("left", "right"):
            side = Image.new("RGB", (3, 4), bg)
            x = 0 if pos == "left" else 2
            ImageDraw.Draw(side).line((x, 0, x, 3), fill=edge)
            side.save(folder / f"{pos}-{state}.png")
            upper = Image.new("RGBA",(12,34))
            ImageDraw.Draw(upper).rounded_rectangle((0,0,32,48),radius=11,fill=bg,outline=edge)
            if pos == "right":
                upper = upper.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            upper.save(folder / f"top-{pos}-{state}.png")
            corner = Image.new("RGB", (3,3), edge)
            corner.save(folder / f"bottom-{pos}-{state}.png")
        Image.new("RGB", (3,3), edge).save(folder / f"bottom-{state}.png")
    for state, bg, fg in (("active", face, ink), ("inactive", idle, dim),
                          ("prelight", face, ink), ("pressed", face, ink)):
        for control in ("menu","hide","maximize","maximize-toggled","close","shade","stick"):
            image = Image.new("RGB", (88,136), bg)
            draw = ImageDraw.Draw(image)
            draw.rectangle((0,0,87,3),fill=edge)
            color = {"close":"#ff625e","hide":"#ffbf39","maximize":"#2dc85e",
                     "maximize-toggled":"#2dc85e"}.get(control, hover)
            draw.ellipse((16,40,71,95),fill=hover if state=="inactive" else color)
            if state in ("pressed","prelight"):
                if control=="close":
                    draw.line((31,55,57,81), fill="#672125", width=6)
                    draw.line((31,81,57,55), fill="#672125", width=6)
                elif control=="hide":
                    draw.line((28,68,60,68), fill="#603605", width=6)
                else:
                    draw.rectangle((31,55,56,80),outline="#124523",width=5)
            image.resize((22,34),Image.Resampling.LANCZOS).save(folder / f"{control}-{state}.png")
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
    theme("Astra", "#f7f9fe", "#f2f4f8", "#172039", "#697387", "#b0b9ca", "#ced6e2")
    theme("Astra-Dark", "#1c202b", "#222635", "#f5f7fe", "#b1b8ca", "#434b60", "#49526a")
