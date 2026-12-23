import argparse
import csv
import json
import re
import urllib.parse
import uuid
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
TRAIN_ROOT = Path(r"G:\Kua Ke\碧蓝航线训练集")
ASSETS_DIR = ROOT / "assets"
MANIFEST_PATH = ROOT / "assets_manifest.json"
SNIPPET_PATH = ROOT / "new_characters_snippet.txt"
AUDIT_CSV_PATH = ROOT / "scripts" / "rename_cn_map.csv"
URL_PREFIX = "https://fastly.jsdelivr.net/gh/yuezhangshi911-beep/azur-lane-card-assets@main/assets"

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

UNMATCHED_MANUAL = {
    ("Enterprise", "Enterprise_META.png"): "企业·META",
    ("Akagi", "Akagi_METAWithoutBG.png"): "赤城·META",
    ("Takao", "Takao_META.png"): "高雄·META",
}

# Clean Chinese names for the 54 skins missing 皮肤中文名 in _skins_trilingual.csv
MANUAL_CN_BY_FILE = {
    "EnterpriseHot_Springs.png": "晴空浴后",
    "TBBaby.png": "幼年",
    "TBBabyCasual.png": "幼年_常服",
    "TBBabyPlushie.png": "幼年_玩偶",
    "TBBabySchool.png": "幼年_校园",
    "TBBabySchool2.png": "幼年_校园2",
    "TBBabySport.png": "幼年_运动",
    "TBTeen.png": "少年",
    "TBTeenCasual.png": "少年_常服",
    "TBTeenCasual2.png": "少年_常服2",
    "TBTeenSchool.png": "少年_校园",
    "TBTeenSport.png": "少年_运动",
    "NoshiroHot_Springs.png": "月花汤处",
    "HelenaHot_SpringsWithoutBG.png": "桧木温热时光",
    "Yorktown_IIHome_RelaxationWithoutBG.png": "宁静安眠，恬静之梦",
    "GroznyHot_SpringsWithoutBG.png": "蒸浴房里的野兔",
    "WarspiteNinjaWithoutBG.png": "厌战斩破万象",
    "AnchorageHome_RelaxationWithoutBG.png": "美味的晚安牛奶",
    "RoonWeddingWithoutBG.png": "深渊之拥",
    "TallinnSpringWithoutBG.png": "满月之夜，爱意满溢",
    "KurskHot_SpringsNo_Water.png": "烟岚孤狼_去水",
    "KurskHot_SpringsWithoutBG.png": "烟岚孤狼",
    "BolzanoSpringWithoutBG.png": "只属于我们的特别夜晚",
    "TriesteHot_SpringsWithoutBG.png": "汤浴热恋",
    "JoffreHot_SpringsWithoutBG.png": "极乐净土",
    "VoroshilovHot_SpringsWithoutBG.png": "暖雪为景·真心予你",
    "GuamNinjaWithoutBG.png": "女忍者的危险综艺秀",
    "Laffey_IIFestivalWithoutBG.png": "拉菲小姐的慵懒巡游",
    "MorrisonNinjaWithoutBG.png": "科技还是忍术？",
    "GascogneFestivalWithoutBG.png": "旅行情绪机构",
    "BrennusFestivalWithoutBG.png": "永恒夜曲",
    "AlsaceNinjaWithoutBG.png": "圣夜微醺之鬼",
    "UnzenNinjaWithoutBG.png": "奥秘忍法",
    "KawakazeTravelWithoutBG.png": "守护之狐，永恒忠诚",
    "MainzHot_SpringsWithoutBG.png": "丝滑醇酿",
    "SevastopolHot_SpringsWithoutBG.png": "不止是微醺",
    "DenverHot_Springs.png": "蒸汽悠悠梦",
    "Ryu_LionMaidWithoutBG.png": "酒馆之夜",
    "HestiaSummerWithoutBG.png": "神明假日！",
    "Kotori_ItsukaSummer.png": "水畔女神",
    "Kaguya_Yamai・Yuzuru_YamaiSummerWithoutBG.png": "碧海幽会",
    "YoshinoSummerWithoutBG.png": "秘密基地",
    "Tohka_YatogamiSummerWithoutBG.png": "小憩时光",
    "Kurumi_TokisakiSummerWithoutBG.png": "双生玫瑰",
    "Origami_TobiichiSummerWithoutBG.png": "魅惑精灵",
    "Le_HardiHot_SpringsWithoutBG.png": "黏糊糊的处境",
    "Bois_BelleauHot_Springs.png": "雾气疗愈",
    "DuquesneHot_SpringsWithoutBG.png": "绯夜湿润",
    "Duguay-TrouinHot_SpringsWithoutBG.png": "池畔贪恋者",
    "MassénaHot_SpringsWithoutBG.png": "甘醉之汤",
    "I-13TravelWithoutBG.png": "放学后的观察",
    "TaekazeNinjaWithoutBG.png": "女忍者的紧急着陆",
    "MinaseNinjaWithoutBG.png": "巫女冥想",
    "AsamaNinjaWithoutBG.png": "妖夜绽放",
}


