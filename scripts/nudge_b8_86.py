import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFG = ROOT / "batch_800_config.json"
items = json.loads(CFG.read_text(encoding="utf-8"))
it = [x for x in items if x["index"] == 86][0]
x1, y1, x2, y2 = it["crop_box"]
b = [x1, max(0, y1 - 110), x2, max(0, y1 - 110) + (y2 - y1)]
im = Image.open(it["source_path"]).convert("RGBA").crop(tuple(b)).resize((200, 250), Image.Resampling.LANCZOS)
p = ROOT / "assets" / it["char_slug"] / it["avatar_file"]
im.save(p, "WEBP", quality=86, method=4)
it["crop_box"] = b
it["avatar_bytes"] = p.stat().st_size
CFG.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
ch = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
ch.alpha_composite(im)
d = ImageDraw.Draw(ch)
d.line([(100, 0), (100, 14)], fill=(0, 255, 255, 255), width=2)
d.line([(100, 236), (100, 250)], fill=(0, 255, 255, 255), width=2)
ch.convert("RGB").save(ROOT / "previews_batch" / "batch8" / "verify_b8_86.png")
print("OK", b)
