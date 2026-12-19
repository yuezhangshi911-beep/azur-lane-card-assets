import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

LIB_ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
MANIFEST_PATH = LIB_ROOT / "assets_manifest.json"
INDEX_CSV_PATH = Path(r"G:\Kua Ke\碧蓝航线训练集\_index_zh.csv")
OUT_INDEX_PATH = LIB_ROOT / "assets" / "card_index.json"

BASE_URL = "https://fastly.jsdelivr.net/gh/yuezhangshi911-beep/azur-lane-card-assets@main/assets/"

FACTION_PALETTE = {
    "白鹰": ("#5aa0e8", "#b8d9fa", "90, 160, 232", "#4e8ed1"),
    "皇家": ("#7ab8f5", "#dceeff", "122, 184, 245", "#6aa5de"),
    "重樱": ("#e05269", "#ffb8c4", "224, 82, 105", "#c9475d"),
    "铁血": ("#d15872", "#f2bcc8", "209, 88, 114", "#ba4c64"),
    "东煌": ("#e3745b", "#ffd4c8", "227, 116, 91", "#cc624b"),
    "北方联合": ("#68a8d8", "#cfe7fa", "104, 168, 216", "#5895c4"),
    "自由鸢尾": ("#d6b24d", "#faefc7", "214, 178, 77", "#bf9c3b"),
    "维希教廷": ("#a86cd8", "#ead6fa", "168, 108, 216", "#9559c4"),
    "撒丁帝国": ("#4ca67a", "#c8f0dc", "76, 166, 122", "#3f9169"),
    "郁金王国": ("#e09848", "#fae1c2", "224, 152, 72", "#c78336"),
    "飓风": ("#b078d8", "#ebd9fa", "176, 120, 216", "#9b64c2"),
    "META": ("#9a527a", "#ebd0de", "154, 82, 122", "#874368"),
    "领航员养成": ("#66b8cc", "#d0f2fa", "102, 184, 204", "#52a3b8"),
    "联动": ("#52b2c9", "#ccf1fa", "82, 178, 201", "#449cb2"),
}

STARTER_OVERRIDES = {
    "企业": {
        "aliases": ["企业", "Enterprise"],
        "palette": ("#5aa0e8", "#b8d9fa", "90, 160, 232", "#4e8ed1"),
        "skin_names": {
            "bluray": "蓝光限定", "christmas": "圣诞", "hot_springs": "温泉",
            "party": "礼服", "race_queen": "赛车女郎", "roadtrip": "兜风",
            "spring": "旗袍", "summer": "泳装", "travel": "旅行",
            "wedding": "婚纱", "highspeed_etoile": "极速联动", "meta": "META",
        },
    },
    "贝尔法斯特": {
        "aliases": ["贝尔法斯特", "Belfast", "贝法"],
        "palette": ("#7ab8f5", "#dceeff", "122, 184, 245", "#6aa5de"),
        "skin_names": {
            "bluray": "蓝光限定", "casual": "常服", "kai": "改造",
            "new_year": "和服", "party": "礼服", "pizza": "披萨店",
            "spring": "旗袍", "theme_park": "游乐园", "wedding": "婚纱",
        },
    },
    "赤城": {
        "aliases": ["赤城", "Akagi", "凰"],
        "palette": ("#e05269", "#ffb8c4", "224, 82, 105", "#c9475d"),
        "skin_names": {
            "new_year": "和服", "new_year2": "正月新装", "party": "礼服",
            "spring": "旗袍", "summer": "泳装", "wedding": "婚纱",
            "meta": "META", "polaris_poster": "偶像",
        },
    },
    "欧根亲王": {
        "aliases": ["欧根亲王", "Prinz Eugen", "欧根"],
        "palette": ("#d15872", "#f2bcc8", "209, 88, 114", "#ba4c64"),
        "skin_names": {
            "bunny": "兔女郎", "maid": "女仆", "new_year": "和服",
            "party": "礼服", "race_queen": "赛车女郎", "sport": "运动服",
            "summer": "泳装", "summer_old": "旧版泳装", "wedding": "婚纱",
        },
    },
    "拉菲": {
        "aliases": ["拉菲", "Laffey"],
        "palette": ("#94b8f2", "#ffd6e7", "148, 184, 242", "#84a6db"),
        "skin_names": {
            "bilibili": "联动礼服", "bluray": "蓝光限定", "bluray2": "蓝光二期",
            "co_co": "奶茶店", "idol": "偶像", "kfc": "快餐店",
            "kai": "改造", "new_year": "和服", "original_jpg": "初版立绘JPG",
            "original": "初版立绘", "party": "礼服", "rpg": "冒险者",
            "spring": "旗袍", "wedding": "婚纱",
        },
    },
}

