"""Plain black 'notes' style posts (1080x1440, 3:4) with @realmofthegreats.
Usage: python3 make_notes.py posts.txt out_dir
posts.txt: posts separated by a line containing only ---. Line breaks are kept.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = "@realmofthegreats"
W, H, MX = 1080, 1440, 86
WHITE, BODY, GREY = (255, 255, 255), (214, 214, 214), (120, 120, 120)

def font(size, weight=380):
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter.ttf"), size)
    f.set_variation_by_axes([min(32, max(14, size * 0.6)), weight])
    return f

def wrap(d, para, f, maxw):
    if not para:
        return [""]
    lines, cur = [], ""
    for w in para.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def tiled(img):
    layer = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer); f = font(28, 500)
    for r, y in enumerate(range(0, H * 2, 190)):
        for x in range(-560, W * 2, 560):
            d.text((x + (r % 2) * 280, y), HANDLE, font=f, fill=(255, 255, 255, 9))
    layer = layer.rotate(30, resample=Image.BICUBIC).crop((W // 2, H // 2, W // 2 + W, H // 2 + H))
    img.alpha_composite(layer)

def layout(d, text, size):
    """First paragraph = hook (bold, bigger). Lines starting with * = bold emphasis."""
    paras = text.split("\n")
    hook_end = paras.index("") if "" in paras else 1
    rows = []  # (text, font, lineheight, colour)
    hs = int(size * 1.45)
    hf, bf, nf = font(hs, 760), font(size, 650), font(size)
    for i, p in enumerate(paras):
        p = p.strip()
        if i < hook_end:
            for l in wrap(d, p, hf, W - 2 * MX): rows.append((l, hf, int(hs * 1.18), WHITE))
        elif p.startswith("*"):
            for l in wrap(d, p[1:].strip(), bf, W - 2 * MX): rows.append((l, bf, int(size * 1.36), WHITE))
        else:
            for l in wrap(d, p, nf, W - 2 * MX): rows.append((l, nf, int(size * 1.36) if p else int(size * 0.9), BODY))
    return rows

def make(text, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); tiled(img)
    d = ImageDraw.Draw(img)
    for size in range(56, 26, -2):
        rows = layout(d, text, size)
        if sum(r[2] for r in rows) <= 1100: break
    lh = int(size * 1.36); hgap = int(lh * 1.6)
    y = (H - (sum(r[2] for r in rows) + hgap)) // 2
    for t, f, h, c in rows:
        d.text((MX, y), t, font=f, fill=c); y += h
    d.text((MX, y + hgap - lh), HANDLE, font=font(max(26, int(size * 0.62)), 500), fill=GREY)
    img.convert("RGB").save(path, quality=95)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    posts = [p.strip("\n") for p in open(src, encoding="utf-8").read().split("\n---\n") if p.strip()]
    for i, p in enumerate(posts, 1):
        make(p, os.path.join(out, f"{i:02d}.jpg"))
    print(len(posts), "posts")
