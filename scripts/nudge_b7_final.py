import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFG = ROOT / "batch_700_config.json"
PREVIEW_DIR = ROOT / "previews_batch" / "batch7"
SHIFTS = {
    2: (40, -100),
    3: (70, -60),
    4: (80, -40),
    13: (-90, 20),
    15: (-70, 0),
    16: (0, -110),
    18: (-30, 0),
    22: (60, -20),
    23: (60, -10),
    24: (60, 0),
    37: (-50, 0),
    42: (0, 70),
    43: (120, -20),
    48: (140, 20),
    49: (130, -20),
    55: (90, -10),
    59: (30, -50),
    63: (-50, 120),
    66: (40, -30),
    68: (90, 0),
    78: (-100, -10),
    86: (50, -30),
    90: (60, -10),
    92: (-60, 0),
    97: (50, -10),
    100: (-70, 0),
    105: (50, 0),
    108: (-60, -10),
    109: (50, 0),
    118: (-60, -10),
    121: (120, 0),
    131: (30, 10),
    143: (-50, -20),
    144: (80, 0),
    149: (-40, 20),
    150: (-40, 10),
    160: (120, 40),
    161: (-100, 40),
    162: (0, 90),
    168: (-40, -100),
    175: (-10, -80),
    178: (60, 0),
    182: (110, 0),
    185: (-40, -10),
    199: (-90, 10),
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
cols = 8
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
canvas.convert("RGB").save(PREVIEW_DIR / "verify_b7_final.png", format="PNG")
print("DONE", len(fixed))
