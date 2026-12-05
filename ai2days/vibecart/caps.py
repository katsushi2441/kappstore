#!/usr/bin/env python3
"""第13弾 Vibe-Cart の画面を撮る（2026-12-05）。
管理画面は kappstore/outputs/vibecart_demo（試験 DB の写しから実在のお客様の注文・会員・お問い合わせを消し、注文を架空の会社名に置き換えたもの）を手元で動かして撮る。
お店の画面は当社の通販サイト（www.exdirect.net・Vibe-Cart で動いている）を撮る。
  /usr/bin/python3 caps.py <手元のポート>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/vibecart"
B = f"http://127.0.0.1:{sys.argv[1]}/admin.php"
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale, locale="ja-JP"); pg = ctx.new_page()
    pg.goto("https://www.exdirect.net/"); pg.wait_for_timeout(1500); pg.screenshot(path=out("shop"))
    pg.goto(B); pg.fill("input[name=user]", "admin"); pg.fill("input[name=pw]", "demo2026"); pg.click("button[type=submit]"); pg.wait_for_timeout(800)
    for name, q in [("orders", ""), ("products", "?a=products"), ("price", "?a=price"), ("stats", "?a=stats")]:
        pg.goto(B + q); pg.wait_for_timeout(800); pg.screenshot(path=out(name))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
