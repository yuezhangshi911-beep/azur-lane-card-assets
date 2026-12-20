import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_500_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch5"

IDS = [6, 8, 19, 21, 32, 37, 41, 54, 57, 59, 62, 63, 68, 75, 76, 96, 123, 126, 161, 166, 168, 179, 188]


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    cell_w, cell_h, pad, cols = 380, 380, 12, 5
    rows = (len(IDS) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + 24 + pad) + pad), (32, 34, 42))
    draw = ImageDraw.Draw(canvas)
    for i, idx in enumerate(IDS):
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
            rx1 = ox + int(bx1 * scale)
            ry1 = oy + int(by1 * scale)
            rx2 = ox + int(bx2 * scale)
            ry2 = oy + int(by2 * scale)
            draw.rectangle([rx1, ry1, rx2, ry2], outline=(255, 40, 40), width=3)
            draw.text((x0, y0 + cell_h + 2), f"#{idx} {it['zh_name']} ({w}x{h}) box={[bx1,by1,bx2,by2]}", fill=(255, 255, 255), font=font)
    out = PREVIEW_DIR / "debug_boxes.png"
    canvas.save(out, format="PNG")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
