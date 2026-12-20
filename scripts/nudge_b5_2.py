import json
from pathlib import Path
from PIL import Image, ImageDraw

r = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
c = r / "batch_500_config.json"
items = json.loads(c.read_text(encoding="utf-8"))
it = [x for x in items if x["index"] == 62][0]
b = [749, 470, 969, 745]
im = Image.open(it["source_path"]).convert("RGBA").crop(tuple(b)).resize((200, 250), Image.Resampling.LANCZOS)
p = r / "assets" / it["char_slug"] / it["avatar_file"]
im.save(p, "WEBP", quality=86, method=4)
it["crop_box"] = b
it["avatar_bytes"] = p.stat().st_size
c.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
ch = Image.new("RGBA", (200, 250), (220, 220, 220, 255))
ch.alpha_composite(im)
d = ImageDraw.Draw(ch)
d.line([(100, 0), (100, 14)], fill=(0, 255, 255, 255), width=2)
d.line([(100, 236), (100, 250)], fill=(0, 255, 255, 255), width=2)
ch.convert("RGB").save(r / "previews_batch" / "batch5" / "verify_62.png")
print("OK", b)
