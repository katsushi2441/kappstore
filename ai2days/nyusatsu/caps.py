#!/usr/bin/env python3
"""第36弾 Kurage 入札情報ナビ（knyusatsu）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/knyusatsu.php/ で「保守」×愛知県を探した結果、愛知県のページ、発注機関のページ（国土交通省中部地方整備局）。
AI の窓口（knyusatsu_mcp.php）は、手元に立てた同じ knyusatsu.php（同じデータベース・合言葉は撮るたびに作って捨てる）を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, secrets, shutil, socket, subprocess, tempfile, time, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/nyusatsu"
KW = Path("/home/kojima/work/knyusatsu")
DEMO = "https://kurage.exbridge.jp/knyusatsu.php/"
tmp = Path(tempfile.mkdtemp()); (tmp / "knyusatsu_data").mkdir()
shutil.copy(KW / "php/knyusatsu.php", tmp); (tmp / "knyusatsu_data/knyusatsu.sqlite").symlink_to(KW / "php/knyusatsu_data/knyusatsu.sqlite")
tok = secrets.token_hex(32); (tmp / "knyusatsu_data/config.php").write_text(f"<?php define('KNY_API_TOKEN','{tok}');")
port = next(p for p in range(18300, 18400) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}"], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "knyusatsu_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KNY_URL=f"http://127.0.0.1:{port}/knyusatsu.php", KNY_TOKEN=tok, KNY_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    info = call("nyusatsu_info", {}); sr = call("nyusatsu_search", {"keyword": "保守", "pref": "愛知県", "since": "2026-10-01", "limit": 6})
    og = call("nyusatsu_orgs", {"pref": "愛知県", "limit": 3})
finally:
    srv.terminate(); shutil.rmtree(tmp)
print("mcp", info["cases"], sr["count"], og["orgs"][0]["name"])
lines = [("c", "nyusatsu_info（収録の範囲）"), ("r", f"入札公告 {info['cases']:,}件・発注機関 {info['orgs']:,}（{info['from']}〜{info['to']}）")]
lines += [("c", "nyusatsu_search（保守・愛知県・10月1日以降）"), ("r", f"{sr['count']}件")]
lines += [("r", f"{x['issue_date'][5:]}  {x['name'][:28]}  {x['org'][:14]}") for x in sr["cases"]]
lines += [("c", "nyusatsu_orgs（愛知県・公告の多い順）"), ("r", "・".join(f"{o['name'][:14]} {o['cases']}件" for o in og["orgs"]))]
lines += [("n", "※ 読むだけ。データは官公需情報ポータルサイトの検索APIで集めた入札公告（応募の前に元の公告で確認）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（knyusatsu_mcp.php）を呼んだ結果 — 官公需情報ポータルサイトのデータ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO + "?" + urllib.parse.urlencode({"q": "保守", "pref": "23"})); pg.wait_for_timeout(1500); pg.screenshot(path=out("search"))
    pg.goto(DEMO + "p/23/"); pg.wait_for_timeout(1500); pg.screenshot(path=out("pref"))
    pg.goto(DEMO + "o/" + og["orgs"][0]["id"] + "/"); pg.wait_for_timeout(1500); pg.screenshot(path=out("org"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
