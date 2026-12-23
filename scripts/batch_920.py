import csv
import json
import os
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

INPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线训练集")
OUTPUT_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS_DIR = OUTPUT_ROOT / "assets"
BATCH_CFG_PATH = OUTPUT_ROOT / "batch_920_config.json"
PREVIEW_DIR = OUTPUT_ROOT / "previews_batch" / "batch9"
URL_PREFIX = "https://fastly.jsdelivr.net/gh/yuezhangshi911-beep/azur-lane-card-assets@main/assets"

JUNK_PAT = re.compile(
    r"(collaboration_|final_battle|chapter_.*banner|milestones|_banner|banner_en|_poster|highspeed[_ ]etoile|7th_anniversary|national_day|cordial_cornflower|monarch30|fanbook|sketchbook|secret\.png|secret\.jpg)",
    re.I,
)
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def to_folder_slug(folder_name: str) -> str:
    s = folder_name.replace("µ", "mu").replace("μ", "mu")
    repl = {
        "é": "e", "è": "e", "ê": "e", "ë": "e",
        "á": "a", "à": "a", "ä": "a", "ö": "o", "ü": "u",
        "ß": "ss", "ō": "o", "ū": "u", "ã": "a",
        "ð": "d", "þ": "th", "í": "i", "ó": "o", "ú": "u",
        "ñ": "n", "ç": "c",
    }
    for k, v in repl.items():
        s = s.replace(k, v).replace(k.upper(), v)
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def to_skin_slug(filename: str, folder_name: str) -> tuple[str, str, bool]:
    stem = Path(filename).stem
    prefix = folder_name.replace(" ", "_")
    stem_nobg = re.sub(r"WithoutBG$", "", stem, flags=re.IGNORECASE)
    if stem_nobg.lower() == prefix.lower():
        return "avatar.webp", "portrait.webp", True
    rest = stem_nobg
    if rest.lower().startswith(prefix.lower()):
        rest = rest[len(prefix):]
    rest = rest.lstrip("_")
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", rest)
    s2 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1)
    slug = re.sub(r"[^a-z0-9]+", "_", s2.lower()).strip("_")
    if not slug:
        return "avatar.webp", "portrait.webp", True
    return f"skin_{slug}_avatar.webp", f"skin_{slug}_portrait.webp", False


def analyze_transparency(im: Image.Image) -> bool:
    im_rgba = im.convert("RGBA") if im.mode != "RGBA" else im
    hist = im_rgba.getchannel("A").histogram()
    total = im_rgba.width * im_rgba.height
    return (sum(hist[:128]) / max(total, 1)) > 0.05


