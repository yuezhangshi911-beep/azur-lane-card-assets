import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_920_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch9"

FIXES = {
    # grid_b9_01
    1: (0.45, 0.36, 0.18),
    3: (0.29, 0.08, 0.24),
    7: (0.46, 0.06, 0.24),
    8: (0.41, 0.08, 0.22),
    9: (0.61, 0.08, 0.24),
    12: (0.37, 0.28, 0.18),
    13: (0.50, 0.16, 0.22),
    14: (0.55, 0.14, 0.26),
    15: (0.45, 0.28, 0.20),
    16: (0.50, 0.14, 0.24),
    17: (0.48, 0.08, 0.20),
    19: (0.45, 0.10, 0.24),
    20: (0.51, 0.10, 0.22),
    21: (0.50, 0.08, 0.24),
    22: (0.64, 0.18, 0.24),
    24: (0.57, 0.22, 0.20),
    25: (0.43, 0.12, 0.20),
    26: (0.45, 0.06, 0.24),
    29: (0.43, 0.08, 0.20),
    33: (0.41, 0.08, 0.26),
    # grid_b9_02
    34: (0.33, 0.10, 0.26),
    36: (0.31, 0.06, 0.24),
    37: (0.44, 0.18, 0.20),
    39: (0.48, 0.08, 0.24),
    40: (0.46, 0.06, 0.22),
    41: (0.36, 0.18, 0.22),
    43: (0.35, 0.12, 0.22),
    44: (0.50, 0.30, 0.20),
    47: (0.44, 0.28, 0.18),
    48: (0.40, 0.14, 0.22),
    49: (0.44, 0.08, 0.22),
    52: (0.48, 0.08, 0.22),
    54: (0.47, 0.22, 0.18),
    55: (0.61, 0.14, 0.26),
    57: (0.49, 0.22, 0.20),
    58: (0.34, 0.34, 0.20),
    65: (0.50, 0.14, 0.22),
    69: (0.50, 0.26, 0.18),
    71: (0.45, 0.42, 0.20),
    72: (0.37, 0.24, 0.24),
    # grid_b9_03
    74: (0.39, 0.12, 0.26),
    77: (0.61, 0.10, 0.20),
    78: (0.49, 0.06, 0.22),
    79: (0.41, 0.14, 0.20),
    80: (0.42, 0.12, 0.20),
    82: (0.30, 0.28, 0.22),
    83: (0.49, 0.28, 0.20),
    84: (0.47, 0.26, 0.22),
    86: (0.47, 0.14, 0.24),
    88: (0.44, 0.08, 0.24),
    89: (0.32, 0.20, 0.20),
    91: (0.52, 0.10, 0.22),
    94: (0.42, 0.08, 0.22),
    95: (0.54, 0.08, 0.22),
    96: (0.37, 0.10, 0.22),
    97: (0.46, 0.38, 0.20),
    98: (0.52, 0.08, 0.22),
    100: (0.32, 0.08, 0.24),
    103: (0.50, 0.14, 0.26),
    104: (0.31, 0.08, 0.24),
    # grid_b9_04
    108: (0.41, 0.24, 0.20),
    109: (0.49, 0.30, 0.20),
    112: (0.52, 0.26, 0.20),
    113: (0.49, 0.30, 0.18),
    115: (0.48, 0.20, 0.18),
}


def compute_box(w: int, h: int, cx_f: float, y1_f: float, h_f: float) -> list[int]:
    crop_h = max(120, min(h, int(round(h * h_f))))
    crop_w = int(round(crop_h * 0.8))
    if crop_w > w:
        crop_w = w
        crop_h = int(round(crop_w / 0.8))
    x1 = int(round(cx_f * w - crop_w / 2))
    y1 = int(round(y1_f * h))
    x1 = max(0, min(w - crop_w, x1))
    y1 = max(0, min(h - crop_h, y1))
    return [x1, y1, x1 + crop_w, y1 + crop_h]


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    fixed_items = []
    for idx, params in sorted(FIXES.items()):
        it = by_idx[idx]
        with Image.open(it["source_path"]) as im:
            rgba = im.convert("RGBA")
            w, h = rgba.size
            box = compute_box(w, h, *params)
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
        fixed_items.append(it)

    BATCH_CFG_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
    cdraw = ImageDraw.Draw(checker)
    for cy in range(0, 250, 16):
        for cx in range(0, 200, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                cdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))
    cols = 8
    rows = (len(fixed_items) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * 214 + 10, rows * 280 + 10), (32, 34, 42, 255))
    draw = ImageDraw.Draw(canvas)
    for i, it in enumerate(fixed_items):
        r, c = divmod(i, cols)
        x0, y0 = 10 + c * 214, 10 + r * 280
        with Image.open(ASSETS_DIR / it["char_slug"] / it["avatar_file"]) as av:
            tile = checker.copy()
            tile.alpha_composite(av.convert("RGBA"))
            canvas.alpha_composite(tile, (x0, y0))
        draw.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
        draw.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
        draw.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
    out = PREVIEW_DIR / "verify_r1.png"
    canvas.convert("RGB").save(out, format="PNG")
    print(f"Saved {out} ({len(fixed_items)} applied)")


if __name__ == "__main__":
    main()
