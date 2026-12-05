#!/usr/bin/env python3
"""第15弾 商圏分析の画面を公開ページ kurage.exbridge.jp/kshoken.php/ から撮る（2026-12-05）。
名古屋駅の徒歩10分圏・車10分圏と、栄の徒歩10分圏を実際に分析して撮る。  /usr/bin/python3 caps.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/shoken"
URL = "https://kurage.exbridge.jp/kshoken.php/"
def run(pg, q, mode, mins, out, full=False):
    pg.goto(URL); pg.wait_for_timeout(1500)
    pg.fill("#q", q)
    opts = pg.eval_on_selector("#mode", "s=>[...s.options].map(o=>[o.value,o.text])")
    for v, t in opts:
        if mode in t: pg.select_option("#mode", v)
    pg.select_option("#min", str(mins))
    pg.click("#go"); pg.wait_for_timeout(9000)
    pg.screenshot(path=out, full_page=full)
def shoot(b, vp, scale, out):
    pg = b.new_page(viewport=vp, device_scale_factor=scale)
    run(pg, "名古屋駅", "徒歩", 10, out("walk"))
    run(pg, "名古屋駅", "車", 10, out("car"))
    run(pg, "名古屋市中区栄3丁目", "徒歩", 10, out("sakae"))
    pg.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
