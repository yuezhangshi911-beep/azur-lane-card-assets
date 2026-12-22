import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_700_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch7"

# Exact pixel deltas (dx, dy) from current crop_box
SHIFTS = {
    # debug_b7_01
    2: (60, -20),
    3: (110, 0),
    4: (100, -10),
    5: (30, 50),
    6: (10, -80),
    8: (-20, -20),
    11: (20, -20),
    13: (60, 0),
    15: (20, -10),
    16: (30, -140),
    18: (10, 10),
    22: (60, 10),
    23: (60, -10),
    24: (-80, 60),
    # debug_b7_02
    25: (-150, -30),
    29: (-130, 0),
    37: (-40, 20),
    39: (100, 0),
    42: (-10, 10),
    43: (160, 10),
    44: (10, 20),
    48: (200, 20),
    49: (190, -20),
    50: (40, 10),
    53: (140, -10),
    54: (20, -20),
    55: (200, 20),
    56: (20, -120),
    59: (20, 0),
    60: (100, 0),
    61: (10, 0),
    62: (0, 20),
    63: (0, 160),
    64: (10, -80),
    66: (20, -10),
    67: (10, -80),
    68: (220, 0),
    71: (130, -10),
    72: (100, -10),
    73: (0, 40),
    76: (140, -10),
    77: (10, 40),
    78: (-100, 20),
    79: (150, 20),
    83: (20, 20),
    84: (10, 10),
    86: (150, -10),
    90: (10, 20),
    # debug_b7_03
    92: (20, -10),
    93: (210, -10),
    96: (100, 0),
    97: (20, 0),
    98: (0, -20),
    99: (30, 0),
    100: (60, -20),
    104: (20, 10),
    105: (40, 0),
    107: (80, 0),
    108: (-20, -30),
    109: (40, 0),
    111: (10, 0),
    112: (20, 10),
    114: (20, -80),
    116: (160, 0),
    118: (10, 0),
    119: (-20, -20),
    120: (10, 10),
    121: (170, 0),
    122: (80, 0),
    125: (30, 0),
    131: (-10, 0),
    132: (0, -10),
    # debug_b7_04
    134: (20, 0),
    135: (-20, -10),
    137: (220, -40),
    138: (20, -40),
    140: (130, 0),
    141: (30, 0),
    142: (20, 0),
    143: (10, -40),
    144: (140, -10),
    148: (20, -20),
    149: (10, -20),
    150: (90, 0),
    152: (20, 0),
    154: (80, 0),
    158: (110, 0),
    159: (10, 40),
    160: (160, 50),
    161: (-160, 20),
    162: (0, 120),
    168: (10, -80),
    174: (20, 0),
    175: (-10, -100),
    178: (20, -40),
    182: (90, 0),
    # debug_b7_05
    185: (0, 10),
    189: (0, 140),
    190: (20, 0),
    192: (10, 60),
    193: (60, -130),
    194: (0, 0),
    199: (-10, 10),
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
    per_page = 96
    cols = 8
    for p_idx in range(0, len(fixed), per_page):
        chunk = fixed[p_idx:p_idx + per_page]
        rows = (len(chunk) + cols - 1) // cols
        canvas = Image.new("RGBA", (cols * 214 + 10, rows * 280 + 10), (32, 34, 42, 255))
        draw = ImageDraw.Draw(canvas)
        for i, it in enumerate(chunk):
            r, c = divmod(i, cols)
            x0, y0 = 10 + c * 214, 10 + r * 280
            with Image.open(ASSETS_DIR / it["char_slug"] / it["avatar_file"]) as av:
                tile = checker.copy()
                tile.alpha_composite(av.convert("RGBA"))
                canvas.alpha_composite(tile, (x0, y0))
            draw.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
            draw.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
            draw.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
        out = PREVIEW_DIR / f"verify_b7_r2_{p_idx // per_page + 1:02d}.png"
        canvas.convert("RGB").save(out, format="PNG")
        print(f"Saved {out}")
    print(f"Fixed {len(fixed)} items!")


if __name__ == "__main__":
    main()
