import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
TRAIN_ROOT = Path(r"G:\Kua Ke\碧蓝航线训练集")
CFGS = [
    "crop_config.json", "batch_100_config.json", "batch_200_config.json",
    "batch_300_config.json", "batch_400_config.json", "batch_500_config.json",
    "batch_600_config.json", "batch_700_config.json", "batch_800_config.json",
    "batch_920_config.json",
]

WIN_BAD = {
    "\\": "＼",
    "/": "／",
    ":": "：",
    "*": "＊",
    "?": "？",
    '"': "”",
    "<": "＜",
    ">": "＞",
    "|": "｜",
}


def sanitize_cn(name: str) -> str:
    s = name.strip()
    for k, v in WIN_BAD.items():
        s = s.replace(k, v)
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    return s


def main():
    # Load trilingual CSV indexed by (folder, wiki_file) and (folder, old_file)
    tri_by_wiki = {}
    tri_by_local = {}
    tri_by_folder_lower = {}
    with (TRAIN_ROOT / "_skins_trilingual.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            folder = row["文件夹"].strip()
            wiki_f = row["Wiki原文件名"].strip()
            local_f = row["本地文件名"].strip()
            tri_by_wiki[(folder, wiki_f)] = row
            tri_by_local[(folder, local_f)] = row
            tri_by_folder_lower[(folder.lower(), wiki_f.lower())] = row

    # Also load _rename_map.csv for extra fallback
    rm_by_old = {}
    with (TRAIN_ROOT / "_rename_map.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rm_by_old[(row["folder"].strip(), row["wiki_file"].strip())] = row
            rm_by_old[(row["folder"].strip(), row["old_file"].strip())] = row

    all_items = []
    for cp in CFGS:
        for it in json.loads((ROOT / cp).read_text(encoding="utf-8")):
            if (ROOT / "assets" / it["char_slug"] / it["avatar_file"]).exists() and (ROOT / "assets" / it["char_slug"] / it["portrait_file"]).exists():
                all_items.append(it)

    print(f"Total active items on disk: {len(all_items)}")

    unmatched = []
    missing_cn_skin = []
    collisions = defaultdict(list)
    bad_char_count = 0
    by_char_names = defaultdict(set)

    # First check exact match & name stats
    resolved = []
    for it in all_items:
        folder = it["source_folder"].strip()
        src_file = it["source_file"].strip()
        slug = it["char_slug"]
        row = (
            tri_by_wiki.get((folder, src_file))
            or tri_by_local.get((folder, src_file))
            or tri_by_folder_lower.get((folder.lower(), src_file.lower()))
            or rm_by_old.get((folder, src_file))
        )
        if not row:
            unmatched.append((slug, folder, src_file, it["is_base"], it["avatar_file"]))
            continue

        zh_ship = (row.get("舰娘中文名") or it["zh_name"]).strip()
        kind = (row.get("类型") or row.get("kind") or ("base" if it["is_base"] else "skin")).strip()
        skin_cn = (row.get("皮肤中文名") or row.get("skin_cn") or "").strip()
        skin_en = (row.get("皮肤英文名") or row.get("skin_en") or "").strip()
        skin_jp = (row.get("皮肤日文名") or row.get("skin_jp") or "").strip()

        if kind == "base" or it["is_base"]:
            raw_name = zh_ship
        else:
            if skin_cn:
                raw_name = skin_cn
            else:
                missing_cn_skin.append((slug, zh_ship, src_file, skin_en, skin_jp))
                raw_name = skin_en or skin_jp or it["avatar_file"].replace("_avatar.webp", "")

        safe_name = sanitize_cn(raw_name)
        if safe_name != raw_name.strip():
            bad_char_count += 1
        collisions[(slug, safe_name)].append((src_file, it["avatar_file"], kind, skin_cn, skin_en))
        resolved.append((slug, it["avatar_file"], safe_name))

    dup_groups = {k: v for k, v in collisions.items() if len(v) > 1}
    print(f"Resolved: {len(resolved)}, Unmatched: {len(unmatched)}")
    print(f"Missing CN skin name (fell back to EN/JP): {len(missing_cn_skin)}")
    print(f"Names with sanitized Windows forbidden chars: {bad_char_count}")
    print(f"Duplicate target names within same folder: {len(dup_groups)}")

    if unmatched:
        print("\n--- UNMATCHED (first 25) ---")
        for u in unmatched[:25]:
            print(" ", u)
    if missing_cn_skin:
        print("\n--- MISSING CN SKIN (first 25) ---")
        for m in missing_cn_skin[:25]:
            print(" ", m)
    if dup_groups:
        print("\n--- DUPLICATES (first 25) ---")
        for k, v in list(dup_groups.items())[:25]:
            print(" ", k, "->", v)


if __name__ == "__main__":
    main()
