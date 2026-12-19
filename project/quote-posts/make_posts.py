"""Plain black quote posts (1080x1350) with @realmofthegreats watermark.
Usage: python3 make_posts.py quotes.txt out_dir
quotes.txt: one post per line -> quote | author   (author optional)
"""
import sys, os, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = "@realmofthegreats"
W, H = 1080, 1350
WHITE, GREY, GOLD = (245, 245, 240), (150, 150, 150), (201, 168, 90)

def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(HERE, "fonts", name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

def tiled_watermark(img):
    layer = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font("Montserrat.ttf", 30, 600)
    step_x, step_y = 520, 170
    for row, y in enumerate(range(0, H * 2, step_y)):
        off = (row % 2) * step_x // 2
        for x in range(-step_x, W * 2, step_x):
            d.text((x + off, y), HANDLE, font=f, fill=(255, 255, 255, 14))
    layer = layer.rotate(30, resample=Image.BICUBIC)
    layer = layer.crop((W // 2, H // 2, W // 2 + W, H // 2 + H))
    img.alpha_composite(layer)

def make(quote, author, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    tiled_watermark(img)
    d = ImageDraw.Draw(img)
    maxw = W - 2 * 120
    for size in range(78, 40, -2):
        qf = font("PlayfairDisplay.ttf", size, 600)
        lines = wrap(d, quote, qf, maxw)
        lh = int(size * 1.32)
        if len(lines) * lh <= 640:
            break
    af = font("Montserrat.ttf", 30, 500)
    block = len(lines) * lh + (110 if author else 0)
    y = (H - block) // 2 - 40
    # opening quote mark
    d.text((W // 2, y - 40), "\u201c", font=font("PlayfairDisplay.ttf", 150, 700), fill=GOLD, anchor="ms")
    for ln in lines:
        d.text((W // 2, y), ln, font=qf, fill=WHITE, anchor="ma")
        y += lh
    if author:
        y += 40
        d.line((W // 2 - 30, y, W // 2 + 30, y), fill=GOLD, width=2)
        d.text((W // 2, y + 30), author.upper(), font=af, fill=GREY, anchor="ma")
    # handle under the quote block + bottom bar
    hf = font("Montserrat.ttf", 34, 600)
    d.text((W // 2, H - 110), HANDLE, font=hf, fill=WHITE, anchor="mm")
    d.text((W // 2, H - 68), "REALM OF THE GREATS", font=font("Montserrat.ttf", 20, 500), fill=GREY, anchor="mm")
    img.convert("RGB").save(path, quality=95)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    n = 0
    for line in open(src, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        q, _, a = line.partition("|")
        n += 1
        make(q.strip(), a.strip(), os.path.join(out, f"{n:02d}.jpg"))
    print(n, "posts")
