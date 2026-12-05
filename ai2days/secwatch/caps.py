#!/usr/bin/env python3
"""第30弾 Kurage Security Watch（ksecwatch）の画面を撮る（2026-12-05）。
画面は公開デモ（proto.exbridge.jp/ksecwatch/・架空の会社 www.example.jp・shop.example.jp の14日分の見張りの記録）から。
AI の窓口（ksecwatch_mcp.py）は、デモと同じ見本のデータベース（ksecwatch/demo/sample.sqlite）を読み取り専用で呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/secwatch"
KW = Path("/home/kojima/work/ksecwatch")
DEMO = "https://proto.exbridge.jp/ksecwatch/"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", str(KW / "ksecwatch_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KSECWATCH_DB=str(KW / "demo/sample.sqlite"), KSECWATCH_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    st = call("watch_status", {"limit": 1}); fd = call("watch_findings", {}); ev = call("watch_events", {"alerts_only": True, "limit": 4})
finally:
    log = KW / "data/mcp_log.jsonl"
    if log.exists(): log.unlink()   # 撮るための呼び出しの記録は残さない
r0 = st["latest_runs"][0]
print("mcp", st["open_findings"], len(fd["findings"]), len(ev["events"]))
lines = [("c", "watch_status（直近の見張り）"), ("r", f"{r0['at']}  {r0['files']:,}ファイル・{r0['sec']}秒・まだ確かめていない疑い {st['open_findings']}件")]
lines += [("c", "watch_findings（マルウェアの疑い）")]
lines += [("r", f"{x['at'][5:16]} {x['site']}{x['path'][:46]}  {x['rules'].split()[0]}") for x in fd["findings"]]
lines += [("c", "watch_events（知らせた変化）")]
lines += [("r", f"{x['at'][5:16]} {x['site']}{x['path'][:44]}  {x['kind']}" + (f"（{x['old_mode']}→{x['mode']}）" if x['kind'] == '権限が変わった' else "")) for x in ev["events"]]
lines += [("n", "※ 読むだけ。見張りを動かす・確認済みにする・サーバーに触ることはできない（会社とサイトは架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（ksecwatch_mcp.py）を呼んだ結果 — デモと同じ架空の会社</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, text, up=20):
    pg.evaluate(f"""()=>{{const h=[...document.querySelectorAll('h2,h3')].find(e=>e.textContent.includes('{text}'));if(h){{h.scrollIntoView();window.scrollBy(0,-{up})}}}}"""); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1500); pg.screenshot(path=out("top"))
    to(pg, "最近の変化"); pg.screenshot(path=out("changes"))
    to(pg, "届くメールの例"); pg.screenshot(path=out("mail"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