def estimate_head_crop(im: Image.Image, has_alpha_bg: bool) -> list[int]:
    w, h = im.size
    target_ratio = 0.8
    if has_alpha_bg:
        rgba = im.convert("RGBA")
        scale = min(1.0, 240.0 / max(w, h))
        sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
        alpha_small = rgba.getchannel("A").resize((sw, sh), Image.Resampling.BILINEAR)
        px = alpha_small.load()
        ys = [y for y in range(sh) if any(px[x, y] > 30 for x in range(sw))]
        if ys:
            top_y, bot_y = ys[0], ys[-1]
            char_h = max(1, bot_y - top_y)
            y_a = min(sh - 1, top_y + int(char_h * 0.18))
            y_b = min(sh, top_y + max(int(char_h * 0.55), 8))
            col_scores = [sum(1 for y in range(y_a, y_b) if px[x, y] > 40) for x in range(sw)]
            win_w = max(4, int(sw * 0.16))
            best_x, best_sum = sw // 2, -1
            for x in range(0, max(1, sw - win_w + 1)):
                cur = sum(col_scores[x:x + win_w])
                if cur > best_sum:
                    best_sum = cur
                    best_x = x + win_w // 2
            cx = best_x / scale
            strip_x1 = max(0, best_x - max(2, win_w // 3))
            strip_x2 = min(sw, best_x + max(2, win_w // 3) + 1)
            strip_w = max(1, strip_x2 - strip_x1)
            head_top = top_y
            for y in range(top_y, min(sh, top_y + int(char_h * 0.45))):
                if sum(1 for x in range(strip_x1, strip_x2) if px[x, y] > 40) >= max(2, int(strip_w * 0.35)):
                    head_top = y
                    break
            head_top_orig = head_top / scale
            char_h_orig = char_h / scale
            crop_h = max(250, min(h, int(char_h_orig * (0.34 if w > h * 1.15 else 0.28))))
            crop_w = int(crop_h * target_ratio)
            if crop_w > w:
                crop_w = w
                crop_h = int(crop_w / target_ratio)
            y1 = int(max(0, head_top_orig - crop_h * 0.08))
            if y1 + crop_h > h:
                y1 = max(0, h - crop_h)
            x1 = max(0, min(w - crop_w, int(cx - crop_w / 2)))
            return [int(x1), int(y1), int(x1 + crop_w), int(y1 + crop_h)]

    if w > h:
        crop_h = int(h * 0.46)
        crop_w = int(crop_h * target_ratio)
    else:
        crop_w = int(w * 0.48)
        crop_h = int(crop_w / target_ratio)
        if crop_h > h:
            crop_h = int(h * 0.46)
            crop_w = int(crop_h * target_ratio)
    x1 = max(0, int((w - crop_w) / 2))
    y1 = max(0, int(h * 0.05))
    return [x1, y1, min(w, x1 + crop_w), min(h, y1 + crop_h)]


def process_one(task: dict) -> dict:
    src_path = Path(task["source_path"])
    out_dir = ASSETS_DIR / task["char_slug"]
    out_dir.mkdir(parents=True, exist_ok=True)
    av_path = out_dir / task["avatar_file"]
    pt_path = out_dir / task["portrait_file"]

    with Image.open(src_path) as im:
        orig_w, orig_h = im.size
        orig_bytes = src_path.stat().st_size
        has_alpha_bg = analyze_transparency(im)
        crop_box = estimate_head_crop(im, has_alpha_bg)
        rgba = im.convert("RGBA")

        av = rgba.crop(tuple(crop_box)).resize((200, 250), Image.Resampling.LANCZOS)
        av_q = 86
        for q in [86, 78, 70, 60]:
            av.save(av_path, format="WEBP", quality=q, method=4)
            av_q = q
            if av_path.stat().st_size <= 50 * 1024:
                break
        av_bytes = av_path.stat().st_size

        if max(orig_w, orig_h) > 1600:
            scale = 1600.0 / max(orig_w, orig_h)
            pw, ph = int(round(orig_w * scale)), int(round(orig_h * scale))
            pt = rgba.resize((pw, ph), Image.Resampling.LANCZOS)
        else:
            pw, ph = orig_w, orig_h
            pt = rgba

        pt_q = 86
        for q in [86, 78, 70, 62, 54]:
            pt.save(pt_path, format="WEBP", quality=q, method=4)
            pt_q = q
            if pt_path.stat().st_size <= 350 * 1024:
                break
        pt_bytes = pt_path.stat().st_size

    task.update({
        "orig_size": [orig_w, orig_h],
        "orig_bytes": orig_bytes,
        "has_transparent_bg": has_alpha_bg,
        "is_without_bg_file": "withoutbg" in task["source_file"].lower(),
        "crop_box": crop_box,
        "avatar_bytes": av_bytes,
        "avatar_q": av_q,
        "portrait_size": [pw, ph],
        "portrait_bytes": pt_bytes,
        "portrait_q": pt_q,
        "avatar_url": f"{URL_PREFIX}/{task['char_slug']}/{task['avatar_file']}",
        "portrait_url": f"{URL_PREFIX}/{task['char_slug']}/{task['portrait_file']}",
    })
    return task


def build_audit_previews(results: list[dict]):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    checker = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
    cdraw = ImageDraw.Draw(checker)
    for cy in range(0, 250, 16):
        for cx in range(0, 200, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                cdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=(185, 185, 185, 255))

    per_page = 96
    cols = 8
    for p_idx in range(0, len(results), per_page):
        chunk = results[p_idx:p_idx + per_page]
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
        canvas.convert("RGB").save(PREVIEW_DIR / f"audit_{p_idx // per_page + 1:02d}.png", format="PNG")


def main():
    done_folders = set()
    done_slugs = set()
    for cfg in [
        "crop_config.json", "batch_100_config.json", "batch_200_config.json",
        "batch_300_config.json", "batch_400_config.json", "batch_500_config.json",
        "batch_600_config.json", "batch_700_config.json", "batch_800_config.json",
    ]:
        with open(OUTPUT_ROOT / cfg, "r", encoding="utf-8") as f:
            for it in json.load(f):
                done_folders.add(it["source_folder"])
                done_slugs.add(it["char_slug"])

    with open(INPUT_ROOT / "_index_zh.csv", "r", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["文件夹"] not in done_folders]

    selected = sorted(rows, key=lambda x: (-int(x["立绘数"]), x["阵营"], x["中文名"]))

    tasks = []
    idx = 1
    junk_skipped = []
    for r in selected:
        folder = r["文件夹"]
        slug = to_folder_slug(folder)
        if slug in done_slugs:
            raise ValueError(f"Slug collision: {slug} from {folder}")
        done_slugs.add(slug)
        fpath = INPUT_ROOT / folder
        seen = set()
        for fn in sorted(os.listdir(fpath)):
            p = fpath / fn
            if not p.is_file() or p.suffix.lower() not in IMG_EXTS:
                continue
            if JUNK_PAT.search(fn):
                junk_skipped.append((r["中文名"], folder, fn))
                continue
            av_fn, pt_fn, is_base = to_skin_slug(fn, folder)
            if av_fn in seen:
                ext = Path(fn).suffix.lower().lstrip(".")
                av_fn = av_fn.replace("_avatar.webp", f"_{ext}_avatar.webp")
                pt_fn = pt_fn.replace("_portrait.webp", f"_{ext}_portrait.webp")
            seen.add(av_fn)
            tasks.append({
                "index": idx,
                "zh_name": r["中文名"],
                "char_slug": slug,
                "source_folder": folder,
                "source_file": fn,
                "source_path": str(p),
                "is_base": is_base,
                "avatar_file": av_fn,
                "portrait_file": pt_fn,
            })
            idx += 1

    print(f"Batch 9 (FINAL): {len(selected)} ships, {len(tasks)} images (skipped junk: {len(junk_skipped)})")
    if junk_skipped:
        print("Skipped junk:", junk_skipped)

    results_map = {}
    with ProcessPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(process_one, t) for t in tasks]
        done_cnt = 0
        for fut in as_completed(futs):
            res = fut.result()
            results_map[res["index"]] = res
            done_cnt += 1
            if done_cnt % 100 == 0 or done_cnt == len(tasks):
                print(f"Progress: {done_cnt}/{len(tasks)}")

    results = [results_map[i] for i in range(1, len(tasks) + 1)]
    with open(BATCH_CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    build_audit_previews(results)
    orig_mb = sum(x["orig_bytes"] for x in results) / (1024 * 1024)
    av_mb = sum(x["avatar_bytes"] for x in results) / (1024 * 1024)
    pt_mb = sum(x["portrait_bytes"] for x in results) / (1024 * 1024)
    print(f"Stats: orig={orig_mb:.2f}MB, av={av_mb:.2f}MB, pt={pt_mb:.2f}MB")
    print("Batch 9 (FINAL) complete! Audit sheets saved to", PREVIEW_DIR)


if __name__ == "__main__":
    main()
