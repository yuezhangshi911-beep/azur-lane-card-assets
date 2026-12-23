import json
import re
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
ASSETS = ROOT / "assets"
m = json.loads((ROOT / "assets_manifest.json").read_text("utf-8"))

in_m = set()
base_count = 0
skin_count = 0
for slug, d in m["characters"].items():
    if d["base"]:
        base_count += 1
        in_m.add((slug, d["base"]["avatar"]["file"]))
        in_m.add((slug, d["base"]["portrait"]["file"]))
    for s in d["skins"]:
        skin_count += 1
        in_m.add((slug, s["avatar"]["file"]))
        in_m.add((slug, s["portrait"]["file"]))

disk = set()
ascii_left = []
for p in ASSETS.rglob("*.webp"):
    disk.add((p.parent.name, p.name))
    stem = p.name.replace("_avatar.webp", "").replace("_portrait.webp", "")
    # Check if filename is still old English slug style (avatar/portrait/skin_*)
    if p.name in ("avatar.webp", "portrait.webp") or p.name.startswith("skin_"):
        ascii_left.append((p.parent.name, p.name))

print(f"Manifest chars={m['total_characters']}, items={m['total_items']} (base={base_count}, skins={skin_count})")
print(f"Disk files={len(disk)}, Manifest files={len(in_m)}")
print(f"ORPHAN ON DISK ({len(disk - in_m)}): {sorted(disk - in_m)}")
print(f"MISSING ON DISK ({len(in_m - disk)}): {sorted(in_m - disk)}")
print(f"OLD-STYLE FILENAMES LEFT ({len(ascii_left)}): {sorted(ascii_left)[:20]}")
print(f"TEMP FILES LEFT: {len(list(ASSETS.rglob('__tmp_*')))}")
