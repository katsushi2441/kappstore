#!/usr/bin/env python3
"""第11弾 Price Book の画面を公開デモ proto.exbridge.jp/kpricebook/ から撮る（2026-12-05）。
  LP 用 1366×768 → kappstore/public/assets/2days/pricebook/*.png
  PV 用 1600×900×1.2 → caps/2d-*.png
ログインは aixec/.env の KPRICEBOOK_DEMO_EMAIL / PASSWORD（デモのページに公開している値）。点検を押して値付けの案を出してから撮る。"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/pricebook"; LP.mkdir(parents=True, exist_ok=True); (HERE / "caps").mkdir(exist_ok=True)
BASE = "https://proto.exbridge.jp/kpricebook"
env = {}
for l in open("/home/kojima/work/aixec/.env", encoding="utf-8"):
    if "=" in l and not l.startswith("#"):
        k, v = l.rstrip("\n").split("=", 1); env[k] = v.strip().strip('"').strip("'")

def shoot(b, vp, scale, out, check):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale, locale="ja-JP"); pg = ctx.new_page()
    pg.goto(BASE + "/admin/login"); pg.wait_for_load_state("networkidle")
    pg.fill("input[type=email]", env["KPRICEBOOK_DEMO_EMAIL"]); pg.fill("input[type=password]", env["KPRICEBOOK_DEMO_PASSWORD"])
    pg.click("button[type=submit]"); pg.wait_for_url("**/admin", timeout=30000)
    if check:
        pg.goto(BASE + "/admin/makers"); pg.wait_for_load_state("networkidle")
        pg.locator("tr", has_text="くらげ工機").first.get_by_text("点検する").click(); pg.wait_for_timeout(1200)
        pg.locator('.fi-modal-window button[type=submit], .fi-modal-window .fi-btn:has-text("点検する")').last.click(); pg.wait_for_timeout(3000)
    for name, path in [("dashboard", "/admin"), ("makers", "/admin/makers"), ("pricelist", "/admin/price-lists"), ("proposals", "/admin/proposals"), ("listings", "/admin/listings")]:
        pg.goto(BASE + path); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        pg.screenshot(path=out(name))
    ctx.close()

with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"), True)
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"), False)
    b.close()
print("ok")
