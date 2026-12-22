import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFG = ROOT / "batch_700_config.json"
PREVIEW_DIR = ROOT / "previews_batch" / "batch7"
items = json.loads(CFG.read_text(encoding="utf-8"))
by_idx = {it["index"]: it for it in items}

ABS = {
    24: (0.37, 0.36, 0.16),
    63: (0.43, 0.56, 0.24),
    161: (0.23, 0.38, 0.24),
}
SHIFTS = {
    13: (30, 180),
    43: (120, -20),
    66: (-20, -120),
    78: (-40, 40),
    92: (90, 0),
    100: (110, -10),
    109: (90, -20),
    143: (120, 60),
    175: (90, 20),
}

def abs_box(w, h, cx_f, y1_f, h_f):
    ch = max(120, min(h, int(round(h * h_f))))
    cw = int(round(ch * 0.8))
    if cw > w:
        cw = w
        ch = int(round(cw / 0.8))
    x1 = max(0, min(w - cw, int(round(cx_f * w - cw / 2))))
    y1 = max(0, min(h - ch, int(round(y1_f * h))))
    return [x1, y1, x1 + cw, y1 + ch]

ids = sorted(set(ABS.keys()) | set(SHIFTS.keys()))
fixed = []
for idx in ids:
    it = by_idx[idx]
    with Image.open(it["source_path"]) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        if idx in ABS:
            box = abs_box(w, h, *ABS[idx])
        else:
            dx, dy = SHIFTS[idx]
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
cols = 6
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
canvas.convert("RGB").save(PREVIEW_DIR / "verify_b7_12.png", format="PNG")
print("DONE", len(fixed))