SKIN_LABEL_MAP = {
    "wedding": "婚纱", "spring": "旗袍", "spring2": "旗袍二期", "summer": "泳装",
    "summer_old": "旧版泳装", "summer2": "泳装二期", "party": "礼服", "party2": "礼服二期",
    "kai": "改造", "new_year": "和服", "new_year2": "正月新装", "casual": "常服",
    "casual2": "常服二期", "maid": "女仆", "school": "校服", "race_queen": "赛车女郎",
    "idol": "偶像", "polaris_poster": "偶像", "christmas": "圣诞", "bunny": "兔女郎",
    "festival": "祭典", "original": "初版立绘", "original_jpg": "初版立绘JPG",
    "theme_park": "游乐园", "sport": "运动服", "halloween": "万圣节",
    "bluray": "蓝光限定", "bluray2": "蓝光二期", "home_relaxation": "居家",
    "rpg": "冒险者", "work": "职装", "travel": "旅行", "special_exercise": "特训",
    "hot_springs": "温泉", "bilibili": "联动礼服", "co_co": "奶茶店",
    "fairy_tale": "童话", "hospital": "护士", "vampire": "吸血鬼", "meta": "META",
    "ninja": "忍者", "prison": "狱警", "roadtrip": "兜风", "pizza": "披萨店",
    "kfc": "快餐店", "baby": "幼年形态", "baby_casual": "幼年常服",
    "baby_school": "幼年校服", "teen": "少女形态", "dark": "暗黑风",
    "pajamas": "睡衣", "valentine": "情人节", "sleepwear": "居家睡衣",
    "chinese_new_year": "新春旗袍", "anniversary": "周年礼服", "concert": "音乐会",
    "cafe": "咖啡馆", "cowgirl": "西部牛仔", "spy": "特工",
}


def normalize_faction(raw_faction: str) -> str:
    f = (raw_faction or "").strip()
    if not f:
        return "其他阵营"
    if f.startswith("联动"):
        return "联动"
    return f


def resolve_skin_label(zh_name: str, slug: str, used: set[str]) -> str:
    ov = STARTER_OVERRIDES.get(zh_name, {}).get("skin_names", {})
    base_label = ov.get(slug) or SKIN_LABEL_MAP.get(slug)
    if not base_label:
        base_label = re.sub(r"_+", " ", slug).strip().title() or "皮肤"
    label = base_label
    idx = 2
    while label in used:
        label = f"{base_label}{idx}"
        idx += 1
    used.add(label)
    return label


def norm_slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    csv_by_zh: dict[str, dict[str, str]] = {}
    csv_by_slug: dict[str, dict[str, str]] = {}
    zh_counts: dict[str, int] = {}
    with INDEX_CSV_PATH.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            zh = row["中文名"].strip()
            en = (row.get("英文名") or "").strip()
            zh_counts[zh] = zh_counts.get(zh, 0) + 1
            csv_by_zh.setdefault(zh, row)
            if en:
                csv_by_slug[norm_slug(en)] = row

    entries = []
    used_primary: set[str] = set()
    total_sets = 0
    for char_slug, info in manifest.get("characters", {}).items():
        raw_zh_name = info["zh_name"].strip()
        folder = info.get("folder", char_slug).strip()
        csv_row = csv_by_slug.get(norm_slug(folder)) or csv_by_slug.get(norm_slug(char_slug)) or csv_by_zh.get(raw_zh_name, {})
        en_name = (csv_row.get("英文名") or "").strip()
        faction = normalize_faction(csv_row.get("阵营", ""))
        ship_class = (csv_row.get("舰种") or "").strip()

        zh_name = raw_zh_name
        if zh_counts.get(raw_zh_name, 0) > 1 or zh_name in used_primary:
            zh_name = f"{raw_zh_name}（{faction}）"
        used_primary.add(zh_name)

        ov = STARTER_OVERRIDES.get(raw_zh_name) if zh_name == raw_zh_name else None
        if ov:
            aliases = list(ov["aliases"])
            main_c, sub_c, rgb_c, mot_c = ov["palette"]
        else:
            aliases = [zh_name]
            if en_name and en_name not in aliases:
                aliases.append(en_name)
            main_c, sub_c, rgb_c, mot_c = FACTION_PALETTE.get(
                faction, ("#5aa0e8", "#b8d9fa", "90, 160, 232", "#4e8ed1")
            )

        base = info.get("base", {})
        base_av = base.get("avatar", {}).get("file", "avatar.webp")
        base_pt = base.get("portrait", {}).get("file", "portrait.webp")
        total_sets += 1

        used_labels: set[str] = set()
        skins_obj: dict[str, list[str]] = {}
        for sk in info.get("skins", []):
            av_file = sk.get("avatar", {}).get("file", "")
            pt_file = sk.get("portrait", {}).get("file", "")
            if not av_file or not pt_file:
                continue
            skin_slug = re.sub(r"^skin_|_avatar\.webp$", "", av_file)
            label = resolve_skin_label(zh_name, skin_slug, used_labels)
            skins_obj[label] = [av_file, pt_file]
            total_sets += 1

        entries.append({
            "slug": folder,
            "chars": aliases,
            "faction": faction,
            "shipClass": ship_class,
            "main": main_c,
            "sub": sub_c,
            "rgb": rgb_c,
            "motion": mot_c,
            "base": [base_av, base_pt],
            "skins": skins_obj,
        })

    payload = {
        "schema": 1,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "baseUrl": BASE_URL,
        "totalCharacters": len(entries),
        "totalSets": total_sets,
        "characters": entries,
    }
    OUT_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_INDEX_PATH.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT_INDEX_PATH}: {len(entries)} characters, {total_sets} sets, {OUT_INDEX_PATH.stat().st_size} bytes")


if __name__ == "__main__":
    main()
