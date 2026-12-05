#!/usr/bin/env python3
"""第47弾 Kurage NISA 枠計算・試算（knisa）の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/knisa.php の、枠の残りと売った分の復活（例「5年で埋めて6年目に売る」）・積立の幅・つみたて投資枠の対象商品。
AI の窓口（knisa_mcp.php）は見本の取引で nisa_check_waku、毎月3万円で nisa_frame_fill、信託報酬0.1%と1.0%で nisa_fee_gap を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/nisa"
URL = "https://proto.exbridge.jp/knisa.php"
MCP = "/home/kojima/work/knisa/knisa_mcp.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return r["content"][0]["text"].split("\n\n")[0]
tx = [{"year": 2024, "frame": "tsumitate", "type": "buy", "amount": 1200000}, {"year": 2024, "frame": "growth", "type": "buy", "amount": 2400000},
      {"year": 2025, "frame": "growth", "type": "buy", "amount": 2400000}, {"year": 2026, "frame": "growth", "type": "sell", "amount": 1000000}]
w = call("nisa_check_waku", {"transactions": tx}).splitlines()
lines = [("c", "nisa_check_waku（2024〜2025年に枠を使い、2026年に成長枠で簿価100万円を売った）")] + [("r", l) for l in w]
lines += [("c", "nisa_frame_fill（毎月3万円）"), ("r", call("nisa_frame_fill", {"monthly": 30000}))]
lines += [("c", "nisa_fee_gap（毎月3万円・20年・信託報酬0.1%と1.0%）"), ("r", call("nisa_fee_gap", {"monthly": 30000, "years": 20, "gross_rate_pct": 5, "fee_a_pct": 0.1, "fee_b_pct": 1.0}))]
lines += [("n", "※ 金融庁のルールどおりの計算（AI は数字を変えない）・特定の金融商品は勧めない・見本の取引")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:24px auto 0;width:1300px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:14px 26px;font-size:16.5px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:15px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（knisa_mcp.php）を呼んだ結果 — 見本の取引</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, sel, off=-20):
    pg.evaluate("([s,o])=>{var e=document.querySelector(s);if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,o)}}", [sel, off]); pg.wait_for_timeout(500)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_load_state("networkidle"); pg.click("#exFull"); pg.wait_for_timeout(800)
    to(pg, "#wakuMsg", -40); pg.screenshot(path=out("waku"))
    to(pg, "#sim-h"); pg.screenshot(path=out("sim"))
    pg.fill("#fq", "全世界"); pg.wait_for_timeout(600); to(pg, "#funds-h"); pg.screenshot(path=out("funds"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
