#!/usr/bin/env python3
"""2日シリーズの pv.json を縦長（1080×1920・YouTube ショートと兼用）に切り替える（2026-12-05〜・再実行可）。
  /usr/bin/python3 tools/to_vertical.py <slug>
画面は caps/sp-<名前>.png（tools/sp_caps.py で撮る）。H3 の実写は fit blur のまま。横長の PV はもう作らない（ユーザー指示 12/5）。"""
import json, sys
from pathlib import Path
slug = sys.argv[1]; D = Path(__file__).resolve().parents[1] / slug; p = D / "pv.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["width"], d["height"] = 1080, 1920
d["name"] = d["name"].replace("40秒PV", "40秒PV 縦長（ショート兼用）") if "縦長" not in d["name"] else d["name"]
for s in d["scenes"]:
    if s["type"] == "image":
        f = Path(s["file"]); n = f.name.replace("2d-", "sp-", 1); sp = f.with_name(n)
        assert sp.exists(), f"{sp} が無い（tools/sp_caps.py {slug} を先に）"
        s["file"] = str(sp); s["zoom_from"], s["zoom_to"], s["origin"] = 1.0, 1.04, ["50%", "40%"]
for s in d["scenes"]:
    if s["type"] == "endcard" and "を2日で\n— 2日シリーズ " in s.get("title", ""):   # 縦長は幅が狭いので「…を／2日で — 第N弾」
        s["title"] = s["title"].replace("を2日で\n— 2日シリーズ ", "を\n2日で — ")
    elif s["type"] == "endcard" and "を自社サイトに2日で\n— 2日シリーズ " in s.get("title", ""):
        s["title"] = s["title"].replace("を自社サイトに2日で\n— 2日シリーズ ", "を\n自社サイトに2日で — ")
p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(slug, "縦長:", [Path(s.get("file", "")).name for s in d["scenes"]])
