import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_600_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch6"

OK_INDICES = {
    1, 5, 14, 20, 23, 26, 28, 32, 34, 39, 44, 48, 51, 52, 54, 58, 64, 67, 69, 70, 71, 75, 76, 77, 86, 94,
    97, 98, 100, 104, 106, 109, 110, 111, 127, 139, 155, 156, 164, 166, 167, 168, 173, 174, 176, 180, 181, 182, 183, 189, 190,
    193,
}


def main():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    items = json.loads(BATCH_CFG_PATH.read_text(encoding="utf-8"))
    target_indices = [it["index"] for it in items if it["index"] not in OK_INDICES]
    by_idx = {it["index"]: it for it in items}
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
    small_font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 10)

    cell_w, cell_h = 320, 320
    pad = 12
    cols = 5
    per_page = 20

    print(f"Generating grids for {len(target_indices)} items...")
    for p_idx in range(0, len(target_indices), per_page):
        chunk = target_indices[p_idx:p_idx + per_page]
        rows = (len(chunk) + cols - 1) // cols
        canvas = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + 26 + pad) + pad), (32, 34, 42))
        draw = ImageDraw.Draw(canvas)
        for i, idx in enumerate(chunk):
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
                    col_line = (0, 255, 255) if step == 5 else (180, 180, 100)
                    gx = ox + int(tw * step / 10)
                    gy = oy + int(th * step / 10)
                    draw.line([(gx, oy), (gx, oy + th)], fill=col_line, width=1)
                    draw.line([(ox, gy), (ox + tw, gy)], fill=col_line, width=1)
                    if step in (2, 4, 5, 6, 8):
                        draw.text((gx - 4, oy + 1), str(step), fill=(255, 255, 0), font=small_font)
                        draw.text((ox + 2, gy - 6), str(step), fill=(255, 255, 0), font=small_font)
                draw.rectangle([ox, oy, ox + tw, oy + th], outline=(200, 200, 200), width=1)
            draw.text((x0, y0 + cell_h + 2), f"#{idx} {it['zh_name']} ({w}x{h})", fill=(255, 255, 255), font=font)
        out_path = PREVIEW_DIR / f"grid_b6_{p_idx // per_page + 1:02d}.png"
        canvas.save(out_path, format="PNG")
        print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
