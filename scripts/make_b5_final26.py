import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_500_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch5"

IDS = [2, 6, 8, 19, 21, 32, 37, 41, 54, 57, 59, 62, 63, 68, 75, 76, 96, 123, 126, 161, 164, 166, 168, 179, 187, 188]


def main():
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    by_idx = {it["index"]: it for it in items}
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
    small_font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
    cell_w, cell_h, pad, cols = 380, 380, 12, 5
    rows = (len(IDS) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + 26 + pad) + pad), (32, 34, 42))
    draw = ImageDraw.Draw(canvas)
    for i, idx in enumerate(IDS):
        it = by_idx[idx]
        r, c = divmod(i, cols)
        x0 = pad + c * (cell_w + pad)
        y0 = pad + r * (cell_h + 26 + pad)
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
            for step in range(1, 10):
                col_line = (0, 255, 255) if step == 5 else (200, 200, 100)
                gx = ox + int(tw * step / 10)
                gy = oy + int(th * step / 10)
                draw.line([(gx, oy), (gx, oy + th)], fill=col_line, width=1)
                draw.line([(ox, gy), (ox + tw, gy)], fill=col_line, width=1)
                if step in (2, 3, 4, 5, 6, 7, 8):
                    draw.text((gx - 4, oy + 2), str(step), fill=(255, 255, 0), font=small_font)
                    draw.text((ox + 2, gy - 6), str(step), fill=(255, 255, 0), font=small_font)
            draw.rectangle([ox, oy, ox + tw, oy + th], outline=(220, 220, 220), width=1)
        draw.text((x0, y0 + cell_h + 2), f"#{idx} {it['zh_name']} ({w}x{h})", fill=(255, 255, 255), font=font)
    out = PREVIEW_DIR / "grid_b5_final26.png"
    canvas.save(out, format="PNG")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
