#!/usr/bin/env python3
"""2日シリーズの縦長PV（YouTube ショートと兼用・1080×1920）用に、回の caps.py をスマホ幅で撮り直す（2026-12-05〜）。
  /usr/bin/python3 tools/sp_caps.py <slug>   → <slug>/caps/sp-<名前>.png
caps.py の shoot(b, 1366…, LP) は外し、shoot(b, 1600×900×1.2, 2d-…) を 432×768×2.5（=1080×1920）の sp-… に差し替えて走らせる。
AI の窓口の端末風の画面（caps/ai.html）は横に広いので、幅いっぱいに縮めて縦長の暗い台紙の中央に置く。
横長の PV はもう作らない（YouTube でショートにならない・ユーザー指示 12/5）。"""
import re, sys, runpy, tempfile
from pathlib import Path
slug = sys.argv[1]; D = Path(__file__).resolve().parents[1] / slug
src = (D / "caps.py").read_text(encoding="utf-8")
lines = []
for l in src.splitlines():
    if re.search(r'shoot\((?:b, )?\{"width": 1366', l):
        if not re.search(r'=\s*shoot\(', l): continue
        l = l.replace('str(LP / f"{n}.png")', 'f"/tmp/claude-1000/spcap-{n}.png"')   # 戻り値を使う回（adcheck）は撮るだけ撮って捨てる
        assert "spcap-" in l, l
    if re.search(r'shoot\((?:b, )?\{"width": 1600, "height": 900\}, 1\.2', l):
        l = l.replace('{"width": 1600, "height": 900}, 1.2', '{"width": 432, "height": 768}, 2.5').replace('f"2d-{n}.png"', 'f"sp-{n}.png"')
        assert "sp-{n}" in l, l
    lines.append(l)
new = "\n".join(lines) + "\n"
assert "sp-{n}" in new, "差し替える shoot が見つからない"
tmp = D / ".caps_sp_tmp.py"; tmp.write_text(new, encoding="utf-8")
try:
    runpy.run_path(str(tmp), run_name="__main__")
finally:
    tmp.unlink(missing_ok=True)
ai = D / "caps" / "ai.html"
if ai.exists():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(f"file://{ai}"); pg.wait_for_timeout(300)
        pg.add_style_tag(content=".win{width:1020px!important;margin:30px auto!important}.bar{font-size:22px!important;height:54px!important}"
                         ".dot{width:16px!important;height:16px!important}.body{font-size:31px!important;line-height:1.5!important;padding:22px 28px!important}"
                         ".n{font-size:26px!important}.r{padding-left:1.2em!important}")
        pg.wait_for_timeout(300); pg.screenshot(path=f"{t}/ai.png", full_page=True); b.close()
        im = Image.open(f"{t}/ai.png").convert("RGB")
        if im.height > 1900: im = im.crop((0, 0, 1080, 1900))
        bg = Image.new("RGB", (1080, 1920), (30, 31, 36)); bg.paste(im, (0, max(0, (1920 - im.height) // 2 - 100))); bg.save(D / "caps" / "sp-ai.png")
print("sp:", sorted(x.name for x in (D / "caps").glob("sp-*.png")))
