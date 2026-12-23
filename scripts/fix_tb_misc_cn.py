import json
import urllib.parse
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
TB = ROOT / "assets" / "tb"
MANIFEST = ROOT / "assets_manifest.json"
SNIPPET = ROOT / "new_characters_snippet.txt"
URL_PREFIX = "https://fastly.jsdelivr.net/gh/yuezhangshi911-beep/azur-lane-card-assets@main/assets"

cn_stem = "数据集：无数的我"
new_av = f"{cn_stem}_avatar.webp"
new_pt = f"{cn_stem}_portrait.webp"

old_av_p = TB / "skin_misc_avatar.webp"
old_pt_p = TB / "skin_misc_portrait.webp"
if old_av_p.exists():
    old_av_p.rename(TB / new_av)
if old_pt_p.exists():
    old_pt_p.rename(TB / new_pt)

m = json.loads(MANIFEST.read_text(encoding="utf-8"))
tb_skins = m["characters"]["tb"]["skins"]
if not any(s["avatar"]["file"] == new_av for s in tb_skins):
    tb_skins.append({
        "source_file": "TBMiscWithoutBG.png",
        "display_name_cn": cn_stem,
        "has_transparent_bg": True,
        "is_without_bg_file": True,
        "orig_size": [2048, 1461],
        "orig_kb": 0.0,
        "avatar": {
            "file": new_av,
            "size": [200, 250],
            "kb": round((TB / new_av).stat().st_size / 1024, 1),
            "url": f"{URL_PREFIX}/tb/{urllib.parse.quote(new_av)}",
        },
        "portrait": {
            "file": new_pt,
            "size": [1600, 1141],
            "kb": round((TB / new_pt).stat().st_size / 1024, 1),
            "url": f"{URL_PREFIX}/tb/{urllib.parse.quote(new_pt)}",
        },
    })
    m["total_items"] = sum((1 if d["base"] else 0) + len(d["skins"]) for d in m["characters"].values())
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")

# Regenerate snippet
lines = [
    "// GitHub: yuezhangshi911-beep / azur-lane-card-assets",
    f"// Total: {m['total_characters']} characters, {m['total_items']} sets (CN filenames)",
    "",
]
for slug, cdata in m["characters"].items():
    lines.append(f"/* === {cdata['zh_name']} ({slug}) === */")
    if cdata["base"]:
        lines.append(f"base_avatar:   \"{cdata['base']['avatar']['url']}\"")
        lines.append(f"base_portrait: \"{cdata['base']['portrait']['url']}\"")
    for sk in cdata["skins"]:
        sk_key = sk["avatar"]["file"].replace("_avatar.webp", "")
        lines.append(f"{sk_key}_avatar:   \"{sk['avatar']['url']}\"")
        lines.append(f"{sk_key}_portrait: \"{sk['portrait']['url']}\"")
    lines.append("")
SNIPPET.write_text("\n".join(lines), encoding="utf-8")
print(f"DONE! TB misc renamed to {new_av} / {new_pt}. Manifest total_items={m['total_items']}")
