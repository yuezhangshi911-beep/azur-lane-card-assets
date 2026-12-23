import json
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
CFGS = [
    ROOT / "crop_config.json",
    ROOT / "batch_100_config.json",
    ROOT / "batch_200_config.json",
    ROOT / "batch_300_config.json",
    ROOT / "batch_400_config.json",
    ROOT / "batch_500_config.json",
    ROOT / "batch_600_config.json",
    ROOT / "batch_700_config.json",
    ROOT / "batch_800_config.json",
    ROOT / "batch_920_config.json",
]
MANIFEST_PATH = ROOT / "assets_manifest.json"
SNIPPET_PATH = ROOT / "new_characters_snippet.txt"
URL_PREFIX = "https://fastly.jsdelivr.net/gh/yuezhangshi911-beep/azur-lane-card-assets@main/assets"

all_items = []
for cp in CFGS:
    for it in json.loads(cp.read_text(encoding="utf-8")):
        if (ROOT / "assets" / it["char_slug"] / it["avatar_file"]).exists() and (ROOT / "assets" / it["char_slug"] / it["portrait_file"]).exists():
            all_items.append(it)

b9_items = json.loads((ROOT / "batch_920_config.json").read_text(encoding="utf-8"))

manifest = {
    "url_template": f"{URL_PREFIX}/<char_slug>/<filename>",
    "total_characters": 0,
    "total_items": len(all_items),
    "characters": {},
}
for it in all_items:
    slug = it["char_slug"]
    if slug not in manifest["characters"]:
        manifest["characters"][slug] = {"zh_name": it["zh_name"], "folder": slug, "base": None, "skins": []}
    entry = {
        "source_file": it["source_file"],
        "has_transparent_bg": it["has_transparent_bg"],
        "is_without_bg_file": it["is_without_bg_file"],
        "orig_size": it["orig_size"],
        "orig_kb": round(it["orig_bytes"] / 1024, 1),
        "avatar": {"file": it["avatar_file"], "size": [200, 250], "kb": round(it["avatar_bytes"] / 1024, 1), "url": it["avatar_url"]},
        "portrait": {"file": it["portrait_file"], "size": it["portrait_size"], "kb": round(it["portrait_bytes"] / 1024, 1), "url": it["portrait_url"]},
    }
    if it["is_base"]:
        manifest["characters"][slug]["base"] = entry
    else:
        manifest["characters"][slug]["skins"].append(entry)

manifest["total_characters"] = len(manifest["characters"])
MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

lines = [
    "// GitHub: yuezhangshi911-beep / azur-lane-card-assets",
    f"// Total: {manifest['total_characters']} characters, {manifest['total_items']} sets",
    "",
]
for slug, cdata in manifest["characters"].items():
    lines.append(f"/* === {cdata['zh_name']} ({slug}) === */")
    if cdata["base"]:
        lines.append(f"base_avatar:   \"{cdata['base']['avatar']['url']}\"")
        lines.append(f"base_portrait: \"{cdata['base']['portrait']['url']}\"")
    for sk in cdata["skins"]:
        sk_key = sk["avatar"]["file"].replace("_avatar.webp", "")
        lines.append(f"{sk_key}_avatar:   \"{sk['avatar']['url']}\"")
        lines.append(f"{sk_key}_portrait: \"{sk['portrait']['url']}\"")
    lines.append("")
SNIPPET_PATH.write_text("\n".join(lines), encoding="utf-8")

b_av = [x["avatar_bytes"] / 1024 for x in b9_items]
b_pt = [x["portrait_bytes"] / 1024 for x in b9_items]
b_orig = [x["orig_bytes"] / 1024 for x in b9_items]
disk_av = len(list((ROOT / "assets").rglob("*avatar.webp")))
disk_pt = len(list((ROOT / "assets").rglob("*portrait.webp")))
print(f"Batch 9 (FINAL): {len(b9_items)} sets -> {len(b9_items)*2} WebPs")
print(f"  Orig total: {sum(b_orig)/1024:.2f} MB")
print(f"  Avatar KB: min={min(b_av):.1f}, max={max(b_av):.1f}, avg={sum(b_av)/len(b_av):.1f}, sum={sum(b_av)/1024:.2f} MB")
print(f"  Portrait KB: min={min(b_pt):.1f}, max={max(b_pt):.1f}, avg={sum(b_pt)/len(b_pt):.1f}, sum={sum(b_pt)/1024:.2f} MB")
print(f"Merged manifest: {manifest['total_characters']} chars, {manifest['total_items']} sets ({manifest['total_items']*2} WebPs)")
print(f"Disk counts: avatars={disk_av}, portraits={disk_pt}")
