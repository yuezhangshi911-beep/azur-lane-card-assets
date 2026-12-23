import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_800_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch8"

FIXES = {
    # grid_b8_01
    2: (0.49, 0.30, 0.16),
    3: (0.46, 0.22, 0.18),
    5: (0.46, 0.26, 0.18),
    6: (0.37, 0.04, 0.22),
    8: (0.49, 0.18, 0.18),
    9: (0.46, 0.22, 0.18),
    11: (0.64, 0.66, 0.22),
    12: (0.50, 0.22, 0.18),
    14: (0.51, 0.26, 0.18),
    15: (0.53, 0.12, 0.20),
    16: (0.42, 0.32, 0.18),
    17: (0.52, 0.12, 0.22),
    18: (0.44, 0.24, 0.16),
    19: (0.52, 0.18, 0.20),
    20: (0.57, 0.12, 0.20),
    21: (0.44, 0.08, 0.22),
    22: (0.51, 0.34, 0.18),
    25: (0.51, 0.16, 0.18),
    27: (0.51, 0.44, 0.18),
    28: (0.61, 0.22, 0.22),
    # grid_b8_02
    30: (0.49, 0.36, 0.18),
    31: (0.42, 0.08, 0.22),
    32: (0.53, 0.42, 0.18),
    33: (0.42, 0.08, 0.22),
    34: (0.54, 0.22, 0.20),
    35: (0.58, 0.26, 0.18),
    36: (0.40, 0.34, 0.20),
    37: (0.50, 0.32, 0.18),
    38: (0.51, 0.28, 0.18),
    39: (0.46, 0.24, 0.20),
    40: (0.46, 0.34, 0.18),
    41: (0.50, 0.48, 0.18),
    42: (0.42, 0.16, 0.22),
    43: (0.50, 0.24, 0.18),
    44: (0.52, 0.26, 0.20),
    46: (0.47, 0.28, 0.18),
    47: (0.48, 0.34, 0.18),
    48: (0.31, 0.12, 0.22),
    49: (0.47, 0.16, 0.18),
    50: (0.48, 0.28, 0.18),
    # grid_b8_03
    52: (0.44, 0.28, 0.18),
    53: (0.36, 0.10, 0.22),
    54: (0.50, 0.24, 0.18),
    55: (0.43, 0.26, 0.18),
    56: (0.58, 0.18, 0.20),
    57: (0.43, 0.26, 0.22),
    58: (0.50, 0.22, 0.18),
    59: (0.50, 0.22, 0.20),
    60: (0.48, 0.30, 0.18),
    61: (0.49, 0.30, 0.18),
    62: (0.46, 0.28, 0.18),
    64: (0.51, 0.26, 0.18),
    65: (0.49, 0.32, 0.18),
    66: (0.51, 0.16, 0.20),
    67: (0.44, 0.28, 0.18),
    69: (0.46, 0.34, 0.18),
    70: (0.50, 0.18, 0.20),
    71: (0.49, 0.24, 0.18),
    72: (0.51, 0.22, 0.18),
    73: (0.51, 0.28, 0.18),
    # grid_b8_04
    74: (0.44, 0.32, 0.20),
    76: (0.51, 0.50, 0.20),
    77: (0.49, 0.20, 0.18),
    78: (0.50, 0.12, 0.20),
    79: (0.51, 0.22, 0.18),
    80: (0.49, 0.12, 0.20),
    81: (0.47, 0.28, 0.18),
    82: (0.45, 0.24, 0.18),
    83: (0.48, 0.26, 0.18),
    84: (0.49, 0.26, 0.18),
    85: (0.44, 0.18, 0.20),
    86: (0.50, 0.24, 0.18),
    87: (0.46, 0.16, 0.20),
    88: (0.46, 0.28, 0.18),
    89: (0.50, 0.34, 0.18),
    90: (0.51, 0.20, 0.20),
    91: (0.45, 0.18, 0.18),
    92: (0.48, 0.24, 0.18),
    93: (0.44, 0.18, 0.20),
    96: (0.47, 0.24, 0.18),
    # grid_b8_05
    97: (0.50, 0.30, 0.18),
    98: (0.49, 0.24, 0.18),
    99: (0.48, 0.28, 0.18),
    102: (0.48, 0.22, 0.20),
    104: (0.50, 0.16, 0.18),
    105: (0.49, 0.24, 0.18),
    108: (0.48, 0.16, 0.20),
    111: (0.49, 0.22, 0.18),
    112: (0.51, 0.20, 0.18),
    113: (0.46, 0.16, 0.20),
    114: (0.50, 0.24, 0.18),
    115: (0.46, 0.28, 0.18),
    116: (0.37, 0.26, 0.18),
    117: (0.47, 0.28, 0.20),
    118: (0.48, 0.28, 0.18),
    119: (0.41, 0.26, 0.18),
    120: (0.52, 0.30, 0.18),
    121: (0.50, 0.26, 0.18),
    122: (0.49, 0.34, 0.18),
    123: (0.45, 0.32, 0.18),
    # grid_b8_06
    124: (0.50, 0.24, 0.18),
    125: (0.44, 0.26, 0.18),
    127: (0.51, 0.34, 0.18),
    128: (0.46, 0.18, 0.18),
    130: (0.43, 0.12, 0.20),
    131: (0.51, 0.20, 0.20),
    132: (0.42, 0.24, 0.18),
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


def build_verify_sheets(items: list[dict], prefix: str):
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
    cdraw = ImageDraw.Draw(checker)
    for cy in range(0, 250, 16):
        for cx in range(0, 200, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                cdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))
    per_page = 96
    cols = 8
    for p_idx in range(0, len(items), per_page):
        chunk = items[p_idx:p_idx + per_page]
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
        out_path = PREVIEW_DIR / f"{prefix}_{p_idx // per_page + 1:02d}.png"
        canvas.convert("RGB").save(out_path, format="PNG")
        print(f"Saved {out_path}")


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
    build_verify_sheets(fixed_items, "verify_r1")
    print(f"Applied {len(fixed_items)} recrops!")


if __name__ == "__main__":
    main()
