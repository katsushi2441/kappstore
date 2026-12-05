#!/usr/bin/env python3
"""第46弾 Kurage 要介護認定ナビ（knintei）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/knintei.php/ の、認定調査55問の一覧・設問の詳細（2-4 食事摂取）・区分の境目。
AI の窓口（knintei_mcp.php）は nintei_items（言葉で探す）・nintei_item・nintei_kubun を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/kaigo"
B = "https://kurage.exbridge.jp/knintei.php"
MCP = "/home/kojima/work/knintei/php/knintei_mcp.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
lines = [("c", "nintei_items（食事・薬・金銭で何を聞かれるか）")]
for q in ("食事", "薬", "金銭"):
    its = call("nintei_items", {"q": q})["items"]
    for it in ([x for x in its if q in x["name"]] or its)[:1]:
        lines.append(("r", f"{it['id']:<5} {it['name']:<8} 選択肢 {'／'.join(it['options'])}"))
it = call("nintei_item", {"id": "2-4"})
lines += [("c", "nintei_item（2-4 食事摂取）"), ("r", "定義「" + it["definition"][:58] + "…」")]
kb = call("nintei_kubun", {})
lines += [("c", "nintei_kubun"), ("r", "　".join(f"{k['kubun']} {k['minutes']}" for k in kb["kubun"][:4])),
          ("r", "　".join(f"{k['kubun']} {k['minutes']}" for k in kb["kubun"][4:])),
          ("n", "※ 読むだけ。文言は厚生労働省 認定調査員テキストの原文のまま・要介護度は判定しない（推計方法が公開されていない）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（knintei_mcp.php）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, sel, pat, off):
    pg.evaluate("([s,p,o])=>{var e=[...document.querySelectorAll(s)].find(x=>new RegExp(p).test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,o)}}", [sel, pat, off]); pg.wait_for_timeout(300)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); to(pg, "h2", "55問|一覧", -20); pg.screenshot(path=out("list"))
    pg.goto(B + "/item/2-4"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300); pg.screenshot(path=out("item"))
    pg.goto(B + "/kubun"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300); pg.screenshot(path=out("kubun"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
