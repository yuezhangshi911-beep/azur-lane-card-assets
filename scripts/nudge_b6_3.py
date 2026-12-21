import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFG = ROOT / "batch_600_config.json"
PREVIEW_DIR = ROOT / "previews_batch" / "batch6"
items = json.loads(CFG.read_text(encoding="utf-8"))
by_idx = {it["index"]: it for it in items}

def mod_box(box, w, h, dx=0, dy=0, scale=1.0):
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    cx = (x1 + x2) / 2 + dx
    cy = (y1 + y2) / 2 + dy
    nh = max(120, min(h, int(round(bh * scale))))
    nw = int(round(nh * 0.8))
    if nw > w:
        nw = w
        nh = int(round(nw / 0.8))
    nx1 = max(0, min(w - nw, int(round(cx - nw / 2))))
    ny1 = max(0, min(h - nh, int(round(cy - nh / 2))))
    return [nx1, ny1, nx1 + nw, ny1 + nh]

SPECS = {
    8: (-35, 0, 1.15),
    99: (-20, -40, 1.40),
    161: (-70, 0, 1.0),
}
fixed = []
for idx, (dx, dy, sc) in SPECS.items():
    it = by_idx[idx]
    with Image.open(it["source_path"]) as im:
        w, h = im.size
        box = mod_box(it["crop_box"], w, h, dx, dy, sc)
        av = im.convert("RGBA").crop(tuple(box)).resize((200, 250), Image.Resampling.LANCZOS)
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
canvas = Image.new("RGBA", (len(fixed) * 214 + 10, 290), (32, 34, 42, 255))
d = ImageDraw.Draw(canvas)
for i, it in enumerate(fixed):
    x0, y0 = 10 + i * 214, 10
    with Image.open(ROOT / "assets" / it["char_slug"] / it["avatar_file"]) as av:
        t = checker.copy()
        t.alpha_composite(av.convert("RGBA"))
        canvas.alpha_composite(t, (x0, y0))
    d.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
    d.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
    d.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
canvas.convert("RGB").save(PREVIEW_DIR / "verify_b6_3.png", format="PNG")
print("OK")
