import csv
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
INDEX_CSV = Path(r"G:\Kua Ke\碧蓝航线训练集\_index_zh.csv")
MANIFEST = ROOT / "assets_manifest.json"
OUT = ROOT / "scripts" / "list_805.md"


def slugify(name: str) -> str:
    s = name.replace("ß", "ss").replace("µ", "mu").replace("μ", "mu")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


with INDEX_CSV.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

by_folder = {r["文件夹"].strip(): r for r in rows}
by_folder_lower = {r["文件夹"].strip().lower(): r for r in rows}
by_slug = {}
for r in rows:
    by_slug.setdefault(slugify(r["文件夹"].strip()), []).append(r)
by_zh = {}
for r in rows:
    by_zh.setdefault(r["中文名"].strip(), []).append(r)

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
chars = manifest.get("characters", {})

slug_to_src = {}
for cfg_name in [
    "crop_config.json", "batch_100_config.json", "batch_200_config.json",
    "batch_300_config.json", "batch_400_config.json", "batch_500_config.json",
    "batch_600_config.json", "batch_700_config.json", "batch_800_config.json",
]:
    cfg_path = ROOT / cfg_name
    if not cfg_path.exists():
        continue
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if isinstance(cfg, list):
        for item in cfg:
            if isinstance(item, dict) and item.get("char_slug") and item.get("source_folder"):
                slug_to_src[item["char_slug"]] = item["source_folder"]

uploaded = []
uploaded_folders = set()
total_sets = 0
unmatched = []
collisions = []

for slug, info in chars.items():
    zh = info.get("zh_name", "").strip()
    src_guess = info.get("source_folder") or slug_to_src.get(slug) or ""
    row = None
    if src_guess and src_guess in by_folder:
        row = by_folder[src_guess]
    elif src_guess and src_guess.lower() in by_folder_lower:
        row = by_folder_lower[src_guess.lower()]
    if not row and slug in by_slug and len(by_slug[slug]) == 1:
        row = by_slug[slug][0]
    if not row:
        sf = (info.get("base") or {}).get("source_file", "") or ((info.get("skins") or [{}])[0].get("source_file", ""))
        if sf:
            for r in rows:
                if sf in r.get("文件列表", ""):
                    row = r
                    break
    if not row and zh in by_zh and len(by_zh[zh]) == 1:
        row = by_zh[zh][0]

    if row:
        folder = row["文件夹"].strip()
        if folder in uploaded_folders:
            collisions.append((slug, zh, folder))
        uploaded_folders.add(folder)
        zh = row["中文名"].strip()
        faction = row["阵营"].strip()
    else:
        unmatched.append((slug, zh, src_guess))
        folder = src_guess or slug
        faction = ""

    has_base = bool(info.get("base"))
    skins = info.get("skins") or []
    n_sets = (1 if has_base else 0) + len(skins)
    total_sets += n_sets
    uploaded.append((zh, slug, folder, faction, n_sets, "是" if has_base else "否"))

remaining = [r for r in rows if r["文件夹"].strip() not in uploaded_folders]
disk_av = len(list((ROOT / "assets").rglob("*avatar.webp")))
disk_pt = len(list((ROOT / "assets").rglob("*portrait.webp")))

lines = [
    "---",
    "tags: [碧蓝航线, 舰娘清单, 进度台账]",
    "updated: 2026-12-23",
    "---",
    "",
    "# 已上传与待处理舰娘清单",
    "",
    f"> 统计基准：`_index_zh.csv` 共 **{len(rows)} 位**舰娘；已完成并上传 GitHub **{len(uploaded)} 位**（**{total_sets} 套**立绘 / **{total_sets * 2} 个** WebP 文件）；尚未调整处理 **{len(remaining)} 位**。",
    "",
    "---",
    "",
    f"## 一、已调整并上传 GitHub 的舰娘（{len(uploaded)} 位 / {total_sets} 套）",
    "",
    "| # | 中文名 | GitHub 目录（`assets/<目录>`） | 原图文件夹 | 阵营 | 有效套数 | 含基础立绘 |",
    "|---|---|---|---|---|---|---|",
]
for i, (zh, slug, folder, faction, n_sets, has_base) in enumerate(uploaded, 1):
    lines.append(f"| {i} | {zh} | `{slug}` | `{folder}` | {faction} | {n_sets} | {has_base} |")

lines += [
    "",
    "---",
    "",
    f"## 二、尚未调整处理的舰娘（{len(remaining)} 位）",
    "",
    "| # | 中文名 | 原图文件夹 | 阵营 | 舰种 | 原图总数 |",
    "|---|---|---|---|---|---|",
]
for i, r in enumerate(remaining, 1):
    lines.append(
        f"| {i} | {r['中文名'].strip()} | `{r['文件夹'].strip()}` | {r['阵营'].strip()} | {r['舰种'].strip()} | {r['立绘数'].strip()} |"
    )

OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"DONE: total={len(rows)}, uploaded={len(uploaded)}, sets={total_sets}, webps={total_sets*2}, disk_av={disk_av}, disk_pt={disk_pt}, remaining={len(remaining)}, unmatched={unmatched}, collisions={collisions}")
