import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_500_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch5"

ABS_FIXES = {
    2: (0.62, 0.08, 0.24),
    6: (0.48, 0.19, 0.20),
    8: (0.58, 0.24, 0.20),
    20: (0.51, 0.25, 0.22),
    32: (0.27, 0.36, 0.16),
    37: (0.49, 0.56, 0.18),
    49: (0.49, 0.14, 0.18),
    57: (0.74, 0.08, 0.26),
    63: (0.62, 0.38, 0.18),
    68: (0.47, 0.24, 0.20),
    72: (0.47, 0.28, 0.20),
    75: (0.47, 0.26, 0.20),
    76: (0.51, 0.12, 0.22),
    90: (0.49, 0.18, 0.18),
    96: (0.34, 0.14, 0.20),
    101: (0.56, 0.18, 0.20),
    123: (0.46, 0.08, 0.22),
    168: (0.35, 0.22, 0.18),
    187: (0.22, 0.16, 0.26),
    188: (0.39, 0.20, 0.22),
}

REL_FIXES = {
    1: (0.38, 0.0, 1.0),
    5: (0.22, 0.0, 1.0),
    10: (-0.16, 0.0, 1.0),
    12: (0.16, 0.0, 1.0),
    19: (-0.35, 0.0, 1.0),
    21: (0.22, 0.0, 1.0),
    22: (-0.18, 0.0, 1.0),
    29: (0.22, 0.0, 1.0),
    36: (-0.22, 0.0, 1.0),
    41: (0.12, 0.0, 1.0),
    53: (0.18, 0.0, 1.0),
    54: (-0.18, 0.0, 1.0),
    55: (-0.12, 0.0, 0.80),
    59: (-0.22, -0.05, 1.0),
    62: (-0.10, -0.22, 1.0),
    69: (0.14, 0.14, 1.0),
    85: (-0.15, 0.12, 1.0),
    98: (0.06, -0.10, 1.0),
    103: (0.10, 0.0, 1.0),
    104: (0.12, 0.0, 1.0),
    105: (0.18, 0.0, 1.0),
    118: (0.28, 0.0, 1.0),
    122: (-0.22, 0.0, 1.0),
    125: (0.28, 0.0, 1.0),
    126: (-0.14, -0.10, 1.0),
    133: (-0.18, 0.0, 1.0),
    135: (0.0, 0.32, 1.0),
    136: (0.28, 0.0, 1.0),
    141: (0.26, 0.0, 1.0),
    142: (-0.22, 0.0, 1.0),
    144: (0.14, 0.0, 1.0),
    145: (0.0, 0.20, 1.0),
    147: (0.16, 0.0, 1.0),
    158: (-0.12, 0.0, 1.0),
    161: (-0.30, -0.05, 1.0),
    164: (0.28, 0.0, 1.0),
    166: (0.18, 0.0, 1.0),
    167: (0.14, 0.0, 1.0),
    172: (0.22, 0.0, 1.0),
    179: (0.18, 0.0, 1.0),
    184: (-0.22, 0.0, 1.0),
    186: (-0.22, 0.0, 1.0),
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


def build_verify_sheet(items: list[dict], out_path: Path):
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
    cdraw = ImageDraw.Draw(checker)
    for cy in range(0, 250, 16):
        for cx in range(0, 200, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                cdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))

    cols = 8
    rows = (len(items) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * 214 + 10, rows * 280 + 10), (32, 34, 42, 255))
    draw = ImageDraw.Draw(canvas)
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x0, y0 = 10 + c * 214, 10 + r * 280
        with Image.open(ASSETS_DIR / it["char_slug"] / it["avatar_file"]) as av:
            tile = checker.copy()
            tile.alpha_composite(av.convert("RGBA"))
            canvas.alpha_composite(tile, (x0, y0))
        draw.line([(x0 + 100, y0), (x0 + 100, y0 + 14)], fill=(0, 255, 255, 255), width=2)
        draw.line([(x0 + 100, y0 + 236), (x0 + 100, y0 + 250)], fill=(0, 255, 255, 255), width=2)
        draw.text((x0, y0 + 252), f"#{it['index']} {it['zh_name']}", fill=(255, 255, 255, 255), font=font)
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
    build_verify_sheet(fixed_items, PREVIEW_DIR / "verify_r3.png")
    print(f"Polished {len(fixed_items)} items (abs={len(ABS_FIXES)}, rel={len(REL_FIXES)})!")


if __name__ == "__main__":
    main()
