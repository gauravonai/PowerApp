"""Watermark backgrounds from the backhoe photo (app/media/source/bg-backhoe-photo.png) for the v3 combos.
Each is a finished image, so Power Apps only shows it in an Image control (no blend modes needed).

    <python with Pillow> tools/mock/v3/make_wm.py   -> tools/mock/v3/img/*.jpg
"""
import os

from PIL import Image, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(ROOT, "app", "media", "source", "bg-backhoe-photo.png")
OUT = os.path.join(HERE, "img")


def fit(im, w, h, ax=0.5, ay=0.5):
    """Cover-crop to w x h, anchor (ax, ay) 0..1."""
    s = max(w / im.width, h / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = round((r.width - w) * ax), round((r.height - h) * ay)
    return r.crop((x, y, x + w, y + h))


def solid(w, h, hexc):
    return Image.new("RGB", (w, h), hexc)


def save(im, name):
    im.convert("RGB").save(os.path.join(OUT, name), "JPEG", quality=84, optimize=True, progressive=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    src = Image.open(SRC).convert("RGB")
    grey = ImageOps.grayscale(src).convert("RGB")
    grey = ImageEnhance.Contrast(grey).enhance(1.35)

    # light canvas (A, mixed overview): grey machine at ~9 % on #F3F4F5, machine to the right
    save(Image.blend(solid(1366, 708, "#F3F4F5"), fit(grey, 1366, 708, 0.85, 0.55), 0.10), "wm-light.jpg")
    # A welcome: black brand panel with the machine, dimmed
    # machine in the lower part, the sky fades into black so the title above stays clean
    w = 860
    ph = src.resize((w, round(src.height * w / src.width)), Image.LANCZOS)
    ph = ph.crop((w - 640, 0, w, ph.height))
    panel = solid(640, 768, "#0E0E0F")
    panel.paste(ph, (0, 768 - ph.height))
    top = 768 - ph.height
    shade = Image.new("L", (640, 768))
    shade.putdata([255 if y < top else int(255 * min(1.0, max(0.18, 1 - (y - top) / 260 + 0.18 * (1 - x / 639))))
                   for y in range(768) for x in range(640)])
    save(Image.composite(solid(640, 768, "#0E0E0F"), panel, shade), "wm-a-panel.jpg")
    # B: yellow duotone (dark = deep amber, light = JCB yellow)
    duo = ImageOps.colorize(ImageOps.grayscale(src), black="#B87A00", white="#FCB026", mid="#E79D12")
    save(Image.blend(solid(1366, 768, "#FCB026"), fit(duo, 1366, 768, 0.85, 0.5), 0.55), "wm-b-welcome.jpg")
    save(Image.blend(solid(1366, 210, "#FCB026"), fit(duo, 1366, 210, 0.9, 0.62), 0.55), "wm-b-band.jpg")
    # C: night site, colour kept, dark
    save(Image.blend(solid(1366, 768, "#0F1012"), fit(src, 1366, 768, 0.75, 0.5), 0.34), "wm-c-welcome.jpg")
    save(Image.blend(solid(1366, 708, "#0F1012"), fit(src, 1366, 708, 0.85, 0.55), 0.19), "wm-c-canvas.jpg")
    print("watermarks ->", OUT, sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
