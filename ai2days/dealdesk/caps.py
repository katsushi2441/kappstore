#!/usr/bin/env python3
"""第20弾 Kurage Deal Desk（kdealdesk）の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kdealdesk/（顧客はすべて架空。「佐藤（営業）として試す」で入る）と、
デモと同じ商談（demo_deals.php・デモのサーバーから読んだ写し）を手元に入れ、製品の MCP（kdd_mcp.php）を実際に呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/dealdesk"
URL = "https://proto.exbridge.jp/kdealdesk/"
KV = Path("/home/kojima/work/kdealdesk/public")
T = Path(tempfile.mkdtemp()); (T / "kdd_data").mkdir()
for f in ("kdd_lib.php", "kdd_mcp.php"): shutil.copy(KV / f, T)
shutil.copy(HERE / "demo_deals.php", T / "kdd_data/demo_deals.php")
(T / "kdd_config.php").write_text("<?php return ['company' => '株式会社エクスブリッジ', 'demo' => true];\n", encoding="utf-8")
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(T / "kdd_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, cwd=T).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
try:
    deals = call("kdd_list_deals", {"open_only": True})
    stale = [d for d in deals if d["stale"] or d["overdue"]]
    one = call("kdd_get_deal", {"id": (stale or deals)[0]["id"]})
finally:
    shutil.rmtree(T)
lines = [("c", "kdd_list_deals（進行中の商談）")]
lines += [("r", f"{d['company']}「{d['title']}」 {d['stage']}  最後の記録から{d['idle_days']}日" + ("  ⚠止まっている" if d["stale"] else "") + ("  ⚠期日切れ" if d["overdue"] else "")) for d in deals[:5]]
dd = one.get("deal", one)
lines += [("c", f"kdd_get_deal（{dd.get('company')}）"), ("r", f"次にやること: {dd.get('next_action')}（期日 {dd.get('next_due')}）")]
recs = one.get("records", [])[:2]
lines += [("r", f"{r.get('happened_on')}  {str(r.get('body'))[:46]}…") for r in recs]
lines += [("n", "※ AI が作れるのは記録の下書きだけ。人が承認したときに記録・ステージが変わる（顧客は架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; 製品の MCP（kdd_mcp.php）を呼んだ結果 — デモと同じ架空の商談</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL + "?p=login"); pg.get_by_text("佐藤（営業） として試す").first.click(); pg.wait_for_timeout(1500)
    pg.goto(URL + "?p=board"); pg.wait_for_timeout(1200); pg.screenshot(path=out("board"))
    href = pg.locator("a[href*='p=deal&id=']").first.get_attribute("href")
    pg.goto(URL + href[href.index("?"):]); pg.wait_for_timeout(1200); pg.screenshot(path=out("deal"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok", len(deals), len(stale), list(one.keys()))
