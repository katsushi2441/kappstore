#!/usr/bin/env python3
"""第37弾 Kurage 建設業許可 期限管理（kkensetsu）の画面を撮る（2026-12-05）。
画面は公開している管理画面のデモ proto.exbridge.jp/kkensetsu/（見本の許可・毎日0時に戻る）の期限の一覧と1件の編集、
だれでも使える計算画面 kurage.exbridge.jp/kkensetsu.php/ で「期限を計算する」を押した結果。
AI の窓口（kkensetsu_mcp.php）は、手元に立てた同じ管理画面（demo 設定＝同じ見本・合言葉は撮るたびに作って捨てる）を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, secrets, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/kensetsu"
KW = Path("/home/kojima/work/kkensetsu")
DEMO = "https://proto.exbridge.jp/kkensetsu/"
CALC = "https://kurage.exbridge.jp/kkensetsu.php/"
tmp = Path(tempfile.mkdtemp()); (tmp / "kkensetsu_data").mkdir()
shutil.copy(KW / "php/kkensetsu_kanri.php", tmp)
tok = secrets.token_hex(32); (tmp / "kkensetsu_config.php").write_text(f"<?php return ['demo'=>true,'office'=>'〇〇行政書士事務所（見本）','api_token'=>'{tok}'];")
port = next(p for p in range(18300, 18400) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}"], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "kkensetsu_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KK_URL=f"http://127.0.0.1:{port}/kkensetsu_kanri.php", KK_TOKEN=tok, KK_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    allp = call("kensetsu_permits", {"limit": 50}); near = call("kensetsu_permits", {"within_days": 90, "limit": 10})
    one = call("kensetsu_permit", {"id": near["permits"][0]["id"]})
finally:
    srv.terminate(); shutil.rmtree(tmp)
print("mcp", allp["count"], near["count"], one["company"])
def d(x): return f"期限切れ{-x}日" if x < 0 else f"あと{x}日"
lines = [("c", "kensetsu_permits（登録してある許可・次の期限の近い順）"), ("r", f"{allp['count']}件")]
lines += [("c", "kensetsu_permits（あと90日以内）"), ("r", f"{near['count']}件")]
lines += [("r", f"{x['next']['date'][5:]}  {x['next']['what'][:20]:<20}  {d(x['next']['days_left'])}  {x['company']}") for x in near["permits"]]
lines += [("c", f"kensetsu_permit（{one['company']}）"), ("r", f"{one['permit_no']}  満了日 {one['expiry']}")]
lines += [("r", f"{i['date']}  {i['what']}（{d(i['days_left'])}）") for i in one["items"]]
lines += [("n", "※ 読むだけ。期限は建設業法と施行規則で数えた目安（受付と必要書類は許可行政庁の手引きによる）・会社は見本")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kkensetsu_mcp.php）を呼んだ結果 — 管理画面に登録した許可（見本）</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
eid = near["permits"][0]["id"]
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200); pg.screenshot(path=out("top"))
    pg.goto(DEMO + f"?p=edit&id={eid}"); pg.wait_for_timeout(1200); pg.screenshot(path=out("edit"))
    pg.goto(CALC); pg.wait_for_timeout(1200); pg.click("#go"); pg.wait_for_timeout(800)
    pg.evaluate("document.getElementById('out').scrollIntoView({block:'start'}); window.scrollBy(0,-40)"); pg.wait_for_timeout(400); pg.screenshot(path=out("calc"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
