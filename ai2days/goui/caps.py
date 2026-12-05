#!/usr/bin/env python3
"""第50弾 Kurage 合意形成AI（合意点マップ）（kconsensus）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/kconsensus.php/ の論点「子どもとSNS」で、賛否を押す画面（押さない。票は入れない）、
ニュースへの反応から読み取った「立場が違っても一致した点」と「割れている点」。
AI の窓口（kconsensus_mcp.py）は、同じ論点で consensus_reading と consensus_result を呼んだ結果（端末風・コメント本文と書いた人は端末に出さない）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/goui"
B = "https://kurage.exbridge.jp/kconsensus.php/t/kodomo-sns/"
MCP = "/home/kojima/work/kconsensus/kconsensus_mcp.py"
SLUG = "kodomo-sns"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["/usr/bin/python3", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
rd = call("consensus_reading", {"slug": SLUG}); rs = call("consensus_result", {"slug": SLUG})
pct = lambda v: "—" if v is None else f"{v*100:.0f}%"
lines = [("c", f"consensus_reading（{SLUG}・反応から読み取った賛否）"),
         ("r", f"反応 {rd['reactions']}件 → 読み取り {rd['stances']}件・意見グループ {rd['groups']}つ（精度 {rd['accuracy']['measured']}）"),
         ("r", "立場が違っても一致した点:")]
for x in rd["consensus_top"][:3]:
    lines.append(("r", f"  合意 {pct(x['consensus'])}  {x['text'][:30]}"))
lines.append(("r", "割れている点:"))
for x in rd["divisive_top"][:2]:
    lines.append(("r", f"  開き {pct(x['divisive'])}  {x['text'][:30]}"))
lines += [("c", f"consensus_result（{SLUG}・人が押した票）"),
          ("r", f"{rs['voters']}人・{rs['votes']}票。" + (rs["note"] or f"意見グループ {rs['groups']}つ"))]
lines.append(("n", "※ 読むだけ。読み取りは推定で、人の票とは混ぜない。票が足りないときは数字を出さない"))
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kconsensus_mcp.py）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, pat, off=-20):
    pg.evaluate("([p,o])=>{var e=[...document.querySelectorAll('h1,h2,h3')].find(x=>new RegExp(p).test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,o)}}", [pat, off]); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(1200)
    pg.evaluate("document.getElementById('list').scrollIntoView({block:'start'}); window.scrollBy(0,-120)"); pg.wait_for_timeout(300); pg.screenshot(path=out("vote"))
    to(pg, "一致した点（読み取り）", -110); pg.screenshot(path=out("agree"))
    to(pg, "割れている点（読み取り）", -110); pg.screenshot(path=out("split"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
