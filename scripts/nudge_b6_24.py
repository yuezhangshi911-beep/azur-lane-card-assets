import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_600_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch6"

SHIFTS = {
    4: (60, 0),
    8: (120, 60),
    18: (30, 20),
    35: (120, 20),
    41: (30, 10),
    46: (0, -90),
    55: (-30, 20),
    96: (40, 50),
    99: (-40, -10),
    102: (0, -70),
    121: (90, 0),
    122: (-70, -10),
    125: (70, 10),
    129: (-50, -70),
    131: (60, -110),
    132: (90, -120),
    136: (110, 20),
    142: (90, 0),
    144: (-40, 20),
    147: (110, -10),
    148: (90, 40),
    154: (-40, -20),
    157: (-150, 10),
    161: (-30, 10),
}


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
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
            av_path = ASSETS_DIR / it["char_slug"] / it["avatar_file"]
            av_q = 86
            for q in [86, 78, 70, 60]:
                av.save(av_path, format="WEBP", quality=q, method=4)
                av_q = q
                if av_path.stat().st_size <= 50 * 1024:
                    break
            it["crop_box"] = box
            it["avatar_bytes"] = av_path.stat().st_size
            it["avatar_q"] = av_q
        fixed.append(it)

    BATCH_CFG_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
    cdraw = ImageDraw.Draw(checker)
    for cy in range(0, 250, 16):
        for cx in range(0, 200, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                cdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))
    cols = 8
    rows = (len(fixed) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * 214 + 10, rows * 280 + 10), (32, 34, 42, 255))
    draw = ImageDraw.Draw(canvas)
    for i, it in enumerate(fixed):
        r, c = divmod(i, cols)
        x0, y0 = 10 + c * 214, 10 + r * 280
        with Image.open(ASSETS_DIR / it["char_slug"] / it["avatar_file"]) as av:
            tile = checker.copy()
            tile.alpha_composite(av.convert("RGBA"))
            canvas.alpha_composite(tile, (x0, y0))
        draw.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
        draw.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
        draw.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
    out = PREVIEW_DIR / "verify_b6_24.png"
    canvas.convert("RGB").save(out, format="PNG")
    print(f"Saved {out} ({len(fixed)} nudged)")


if __name__ == "__main__":
    main()
