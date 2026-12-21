import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_600_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch6"

REL_FIXES = {
    2: (-0.35, -0.10, 1.0),
    3: (0.35, 0.0, 1.0),
    4: (-0.18, -0.22, 1.0),
    6: (-0.18, 0.0, 1.0),
    7: (-0.16, 0.0, 1.0),
    8: (-0.20, -0.22, 1.0),
    9: (0.10, 0.0, 1.0),
    10: (0.18, 0.0, 1.0),
    11: (-0.08, 0.0, 1.0),
    12: (-0.16, 0.0, 1.0),
    16: (-0.22, -0.05, 1.0),
    17: (0.0, -0.38, 1.0),
    18: (0.10, 0.0, 1.0),
    21: (-0.16, 0.0, 1.0),
    24: (0.26, 0.0, 1.0),
    30: (0.28, -0.05, 1.0),
    31: (0.14, 0.0, 1.0),
    33: (0.18, 0.0, 1.0),
    35: (-0.10, -0.35, 1.0),
    41: (-0.14, 0.0, 1.0),
    42: (0.18, 0.0, 1.0),
    43: (0.0, -0.45, 1.0),
    45: (-0.25, -0.08, 1.0),
    46: (0.18, 0.0, 1.0),
    47: (0.16, 0.0, 1.0),
    53: (0.12, -0.08, 1.0),
    55: (0.28, 0.0, 1.0),
    57: (-0.08, 0.0, 1.0),
    59: (0.0, -0.42, 1.0),
    62: (-0.45, -0.20, 1.0),
    63: (0.0, -0.38, 1.0),
    66: (-0.12, -0.10, 1.0),
    73: (0.25, -0.08, 1.0),
    74: (0.18, 0.0, 1.0),
    78: (0.0, -0.48, 1.0),
    84: (0.0, -0.42, 1.0),
    85: (0.10, -0.38, 1.0),
    90: (-0.16, -0.05, 1.0),
    93: (-0.16, 0.0, 1.0),
    96: (-0.08, 0.08, 1.0),
    99: (0.14, 0.0, 1.0),
    102: (0.0, -0.42, 1.0),
    103: (-0.18, -0.05, 1.0),
    105: (0.0, -0.42, 1.0),
    108: (-0.12, -0.22, 1.0),
    112: (0.28, 0.0, 1.0),
    115: (0.0, -0.35, 1.0),
    116: (0.0, -0.40, 1.0),
    119: (0.24, 0.0, 1.0),
    120: (-0.16, -0.08, 1.0),
    121: (0.25, 0.05, 1.0),
    122: (0.12, 0.0, 1.0),
    125: (0.12, -0.25, 1.0),
    126: (0.0, -0.45, 1.0),
    128: (-0.18, -0.10, 1.0),
    129: (0.0, -0.38, 1.0),
    130: (-0.14, 0.0, 1.0),
    131: (0.28, 0.0, 1.0),
    132: (-0.22, -0.10, 1.0),
    133: (0.18, 0.0, 1.0),
    136: (-0.35, -0.18, 1.0),
    137: (0.25, 0.25, 1.0),
    138: (0.10, 0.0, 1.0),
    142: (0.35, -0.18, 1.0),
    143: (-0.24, 0.0, 1.0),
    144: (-0.25, -0.10, 1.0),
    146: (-0.24, 0.0, 1.0),
    147: (0.35, -0.12, 1.0),
    148: (0.35, -0.12, 1.0),
    149: (0.0, -0.42, 1.0),
    152: (0.0, -0.40, 1.0),
    154: (0.0, -0.42, 1.0),
    157: (0.28, 0.0, 1.0),
    159: (0.30, 0.0, 1.0),
    161: (0.22, -0.18, 1.0),
    162: (0.0, -0.40, 1.0),
    165: (0.15, -0.25, 1.0),
    171: (-0.14, -0.05, 1.0),
    175: (0.16, 0.0, 1.0),
    178: (0.35, -0.10, 1.0),
    185: (0.25, -0.08, 1.0),
    186: (-0.25, -0.18, 1.0),
    187: (0.26, -0.15, 1.0),
    194: (0.24, 0.0, 1.0),
    196: (0.18, 0.0, 1.0),
    197: (0.18, 0.0, 1.0),
    198: (0.24, 0.08, 1.0),
}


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


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    fixed = []
    for idx, params in sorted(REL_FIXES.items()):
        it = by_idx[idx]
        with Image.open(it["source_path"]) as im:
            rgba = im.convert("RGBA")
            w, h = rgba.size
            box = compute_rel_box(w, h, it["crop_box"], *params)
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
    out = PREVIEW_DIR / "verify_r2.png"
    canvas.convert("RGB").save(out, format="PNG")
    print(f"Saved {out} ({len(fixed)} polished)")


if __name__ == "__main__":
    main()
