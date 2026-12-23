import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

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
    },
    "贝尔法斯特": {
        "aliases": ["贝尔法斯特", "Belfast", "贝法"],
        "palette": ("#7ab8f5", "#dceeff", "122, 184, 245", "#6aa5de"),
    },
    "赤城": {
        "aliases": ["赤城", "Akagi", "凰"],
        "palette": ("#e05269", "#ffb8c4", "224, 82, 105", "#c9475d"),
    },
    "欧根亲王": {
        "aliases": ["欧根亲王", "Prinz Eugen", "欧根"],
        "palette": ("#d15872", "#f2bcc8", "209, 88, 114", "#ba4c64"),
    },
    "拉菲": {
        "aliases": ["拉菲", "Laffey"],
        "palette": ("#94b8f2", "#ffd6e7", "148, 184, 242", "#84a6db"),
    },
}


IB_NAMES_PATH = Path(r"G:\Kua Ke\_al_scripts\ironblood_names.json")
SK_NAMES_PATH = Path(r"G:\Kua Ke\_al_scripts\sakura_names.json")


def norm_slug(text: str) -> str:
    s = (text or "").lower().replace("µ", "mu").replace("μ", "mu")
    s = s.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("é", "e").replace("è", "e")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def normalize_faction(raw_faction: str) -> str:
    f = (raw_faction or "").strip()
    if not f:
        return "其他阵营"
    if f.startswith("联动"):
        return "联动"
    return f


def enc_file(filename: str) -> str:
    return quote(filename, safe="")


def load_unharmonized_overrides() -> dict[str, str]:
    out: dict[str, str] = {}
    for p in (IB_NAMES_PATH, SK_NAMES_PATH):
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            for en, zh in data.items():
                if isinstance(zh, str) and zh.strip():
                    out[norm_slug(en)] = zh.strip()
    # Explicit base ship overrides when only the µ/META variant appears in the table
    out.setdefault(norm_slug("Admiral Hipper"), "希佩尔海军上将")
    out.setdefault(norm_slug("Prinz Eugen"), "欧根亲王")
    return out


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    unharm_by_slug = load_unharmonized_overrides()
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
        csv_row = (
            csv_by_slug.get(norm_slug(folder))
            or csv_by_slug.get(norm_slug(char_slug))
            or csv_by_zh.get(raw_zh_name, {})
        )
        en_name = (csv_row.get("英文名") or "").strip()
        faction = normalize_faction(csv_row.get("阵营", ""))
        ship_class = (csv_row.get("舰种") or "").strip()

        # Prefer unharmonized Iron Blood / Sakura Empire name (strict μ-preserving match)
        zh_name = (
            unharm_by_slug.get(norm_slug(folder))
            or unharm_by_slug.get(norm_slug(char_slug))
            or unharm_by_slug.get(norm_slug(en_name))
            or (csv_row.get("中文名") or "").strip()
            or raw_zh_name
        )
        if zh_counts.get(zh_name, 0) > 1 or zh_name in used_primary:
            zh_name = f"{zh_name}（{faction}）"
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

        base = info.get("base") or {}
        skins_list = info.get("skins") or []
        base_av = (base.get("avatar") or {}).get("file", "")
        base_pt = (base.get("portrait") or {}).get("file", "")
        if (not base_av or not base_pt) and skins_list:
            first_sk = skins_list[0]
            base_av = base_av or (first_sk.get("avatar") or {}).get("file", "")
            base_pt = base_pt or (first_sk.get("portrait") or {}).get("file", "")
        if base_av and base_pt:
            total_sets += 1

        used_labels: set[str] = set()
        skins_obj: dict[str, list[str]] = {}
        promoted_metas: list[dict] = []
        for sk in skins_list:
            av_file = sk.get("avatar", {}).get("file", "")
            pt_file = sk.get("portrait", {}).get("file", "")
            if not av_file or not pt_file:
                continue
            base_label = (sk.get("display_name_cn") or "").strip()
            if not base_label:
                base_label = re.sub(r"_avatar\.webp$", "", av_file).strip() or "皮肤"

            # Every META shipgirl is an independent individual in faction "META", never a skin of her base counterpart.
            if faction != "META" and re.search(r"meta", base_label, re.I):
                meta_zh = base_label
                if meta_zh in used_primary:
                    continue
                used_primary.add(meta_zh)
                m_main, m_sub, m_rgb, m_mot = FACTION_PALETTE["META"]
                meta_slug = f"{folder}_meta"
                meta_aliases = [meta_zh]
                if en_name:
                    meta_aliases.append(f"{en_name} META")
                meta_av_url = BASE_URL + folder + "/" + enc_file(av_file)
                meta_pt_url = BASE_URL + folder + "/" + enc_file(pt_file)
                promoted_metas.append({
                    "slug": meta_slug,
                    "chars": meta_aliases,
                    "faction": "META",
                    "shipClass": ship_class,
                    "main": m_main,
                    "sub": m_sub,
                    "rgb": m_rgb,
                    "motion": m_mot,
                    "base": [meta_av_url, meta_pt_url],
                    "skins": {},
                })
                total_sets += 1
                continue

            label = base_label
            idx = 2
            while label in used_labels:
                label = f"{base_label} {idx}"
                idx += 1
            used_labels.add(label)
            skins_obj[label] = [enc_file(av_file), enc_file(pt_file)]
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
            "base": [enc_file(base_av), enc_file(base_pt)],
            "skins": skins_obj,
        })
        entries.extend(promoted_metas)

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
