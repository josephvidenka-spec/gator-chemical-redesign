"""Makes the light phone versions of the scroll animations in frames-m/.

    python3 src/make_mobile_frames.py

Half the size and every other frame of frames/, with the colour boost and the soft edge fade
built into each image, so phones only have to draw a picture (no live filters or masks).
"""
import glob, os
from PIL import Image, ImageEnhance, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def fade_mask(w, h):
    m = Image.new("L", (w, h), 255)
    px = m.load()
    fx, fy = int(w * .10), int(h * .07)
    for y in range(h):
        ay = min(1, y / fy, (h - 1 - y) / fy)
        for x in range(w):
            ax = min(1, x / fx, (w - 1 - x) / fx)
            px[x, y] = int(255 * max(0, min(ax, ay)) ** 1.4)
    return m
masks = {}
for d in sorted(glob.glob(f"{ROOT}/frames/*/")):
    name = os.path.basename(d.rstrip("/"))
    fs = sorted(glob.glob(d + "*.jpg"))
    out = f"{ROOT}/frames-m/{name}"; os.makedirs(out, exist_ok=True)
    for f in glob.glob(out + "/*.jpg"): os.remove(f)
    for i, f in enumerate(fs[::2]):
        im = Image.open(f).convert("RGB")
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(.92)).enhance(1.2)
        key = im.size
        if key not in masks: masks[key] = fade_mask(*key)
        im = ImageChops.multiply(im, Image.merge("RGB", [masks[key]] * 3))
        im.save(f"{out}/{i + 1:03d}.jpg", quality=72, optimize=True, progressive=True)
    print(name, len(fs[::2]), "frames")
