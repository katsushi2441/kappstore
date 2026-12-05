#!/usr/bin/env python3
"""第48弾 Kurage 就労継続支援ナビ（kshuro）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/kshuro.php/ で、名古屋市中川区から5km以内の就労継続支援B型を探した結果と、名古屋市の状況（公表件数の推移・消えた事業所）。
事業所の名前・電話は国の公開データ（WAM NET）にあるもの（携帯番号は消してある）。
AI の窓口（kshuro_mcp.php）は同じ条件で shuro_search と、名古屋市で shuro_city を呼んだ結果（端末風・電話番号は端末には出さない）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/shuro"
B = "https://kurage.exbridge.jp/kshuro.php"
MCP = "/home/kojima/work/kshuro/php/kshuro_mcp.php"
ADDR, KIND = "愛知県名古屋市中川区", "就労継続支援B型"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
sr = call("shuro_search", {"address": ADDR, "kind": KIND, "km": 5, "limit": 40}); ct = call("shuro_city", {"pref": "愛知県", "city": "名古屋市"})
lines = [("c", f"shuro_search（{ADDR}・{KIND}・5km以内）"), ("r", f"{sr['count']}件（{sr['as_of']}時点の公表データ）。近い順に:")]
for o in sr["offices"][:4]:
    lines.append(("r", f"{o['km']:.1f}km  {o['name'][:16]:<16} 定員 {o['capacity'] if o['capacity'] is not None else '—'}人  平日 {o['hours_weekday'] or '—'}"))
k = ct["kinds"]
lines += [("c", "shuro_city（愛知県 名古屋市）"),
          ("r", f"A型 {k['就労継続支援A型']['n']}か所（定員 {k['就労継続支援A型']['cap']:,}人）・B型 {k['就労継続支援B型']['n']}か所（定員 {k['就労継続支援B型']['cap']:,}人）・移行 {k['就労移行支援']['n']}・定着 {k['就労定着支援']['n']}"),
          ("r", f"公表データから消えた事業所 {ct['gone_total']}件（廃止かどうかは公表されていない）"),
          ("n", "※ 読むだけ。空き状況は公表されていないので返さない・出典 WAM NET 障害福祉サービス等情報公表システム")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kshuro_mcp.php）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, pat, off=-20):
    pg.evaluate("([p,o])=>{var e=[...document.querySelectorAll('h1,h2,h3')].find(x=>new RegExp(p).test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,o)}}", [pat, off]); pg.wait_for_timeout(300)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B + "/?" + urllib.parse.urlencode({"q": ADDR, "kind": KIND, "km": 5})); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400); pg.screenshot(path=out("search"))
    pg.goto(B + "/city/" + urllib.parse.quote("愛知県") + "/" + urllib.parse.quote("名古屋市")); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300); pg.screenshot(path=out("city"))
    to(pg, "消え"); pg.screenshot(path=out("gone"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
