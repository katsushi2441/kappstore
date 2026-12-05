#!/usr/bin/env python3
"""第43弾 Kurage 都市計画ナビ（ktoshikeikaku）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/ktoshikeikaku.php/ を、名古屋市天白区八事山（近隣商業地域・準防火地域・都市計画道路の近く）で撮る。
画面は入口・判定の結果・名古屋市の内訳。AI の窓口（/mcp・Streamable HTTP）は同じ住所で toshikeikaku_lookup と、名古屋市で toshikeikaku_city を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, urllib.parse, urllib.request
from collections import defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/toshi"
B = "https://kurage.exbridge.jp/ktoshikeikaku.php"
ADDR = "愛知県名古屋市天白区八事山"
def call(name, args):
    req = urllib.request.Request(B + "/mcp", data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}}).encode(),
                                 headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    r = json.load(urllib.request.urlopen(req, timeout=60))["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
lk = call("toshikeikaku_lookup", {"address": ADDR}); ct = call("toshikeikaku_city", {"city": "名古屋市"})
y = lk["layers"]["youto"][0]
lines = [("c", f"toshikeikaku_lookup（{ADDR}）"), ("r", f"用途地域 {y['name']}・建ぺい率 {y['bcr']}%・容積率 {y['far']}%")]
lines += [("r", v["text"]) for v in lk["verdict"][2:4]]
yt = defaultdict(float)
for k, v in ct["stats"]["youto"].items(): yt[k.split("|")[0]] += v
top = sorted(yt.items(), key=lambda x: -x[1])[:3]; sb = ct["stats"]["senbiki"]
lines += [("c", "toshikeikaku_city（名古屋市）"),
          ("r", f"市街化区域 {sb['市街化区域']:,.0f}ha・市街化調整区域 {sb['市街化調整区域']:,.0f}ha"),
          ("r", "用途地域の広い順 " + "・".join(f"{n} {a:,.0f}ha" for n, a in top)),
          ("n", "※ 読むだけ。出典は国土交通省「都市計画決定GISデータ」令和7年度版（参考情報）。正式には市区町村の窓口で")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（ktoshikeikaku.php/mcp）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); pg.fill('form.form input[name="q"]', ADDR); pg.wait_for_timeout(200); pg.screenshot(path=out("top"))
    pg.goto(B + "/check?" + urllib.parse.urlencode({"q": ADDR})); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800); pg.screenshot(path=out("result"))
    pg.goto(B + "/city/23100"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{var e=[...document.querySelectorAll('h2,h3')].find(x=>/用途地域/.test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,-20)}}"); pg.wait_for_timeout(300); pg.screenshot(path=out("city"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