def sanitize_cn(name: str) -> str:
    s = name.strip()
    for k, v in WIN_BAD.items():
        s = s.replace(k, v)
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    return s


def infer_variant_suffix(src_file: str, av_file: str) -> str:
    stem = Path(src_file).stem
    ext = Path(src_file).suffix.lower().lstrip(".")
    low = stem.lower()
    parts = []
    if "without_rigging" in av_file or "withoutrigging" in low:
        parts.append("无舰装")
    elif "without_rig" in av_file or "withoutrig" in low:
        parts.append("无舰装")
    if "wihtoutbg" in low:
        parts.append("无背景2")
    elif "withoutbgwithoutbg" in low:
        parts.append("无背景2")
    if "no_water" in low or "nowater" in low:
        parts.append("去水")
    if "original" in low:
        parts.append("原版")
    if "form2" in low:
        parts.append("形态2")
    if re.search(r"(^|_)old($|_|\d)|summerold|beachold", low):
        parts.append("旧版")
    if re.search(r"(ex)(withoutbg|$|_)", low):
        parts.append("EX")
    if re.search(r"(tw)(withoutbg|$|_)", low):
        parts.append("港台版")
    if "baby" in low:
        parts.append("幼年")
    if "teen" in low:
        parts.append("少年")
    if "school2" in low:
        parts.append("校园2")
    elif "school" in low:
        parts.append("校园")
    if "casual2" in low:
        parts.append("常服2")
    elif "casual" in low:
        parts.append("常服")
    if "sport" in low:
        parts.append("运动")
    if "plushie" in low:
        parts.append("玩偶")
    if "censor" in low or "cn" in av_file.split("_"):
        parts.append("和谐版")
    if ext == "jpg" and "_jpg_" in av_file:
        parts.append("JPG")
    if not parts:
        # Check trailing digits
        m = re.search(r"(\d+)$", re.sub(r"withoutbg$", "", low))
        if m:
            parts.append(m.group(1))
    return "_".join(dict.fromkeys(parts))


def is_primary_candidate(it: dict) -> tuple[int, int, str]:
    sf = it["source_file"].lower()
    penalty = 0
    for kw in ["original", "old", "form2", "wihtoutbg", "withoutrig", "no_water", "tw", "baby", "teen", "school", "casual", "sport", "plushie", "ex"]:
        if kw in sf:
            penalty += 1
    if sf.endswith(".jpg"):
        penalty += 2
    return (0 if it["is_base"] else 1, penalty, len(sf), sf)


