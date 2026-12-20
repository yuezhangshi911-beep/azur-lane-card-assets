import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_500_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch5"

# Absolute fixes: index -> (cx_f, y1_f, h_f)
ABS_FIXES = {
    1: (0.57, 0.04, 0.22),
    2: (0.58, 0.14, 0.24),
    20: (0.45, 0.18, 0.20),
    29: (0.68, 0.28, 0.24),
    32: (0.36, 0.41, 0.16),
    36: (0.28, 0.34, 0.18),
    37: (0.48, 0.38, 0.18),
    49: (0.46, 0.12, 0.20),
    57: (0.77, 0.06, 0.24),
    58: (0.51, 0.34, 0.18),
    62: (0.40, 0.24, 0.18),
    63: (0.56, 0.38, 0.18),
    68: (0.46, 0.26, 0.20),
    72: (0.44, 0.24, 0.20),
    75: (0.41, 0.24, 0.20),
    76: (0.41, 0.14, 0.22),
    90: (0.49, 0.26, 0.18),
    96: (0.30, 0.16, 0.20),
    101: (0.57, 0.12, 0.20),
    123: (0.48, 0.10, 0.22),
    141: (0.70, 0.18, 0.26),
    143: (0.44, 0.14, 0.20),
    153: (0.52, 0.08, 0.22),
    161: (0.33, 0.06, 0.20),
    162: (0.45, 0.18, 0.16),
    167: (0.70, 0.28, 0.18),
    168: (0.39, 0.20, 0.18),
    185: (0.45, 0.06, 0.20),
    187: (0.26, 0.18, 0.24),
    188: (0.37, 0.16, 0.20),
    197: (0.36, 0.26, 0.18),
    202: (0.48, 0.02, 0.20),
}

# Relative nudges on current crop_box: index -> (dx_box_frac, dy_box_frac, scale)
REL_FIXES = {
    3: (0.20, -0.05, 1.0),
    5: (0.25, 0.0, 1.0),
    6: (-0.18, -0.02, 1.0),
    8: (0.12, -0.05, 1.05),
    10: (-0.08, -0.05, 0.85),
    12: (-0.10, 0.0, 1.0),
    19: (-0.15, 0.0, 1.0),
    21: (0.25, 0.0, 1.05),
    22: (0.22, -0.05, 1.0),
    23: (0.06, 0.0, 1.0),
    24: (-0.08, 0.0, 1.0),
    28: (0.0, -0.22, 1.0),
    31: (0.12, 0.0, 1.0),
    35: (0.08, 0.0, 1.0),
    38: (0.08, 0.0, 1.0),
    40: (-0.08, 0.0, 1.0),
    41: (0.20, 0.0, 1.0),
    43: (-0.08, 0.0, 1.0),
    53: (0.20, -0.05, 1.0),
    54: (0.25, -0.05, 1.0),
    55: (0.0, -0.18, 0.80),
    56: (-0.22, 0.0, 1.0),
    59: (0.0, -0.18, 0.85),
    60: (-0.22, 0.0, 1.0),
    69: (0.15, 0.15, 1.0),
    85: (-0.22, -0.05, 1.0),
    88: (0.20, 0.0, 1.0),
    89: (0.10, 0.0, 1.0),
    97: (0.10, 0.0, 1.0),
    98: (0.0, -0.10, 1.0),
    100: (0.08, 0.0, 1.0),
    103: (-0.08, -0.10, 1.0),
    104: (0.22, 0.0, 1.0),
    105: (0.10, 0.0, 1.0),
    108: (0.24, 0.0, 1.0),
    109: (-0.18, 0.0, 1.0),
    114: (-0.10, -0.05, 0.85),
    117: (-0.05, 0.08, 1.0),
    118: (0.20, 0.0, 1.0),
    120: (0.22, 0.0, 1.0),
    122: (-0.22, 0.0, 1.0),
    124: (0.22, 0.0, 1.0),
    125: (-0.24, 0.0, 1.0),
    126: (0.0, -0.16, 1.0),
    132: (0.08, 0.0, 1.0),
    133: (-0.22, 0.0, 1.0),
    134: (0.08, 0.0, 1.0),
    135: (0.0, -0.18, 1.0),
    136: (0.24, 0.0, 1.0),
    138: (0.08, 0.0, 1.0),
    140: (-0.24, 0.0, 1.0),
    142: (-0.20, 0.0, 1.0),
    144: (0.08, 0.0, 1.0),
    145: (0.0, 0.14, 1.0),
    146: (0.10, 0.0, 0.85),
    147: (0.24, 0.0, 1.0),
    150: (-0.12, 0.0, 0.85),
    152: (-0.08, 0.0, 1.0),
    154: (0.08, 0.0, 1.0),
    157: (0.08, 0.0, 1.0),
    158: (-0.20, 0.0, 1.0),
    160: (0.08, 0.0, 1.0),
    164: (0.22, 0.0, 1.0),
    166: (0.08, 0.0, 1.0),
    169: (0.08, 0.0, 1.0),
    170: (0.08, 0.0, 1.0),
    172: (0.24, 0.0, 1.0),
    177: (0.08, 0.0, 1.0),
    179: (0.20, 0.0, 1.0),
    180: (-0.08, 0.0, 1.0),
    181: (-0.08, 0.0, 1.0),
    182: (0.08, 0.0, 1.0),
    183: (0.22, 0.0, 1.0),
    184: (0.08, 0.0, 1.0),
    186: (0.22, 0.0, 1.0),
    190: (0.08, 0.0, 1.0),
    196: (0.08, 0.0, 1.0),
    198: (0.08, 0.0, 1.0),
    200: (0.08, 0.0, 1.0),
    201: (0.0, 0.14, 1.0),
    204: (-0.08, 0.0, 1.0),
}


def compute_abs_box(w: int, h: int, cx_f: float, y1_f: float, h_f: float) -> list[int]:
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


def compute_rel_box(w: int, h: int, box: list[int], dx_f: float, dy_f: float, scale: float) -> list[int]:
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    cx = (x1 + x2) / 2.0 + dx_f * bw
    cy = (y1 + y2) / 2.0 + dy_f * bh
    nh = max(120, min(h, int(round(bh * scale))))
    nw = int(round(nh * 0.8))
    if nw > w:
        nw = w
        nh = int(round(nw / 0.8))
    nx1 = max(0, min(w - nw, int(round(cx - nw / 2.0))))
    ny1 = max(0, min(h - nh, int(round(cy - nh / 2.0))))
    return [nx1, ny1, nx1 + nw, ny1 + nh]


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
    target_ids = sorted(set(ABS_FIXES.keys()) | set(REL_FIXES.keys()))
    fixed_items = []
    for idx in target_ids:
        it = by_idx[idx]
        with Image.open(it["source_path"]) as im:
            rgba = im.convert("RGBA")
            w, h = rgba.size
            if idx in ABS_FIXES:
                box = compute_abs_box(w, h, *ABS_FIXES[idx])
            else:
                box = compute_rel_box(w, h, it["crop_box"], *REL_FIXES[idx])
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
    build_verify_sheets(fixed_items, "verify_r2")
    print(f"Polished {len(fixed_items)} items (abs={len(ABS_FIXES)}, rel={len(REL_FIXES)})!")


if __name__ == "__main__":
    main()
