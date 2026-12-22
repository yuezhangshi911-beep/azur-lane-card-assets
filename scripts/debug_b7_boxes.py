import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_700_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch7"

IDS = [
    # verify_r1_01
    2, 3, 4, 5, 6, 8, 11, 13, 15, 16, 18, 22, 23, 24, 25, 29, 37, 39, 42, 43, 44,
    48, 49, 50, 53, 54, 55, 56, 59, 60, 61, 62, 63, 64, 66, 67, 68, 71, 72, 73, 76,
    77, 78, 79, 83, 84, 86, 90, 92, 93, 96, 97, 98, 99, 100, 104, 105, 107, 108, 109,
    111, 112, 114, 116, 118, 119,
    # verify_r1_02
    120, 121, 122, 125, 131, 132, 134, 135, 137, 138, 140, 141, 142, 143, 144, 148,
    149, 150, 152, 154, 158, 159, 160, 161, 162, 168, 174, 175, 178, 182, 185, 189,
    190, 192, 193, 194, 199,
]


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
    cell_w, cell_h, pad, cols = 340, 340, 10, 6
    per_page = 24
    for p_idx in range(0, len(IDS), per_page):
        chunk = IDS[p_idx:p_idx + per_page]
        rows = (len(chunk) + cols - 1) // cols
        canvas = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + 24 + pad) + pad), (32, 34, 42))
        draw = ImageDraw.Draw(canvas)
        for i, idx in enumerate(chunk):
            it = by_idx[idx]
            r, c = divmod(i, cols)
            x0 = pad + c * (cell_w + pad)
            y0 = pad + r * (cell_h + 24 + pad)
            with Image.open(it["source_path"]) as im:
                rgba = im.convert("RGBA")
                w, h = rgba.size
                scale = min(cell_w / w, cell_h / h)
                tw, th = max(1, int(w * scale)), max(1, int(h * scale))
                thumb = rgba.resize((tw, th), Image.Resampling.BILINEAR)
                bg = Image.new("RGBA", (tw, th), (60, 64, 72, 255))
                bg.alpha_composite(thumb)
                ox = x0 + (cell_w - tw) // 2
                oy = y0 + (cell_h - th) // 2
                canvas.paste(bg.convert("RGB"), (ox, oy))
                bx1, by1, bx2, by2 = it["crop_box"]
                draw.rectangle([ox + int(bx1 * scale), oy + int(by1 * scale), ox + int(bx2 * scale), oy + int(by2 * scale)], outline=(255, 40, 40), width=3)
                draw.text((x0, y0 + cell_h + 2), f"#{idx} {it['zh_name']} ({w}x{h})", fill=(255, 255, 255), font=font)
        out = PREVIEW_DIR / f"debug_b7_{p_idx // per_page + 1:02d}.png"
        canvas.save(out, format="PNG")
        print(f"Saved {out}")


if __name__ == "__main__":
    main()