def encode_url(slug: str, filename: str) -> str:
    return f"{URL_PREFIX}/{urllib.parse.quote(slug)}/{urllib.parse.quote(filename)}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    # Load indices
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

    rm_by_old = {}
    with (TRAIN_ROOT / "_rename_map.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rm_by_old[(row["folder"].strip(), row["wiki_file"].strip())] = row
            rm_by_old[(row["folder"].strip(), row["old_file"].strip())] = row

    # Load all configs (keeping pointer to cfg_name and item dict, deduplicated by (slug, avatar_file))
    cfg_data = {}
    active_by_key = {}
    dup_source_keys = []
    for cp_name in CFGS:
        arr = json.loads((ROOT / cp_name).read_text(encoding="utf-8"))
        cfg_data[cp_name] = arr
        for it in arr:
            av_p = ASSETS_DIR / it["char_slug"] / it["avatar_file"]
            pt_p = ASSETS_DIR / it["char_slug"] / it["portrait_file"]
            if av_p.exists() and pt_p.exists():
                key = (it["char_slug"], it["avatar_file"].lower())
                if key in active_by_key:
                    dup_source_keys.append((key, active_by_key[key][1]["source_file"], it["source_file"]))
                active_by_key[key] = (cp_name, it)
    active_refs = list(active_by_key.values())
    if dup_source_keys:
        print(f"Deduplicated {len(dup_source_keys)} overlapping config key(s): {dup_source_keys}")

    print(f"Active items on disk: {len(active_refs)}")

    # Group by (char_slug, desired_cn_stem)
    groups = defaultdict(list)
    for cp_name, it in active_refs:
        folder = it["source_folder"].strip()
        src_file = it["source_file"].strip()
        slug = it["char_slug"]

        if (folder, src_file) in UNMATCHED_MANUAL:
            desired = UNMATCHED_MANUAL[(folder, src_file)]
        elif src_file in MANUAL_CN_BY_FILE:
            desired = MANUAL_CN_BY_FILE[src_file]
        else:
            row = (
                tri_by_wiki.get((folder, src_file))
                or tri_by_local.get((folder, src_file))
                or tri_by_folder_lower.get((folder.lower(), src_file.lower()))
                or rm_by_old.get((folder, src_file))
            )
            if not row:
                raise RuntimeError(f"Unmatched item: {slug} | {folder} | {src_file}")
            zh_ship = (row.get("舰娘中文名") or it["zh_name"]).strip()
            kind = (row.get("类型") or row.get("kind") or ("base" if it["is_base"] else "skin")).strip()
            skin_cn = (row.get("皮肤中文名") or row.get("skin_cn") or "").strip()
            skin_en = (row.get("皮肤英文名") or row.get("skin_en") or "").strip()
            skin_jp = (row.get("皮肤日文名") or row.get("skin_jp") or "").strip()
            if kind == "base" or it["is_base"]:
                desired = zh_ship
            else:
                desired = skin_cn or skin_en or skin_jp or it["avatar_file"].replace("_avatar.webp", "")

        stem = sanitize_cn(desired)
        groups[(slug, stem)].append((cp_name, it))

    # Assign unique final stems inside each folder
    folder_used_stems = defaultdict(set)
    rename_plan = []  # (cp_name, it, old_av, new_av, old_pt, new_pt, final_stem)

    for (slug, stem), entries in sorted(groups.items()):
        entries_sorted = sorted(entries, key=lambda x: is_primary_candidate(x[1]))
        for idx, (cp_name, it) in enumerate(entries_sorted):
            if idx == 0 and stem not in folder_used_stems[slug]:
                final_stem = stem
            else:
                suf = infer_variant_suffix(it["source_file"], it["avatar_file"])
                cand = f"{stem}_{suf}" if suf else stem
                if cand in folder_used_stems[slug]:
                    n = 2
                    while f"{cand}_{n}" in folder_used_stems[slug]:
                        n += 1
                    cand = f"{cand}_{n}"
                final_stem = cand
            folder_used_stems[slug].add(final_stem)
            new_av = f"{final_stem}_avatar.webp"
            new_pt = f"{final_stem}_portrait.webp"
            rename_plan.append((cp_name, it, it["avatar_file"], new_av, it["portrait_file"], new_pt, final_stem))

    # Verify zero collisions
    seen_targets = set()
    for _, it, _, new_av, _, new_pt, _ in rename_plan:
        for fn in (new_av, new_pt):
            key = (it["char_slug"], fn.lower())
            if key in seen_targets:
                raise RuntimeError(f"Case-insensitive collision detected: {key}")
            seen_targets.add(key)

    print(f"Plan verified: {len(rename_plan)} sets ({len(rename_plan)*2} files), 0 collisions!")

    # Show William D. Porter + sample entries
    print("\n--- SAMPLE CHECK (William D. Porter, Enterprise, Prinz Eugen, TB) ---")
    for _, it, oav, nav, opt, npt, _ in rename_plan:
        if it["char_slug"] in ("william_d_porter", "tb") or (it["char_slug"] == "enterprise" and it["is_base"]):
            print(f"  {it['char_slug']}: {oav} -> {nav}")

    if args.dry_run:
        print("\n[DRY RUN] No files were modified.")
        return

    # Phase 1: Rename all files to unique temp names to avoid any swap/case collision
    temp_map = []
    for _, it, oav, nav, opt, npt, _ in rename_plan:
        folder_dir = ASSETS_DIR / it["char_slug"]
        tmp_av = folder_dir / f"__tmp_{uuid.uuid4().hex}.webp"
        tmp_pt = folder_dir / f"__tmp_{uuid.uuid4().hex}.webp"
        (folder_dir / oav).rename(tmp_av)
        (folder_dir / opt).rename(tmp_pt)
        temp_map.append((folder_dir, tmp_av, folder_dir / nav, tmp_pt, folder_dir / npt))

    # Phase 2: Rename temp names to final CN names
    for folder_dir, tmp_av, dst_av, tmp_pt, dst_pt in temp_map:
        tmp_av.rename(dst_av)
        tmp_pt.rename(dst_pt)

    # Update config items and save audit CSV
    audit_rows = []
    for cp_name, it, oav, nav, opt, npt, final_stem in rename_plan:
        it.setdefault("old_avatar_file", oav)
        it.setdefault("old_portrait_file", opt)
        it["avatar_file"] = nav
        it["portrait_file"] = npt
        it["display_name_cn"] = final_stem
        it["avatar_url"] = encode_url(it["char_slug"], nav)
        it["portrait_url"] = encode_url(it["char_slug"], npt)
        audit_rows.append([
            it["char_slug"], it["zh_name"], "base" if it["is_base"] else "skin",
            it["source_file"], oav, nav, opt, npt,
        ])

    for cp_name, arr in cfg_data.items():
        (ROOT / cp_name).write_text(json.dumps(arr, ensure_ascii=False, indent=2), encoding="utf-8")

    with AUDIT_CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_slug", "zh_name", "kind", "source_file", "old_avatar", "new_avatar", "old_portrait", "new_portrait"])
        w.writerows(audit_rows)

    # Rebuild assets_manifest.json and new_characters_snippet.txt
    all_active = [it for _, it, *_ in rename_plan]
    manifest = {
        "url_template": f"{URL_PREFIX}/<char_slug>/<filename>",
        "total_characters": 0,
        "total_items": len(all_active),
        "characters": {},
    }
    for it in all_active:
        slug = it["char_slug"]
        if slug not in manifest["characters"]:
            manifest["characters"][slug] = {"zh_name": it["zh_name"], "folder": slug, "base": None, "skins": []}
        entry = {
            "source_file": it["source_file"],
            "display_name_cn": it["display_name_cn"],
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
        f"// Total: {manifest['total_characters']} characters, {manifest['total_items']} sets (CN filenames)",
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

    disk_av = len(list(ASSETS_DIR.rglob("*avatar.webp")))
    disk_pt = len(list(ASSETS_DIR.rglob("*portrait.webp")))
    tmp_left = len(list(ASSETS_DIR.rglob("__tmp_*")))
    print(f"\nDONE! Renamed {len(rename_plan)} sets ({len(rename_plan)*2} WebPs).")
    print(f"Manifest: {manifest['total_characters']} chars, {manifest['total_items']} sets.")
    print(f"Disk counts: avatars={disk_av}, portraits={disk_pt}, temp_left={tmp_left}")
    print(f"Audit CSV: {AUDIT_CSV_PATH}")


if __name__ == "__main__":
    main()
