#!/usr/bin/env python3
"""第28弾 Kurage 広告AI分析（kadsai）の画面を撮る（2026-12-05）。
画面は当社サーバーの kadsai-web.service（:18398・公開デモ proto.exbridge.jp/kadsai/ の裏側）から。データは当社（エクスブリッジ）の
Google 広告の口座「kurage」の実際の実績（お客様のデータではない）。ログインの合言葉は aixec/.env の KADSAI_WEB_PASSWORD（表示しない）。
AI の窓口（kadsai_mcp.py）は、同じ設定で呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/adsai"
KA = Path("/home/kojima/work/kadsai")
BASE = "http://127.0.0.1:18398/"
PW = next(l.split("=", 1)[1].strip().strip('"\'') for l in open("/home/kojima/work/aixec/.env", encoding="utf-8") if l.startswith("KADSAI_WEB_PASSWORD="))
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", "-W", "ignore", str(KA / "kadsai_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KADSAI_CONFIG=str(KA / "kadsai.json"), KADSAI_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
rp = call("ads_report", {}); cp = call("ads_campaigns", {}); st = call("ads_search_terms", {"zero_conversion_only": True, "limit": 3}); pr = call("ads_proposals", {})
c = rp["summary"]["current"]
print("mcp", rp["date"], len(rp["findings"]), len(cp["campaigns"]), len(st["search_terms"]), len(pr["proposals"]))
lines = [("c", f"ads_report（{rp['date']}）"), ("r", f"直近7日: 費用 {c['cost']:.0f}円・クリック {c['clicks']}回・コンバージョン {c['conversions']:.0f}件")]
lines += [("r", f"指摘: {f['title'][:46]}") for f in rp["findings"][:2]]
lines += [("c", "ads_search_terms（費用が出て成果ゼロの検索語・30日）")]
lines += [("r", f"「{x['search_term']}」 クリック {x['clicks']}回・{x['cost']:.0f}円") for x in st["search_terms"]]
lines += [("c", f"ads_proposals（承認待ちの提案 {len(pr['proposals'])}件）")]
lines += [("r", f"#{x['id']} {x['kind']}  {x['reason'][:40]}") for x in pr["proposals"][:2]]
lines += [("n", "※ 読むだけ。取り込み・分析・提案の承認や実行はできない（当社の広告の口座の実際の数字）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kadsai_mcp.py）を呼んだ結果 — 当社の広告の口座</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(BASE + "login"); pg.fill("input[name=password]", PW); pg.press("input[name=password]", "Enter"); pg.wait_for_timeout(1200)
    for name, path in (("dashboard", ""), ("search", "search-terms?days=30"), ("proposals", "proposals")):
        pg.goto(BASE + path, wait_until="networkidle"); pg.wait_for_timeout(500); pg.screenshot(path=out(name))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
