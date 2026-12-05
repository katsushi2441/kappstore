#!/usr/bin/env python3
"""第14弾 DB Agent の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kdbagent/（ログインなし・架空の会員と在庫）と、デモの設定の写しで実際に流したコマンドの結果（端末風の画面にする）。
  /usr/bin/python3 caps.py"""
import html, os, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/dbagent"
URL = "https://proto.exbridge.jp/kdbagent/"
T = tempfile.mkdtemp(); shutil.copytree("/home/kojima/work/kdbagent/demo", T, dirs_exist_ok=True)
run = lambda *a: subprocess.run(["php", "kdbagent.php", *a], cwd=T, capture_output=True, text=True).stdout.strip()
o1 = run("select", "members", "--search", "スタンダード")
o2 = run("delete", "members", "--id", "1")
o3 = run("update", "inventory", "--id", "1", "--set", "qty=12")
shutil.rmtree(T)
def short(js, n=14):
    l = js.splitlines(); return "\n".join(l[:n] + (["    …"] if len(l) > n else []))
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0}.c:before{content:"$ ";color:#d97757}.r{color:#b7bcc6;margin:2px 0 12px}.ng{color:#ff8f8f}"""
parts = [("c", "php kdbagent.php select members --search スタンダード"), ("r", short(o1)),
         ("c", "php kdbagent.php delete members --id 1"), ("r ng", o2),
         ("c", "php kdbagent.php update inventory --id 1 --set qty=12"), ("r", short(o3, 6))]
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in parts)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; 端末 — AI が叩くのと同じコマンド（デモの設定）</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "term.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    pg = b.new_page(viewport=vp, device_scale_factor=scale)
    pg.goto(URL); pg.wait_for_timeout(1200); pg.screenshot(path=out("members"))
    pg.get_by_text("在庫").first.click(); pg.wait_for_timeout(1000); pg.screenshot(path=out("inventory"))
    pg.goto(URL); pg.wait_for_timeout(800); pg.get_by_text("編集").first.click(); pg.wait_for_timeout(1000); pg.screenshot(path=out("edit"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("term"))
    pg.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
