import csv
import json
from pathlib import Path

ROOT = Path(r"G:\Kua Ke\碧蓝航线_角色卡图库")
TRAIN = Path(r"G:\Kua Ke\碧蓝航线训练集")
CFGS = [
    "crop_config.json", "batch_100_config.json", "batch_200_config.json",
    "batch_300_config.json", "batch_400_config.json", "batch_500_config.json",
    "batch_600_config.json", "batch_700_config.json", "batch_800_config.json",
    "batch_920_config.json",
]
tri = {}
with (TRAIN / "_skins_trilingual.csv").open("r", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        tri[(r["文件夹"].strip(), r["Wiki原文件名"].strip())] = r
        tri[(r["文件夹"].strip(), r["本地文件名"].strip())] = r

cnt = 0
for cp in CFGS:
    for it in json.loads((ROOT / cp).read_text(encoding="utf-8")):
        if not (ROOT / "assets" / it["char_slug"] / it["avatar_file"]).exists():
            continue
        r = tri.get((it["source_folder"].strip(), it["source_file"].strip()))
        if r and r["类型"].strip() != "base" and not r["皮肤中文名"].strip():
            cnt += 1
            print(f"{cnt:2d}. {r['舰娘中文名']} | {it['source_file']} | EN={r['皮肤英文名']} | JP={r['皮肤日文名']}")
