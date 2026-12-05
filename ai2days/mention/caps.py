#!/usr/bin/env python3
"""第23弾 Kurage AI言及トラッカー（kmention）の画面を撮る（2026-12-05）。
公開デモ（proto.exbridge.jp/kmention/・当社自身の記録）の記録の画面とキーワードの画面、
AI の窓口（kmention_mcp.py）で当社の記録を読んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/mention"
KM = Path("/home/kojima/work/kmention")
DEMO = "https://proto.exbridge.jp/kmention/"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", str(KM / "kmention_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KMENTION_AGENT="Claude(撮影)")).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
s = call("mention_summary", {}); q = call("mention_questions", {}); k = call("mention_keywords", {"limit": 3})
L, P = s["latest"], s["previous"]
lines = [("c", "mention_summary（最新の回）"), ("r", f"{L['at'][:10]}  {L['questions']}問中 {L['mentioned']}問で当社が挙がった（前の回 {P['mentioned']}問）")]
lines += [("r", "よく勧められる他社: " + "・".join(x["name"][:14] for x in s["often_recommended_others"][:3]))]
lines += [("c", "mention_questions（当社が挙がった質問）")]
lines += [("r", f"{x['our_rank']}番目  {x['question'][:34]}") for x in q["questions"] if x["our_rank"]][:3]
lines += [("c", "mention_keywords（強化すべきキーワード）")] + [("r", f"{x['keyword']}  月{x['monthly_searches']:,}回 → {x['action']}") for x in k["keywords"]]
lines += [("n", "※ 読むだけ。質問を投げる・ページを作る・公開することはできない")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kmention_mcp.py）を呼んだ結果 — 当社自身の記録</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO + "tracker.html"); pg.wait_for_timeout(1500); pg.screenshot(path=out("tracker"))
    pg.goto(DEMO + "keywords.html"); pg.wait_for_timeout(1500); pg.screenshot(path=out("keywords"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok", L, P)
