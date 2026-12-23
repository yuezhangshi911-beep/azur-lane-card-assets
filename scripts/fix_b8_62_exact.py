import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_800_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch8"

SHIFTS = {
    # debug_b8_01
    5: (-40, 0),
    6: (-30, -30),
    8: (20, 120),
    9: (120, 60),
    11: (-40, -10),
    12: (20, 10),
    16: (280, -40),
    17: (200, -10),
    19: (-20, 0),
    22: (-30, 80),
    27: (10, -20),
    28: (30, 0),
    30: (10, -20),
    33: (10, 0),
    35: (-20, 100),
    36: (50, 20),
    37: (60, 0),
    38: (10, 40),
    39: (10, 40),
    40: (10, -20),
    42: (20, -20),
    46: (0, 60),
    48: (-30, -10),
    52: (120, 0),
    # debug_b8_02
    53: (-80, 10),
    54: (-10, 40),
    55: (-40, 120),
    56: (140, 40),
    60: (140, -10),
    64: (0, 10),
    65: (60, 160),
    66: (30, -60),
    67: (-20, 40),
    73: (-10, -20),
    74: (80, 60),
    76: (-60, 260),
    80: (10, -20),
    82: (-20, -10),
    84: (30, 10),
    85: (60, 0),
    86: (10, -30),
    87: (40, -50),
    91: (100, -20),
    93: (120, -20),
    96: (20, -20),
    102: (80, 40),
    108: (10, -40),
    111: (10, -20),
    # debug_b8_03
    112: (50, -60),
    113: (0, -100),
    114: (10, 40),
    116: (-280, 60),
    118: (-10, 20),
    119: (40, 0),
    120: (20, -20),
    121: (10, -40),
    122: (0, 60),
    123: (-60, 10),
    124: (30, 0),
    128: (-80, 0),
    130: (40, -20),
    131: (40, 0),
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
    out = PREVIEW_DIR / "verify_b8_62.png"
    canvas.convert("RGB").save(out, format="PNG")
    print(f"Saved {out} ({len(fixed)} fixed)")


if __name__ == "__main__":
    main()
