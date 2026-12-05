#!/usr/bin/env python3
"""回のページを PC とスマホで撮って、横はみ出しを確かめる。 /usr/bin/python3 tools/shot_page.py <slug>"""
import sys, os
from playwright.sync_api import sync_playwright
slug = sys.argv[1]; D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), slug, "check"); os.makedirs(D, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for n, w, h in [("pc", 1366, 900), ("sp", 390, 844)]:
        pg = b.new_page(viewport={"width": w, "height": h}); pg.goto(f"https://kappstore.exbridge.jp/ai-2days-{slug}"); pg.wait_for_timeout(1200)
        pg.screenshot(path=f"{D}/{n}.png", full_page=True)
        print(n, "scrollW", pg.evaluate("document.documentElement.scrollWidth"), "img broken", pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src)"))
    b.close()
