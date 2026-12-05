#!/usr/bin/env python3
"""第42弾 Kurage 重説 災害項目チェック（kflood /juyo）の画面を撮る（2026-12-05）。
公開デモ kurage.exbridge.jp/kflood.php/juyo を、公開データで判定できる住所（名古屋市中川区尹田町・町丁目の代表点）で撮る。
画面は入口・4項目の結果・参考と出典。AI の窓口（kflood_mcp.py）は同じ住所で juyo_check・hazard_check を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/jusetsu"
MCP = Path("/home/kojima/work/kflood/kflood_mcp.py")
ADDR = "愛知県名古屋市中川区尹田町"
URL = "https://kurage.exbridge.jp/kflood.php/juyo"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", str(MCP)], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
jy = call("juyo_check", {"address": ADDR}); hz = call("hazard_check", {"address": ADDR})
lines = [("c", f"juyo_check（{ADDR}）")]
for x in jy["重説の災害項目"]:
    lines.append(("r", f"{x['号']:<4} {x['項目']:<14} {x['結果']}{'' if x['当社で判定した'] else '  ← 判定していない（該当なしではない）'}"))
for x in jy["参考（別の号で説明が要るもの）"][:2]:
    lines.append(("r", f"参考  {x['項目'][:16]:<16} {x['結果']}（{x['中身']}）"))
f, t = hz["洪水"], hz["高潮"]
lines += [("c", "hazard_check（同じ住所）"),
          ("r", f"洪水 想定最大規模 {f['想定最大規模']}・浸水継続 {f['浸水継続時間']}"),
          ("r", f"高潮 {t['浸水深']}・内水 {'想定なし' if hz['内水']['状態'] == 'outside' else hz['内水']['浸水深']}・海抜 {hz['海抜']['m']}m"),
          ("n", "※ 読むだけ。判定は kflood が公開データで決めたもの（AI は書き換えない）・重説の下ごしらえで、最終判断は宅地建物取引士")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kflood_mcp.py）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def scroll_to(pg, pat):
    pg.evaluate("(p)=>{var e=[...document.querySelectorAll('h2,h3')].find(x=>new RegExp(p).test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,-20)}}", pat); pg.wait_for_timeout(300)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_load_state("networkidle"); pg.fill('input[name="q"]', ADDR); pg.wait_for_timeout(200); pg.screenshot(path=out("top"))
    pg.goto(URL + "?" + urllib.parse.urlencode({"q": ADDR})); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)
    scroll_to(pg, "第16条"); pg.screenshot(path=out("result"))
    scroll_to(pg, "参考|別の号"); pg.screenshot(path=out("ref"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
