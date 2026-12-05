#!/usr/bin/env python3
"""第35弾 Kurage 補助金ナビ（khojokin）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/khojokin.php/ で、条件（愛知県・製造業・50名以下）を選んだ結果と、補助金1件のページ。
AI の窓口（khojokin_mcp.py）は同じ条件で呼んだ結果（端末風・データは Jグランツの公開データを取り込んだもの）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/hojokin"
KW = Path("/home/kojima/work/khojokin")
DEMO = "https://kurage.exbridge.jp/khojokin.php/"
Q = {"area": "愛知県", "industry": "製造業", "employees": "50名以下"}
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run([str(KW / ".venv/bin/python"), str(KW / "khojokin_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KHOJO_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    sr = call("hojo_search", {"area": "愛知県", "industry": "製造業", "employees": 50, "limit": 6})
    dt_ = call("hojo_detail", {"id": sr["items"][0]["id"]})
finally:
    log = KW / "outputs/mcp_log.jsonl"
    if log.exists(): log.unlink()   # 撮るための呼び出しの記録は残さない
print("mcp", sr["count"], sr["items"][0]["title"])
def lim(v):
    try: return f"上限{int(v)//10000:,}万円"
    except (TypeError, ValueError): return "上限の記載なし"
lines = [("c", "hojo_search（愛知県・製造業・50名以下）"), ("r", f"いま応募できる {sr['count']}件（取り込み {sr['updated_at'][:10]}）・地元のものを先に")]
lines += [("r", f"{'地元' if x['local'] else '全国'}  あと{x['days_left']}日  {x['title'][:26]}  {lim(x['max_limit'])}") for x in sr["items"]]
s = dt_["subsidy"]
lines += [("c", "hojo_detail（1件）"), ("r", f"{s['title'][:30]}・受付 {str(s['acceptance_end'])[:10]} まで"), ("r", "補助率：" + (s["subsidy_rate"] or "")[:40])]
lines += [("n", "※ 読むだけ。補助率・上限・締切は取り込んだ値そのまま。出典：Jグランツ（加工して作成）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（khojokin_mcp.py）を呼んだ結果 — Jグランツの公開データ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    for k, v in Q.items(): pg.select_option(f'select[name="{k}"]', v)
    pg.evaluate("()=>{const f=document.querySelector('form.panel');f.scrollIntoView();window.scrollBy(0,-120)}"); pg.wait_for_timeout(300); pg.screenshot(path=out("top"))
    pg.goto(DEMO + "?" + urllib.parse.urlencode(Q)); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{const f=document.querySelector('form.panel');f.scrollIntoView();window.scrollBy(0,f.offsetHeight-20)}"); pg.wait_for_timeout(300); pg.screenshot(path=out("result"))
    pg.goto(DEMO + "s/" + sr["items"][0]["id"]); pg.wait_for_timeout(1500); pg.screenshot(path=out("detail"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
