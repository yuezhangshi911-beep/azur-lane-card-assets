import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFG = ROOT / "batch_700_config.json"
PREVIEW_DIR = ROOT / "previews_batch" / "batch7"
SHIFTS = {
    13: (-90, 90),
    16: (80, -20),
    18: (60, 0),
    24: (-60, -100),
    42: (-60, 30),
    43: (120, 0),
    48: (120, 40),
    63: (10, 240),
    66: (40, -90),
    78: (-100, 70),
    92: (80, 0),
    100: (120, -20),
    108: (120, -40),
    109: (-40, 0),
    131: (60, 0),
    143: (120, 20),
    149: (120, 10),
    150: (90, 20),
    161: (-120, 60),
    168: (210, 60),
    175: (10, 120),
}
items = json.loads(CFG.read_text(encoding="utf-8"))
by_idx = {it["index"]: it for it in items}
fixed = []
for idx, (dx, dy) in sorted(SHIFTS.items()):
    it = by_idx[idx]
    with Image.open(it["source_path"]) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        x1, y1, x2, y2 = it["crop_box"]
        bw, bh = x2 - x1, y2 - y1
        nx1 = max(0, min(w - bw, x1 + dx))
        ny1 = max(0, min(h - bh, y1 + dy))
        box = [nx1, ny1, nx1 + bw, ny1 + bh]
        av = rgba.crop(tuple(box)).resize((200, 250), Image.Resampling.LANCZOS)
        p = ROOT / "assets" / it["char_slug"] / it["avatar_file"]
        av.save(p, "WEBP", quality=86, method=4)
        it["crop_box"] = box
        it["avatar_bytes"] = p.stat().st_size
    fixed.append(it)
CFG.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
cd = ImageDraw.Draw(checker)
for cy in range(0, 250, 16):
    for cx in range(0, 200, 16):
        if ((cx // 16) + (cy // 16)) % 2 == 0:
            cd.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))
cols = 7
rows = (len(fixed) + cols - 1) // cols
canvas = Image.new("RGBA", (cols * 214 + 10, rows * 280 + 10), (32, 34, 42, 255))
d = ImageDraw.Draw(canvas)
for i, it in enumerate(fixed):
    r, c = divmod(i, cols)
    x0, y0 = 10 + c * 214, 10 + r * 280
    with Image.open(ROOT / "assets" / it["char_slug"] / it["avatar_file"]) as av:
        t = checker.copy()
        t.alpha_composite(av.convert("RGBA"))
        canvas.alpha_composite(t, (x0, y0))
    d.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
    d.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
    d.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
canvas.convert("RGB").save(PREVIEW_DIR / "verify_b7_21.png", format="PNG")
print("DONE", len(fixed))
