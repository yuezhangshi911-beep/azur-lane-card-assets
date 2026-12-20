import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_500_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch5"

FINAL26 = {
    2: (0.52, 0.08, 0.24),
    6: (0.50, 0.21, 0.16),
    8: (0.56, 0.24, 0.16),
    19: (0.44, 0.11, 0.18),
    21: (0.34, 0.05, 0.22),
    32: (0.32, 0.36, 0.12),
    37: (0.48, 0.39, 0.14),
    41: (0.55, 0.27, 0.14),
    54: (0.35, 0.12, 0.18),
    57: (0.79, 0.06, 0.20),
    59: (0.48, 0.25, 0.15),
    62: (0.39, 0.24, 0.15),
    63: (0.58, 0.36, 0.15),
    68: (0.48, 0.24, 0.18),
    75: (0.49, 0.22, 0.16),
    76: (0.51, 0.16, 0.20),
    96: (0.35, 0.13, 0.16),
    123: (0.54, 0.11, 0.20),
    126: (0.51, 0.14, 0.18),
    161: (0.33, 0.10, 0.16),
    164: (0.35, 0.36, 0.15),
    166: (0.42, 0.08, 0.22),
    168: (0.41, 0.33, 0.16),
    179: (0.47, 0.05, 0.20),
    187: (0.32, 0.12, 0.24),
    188: (0.46, 0.15, 0.20),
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


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    fixed = []
    for idx, params in sorted(FINAL26.items()):
        it = by_idx[idx]
        with Image.open(it["source_path"]) as im:
            rgba = im.convert("RGBA")
            w, h = rgba.size
            box = compute_abs_box(w, h, *params)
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
    cols = 7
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
    out = PREVIEW_DIR / "verify_final26.png"
    canvas.convert("RGB").save(out, format="PNG")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
