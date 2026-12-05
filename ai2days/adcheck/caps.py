#!/usr/bin/env python3
"""第39弾 Kurage 広告表現チェック（khyogen）の画面を撮る（2026-12-05）。
点検するのは当社が用意した架空の水道修理会社のページ（proto.exbridge.jp/khyogen/sample/index.html・実在しない会社）。
入力の画面は公開デモ proto.exbridge.jp/khyogen/、結果は導入版と同じ表示（手元に立てた同じ khyogen.php・KHY_LITE=false）。
公開デモは点数と件数だけ（KHY_LITE）なので、全部の指摘・根拠・直し方が出る導入版の画面は手元で撮る。
AI の窓口（khyogen_mcp.php）は同じページを点検した結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/adcheck"
KW = Path("/home/kojima/work/khyogen")
DEMO = "https://proto.exbridge.jp/khyogen/"
SAMPLE = "https://proto.exbridge.jp/khyogen/sample/index.html"
tmp = Path(tempfile.mkdtemp()) / "pub"; shutil.copytree(KW / "public", tmp, ignore=shutil.ignore_patterns("khyogen_config.php"))
for f in (tmp / "khy_data").glob("*"):
    if f.name != ".htaccess": f.unlink() if f.is_file() else shutil.rmtree(f)
(tmp / "khyogen_config.php").write_text("<?php define('KHY_RATE_PER_HOUR', 0);")
port = next(p for p in range(18300, 18400) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}"], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
LOCAL = f"http://127.0.0.1:{port}/khyogen.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "khyogen_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
ck = call("hyogen_check", {"url": SAMPLE, "hits_per_finding": 1})
sc = ck["score"]; print("mcp", sc, len(ck["findings"]))
lines = [("c", "hyogen_check（架空の水道修理会社のページ）"), ("r", f"業種：{ck['industry']['name'][:12]}  点数 {sc['score']}点（{sc['grade']}）・要確認（強）{sc['warning']}件・確認 {sc['caution']}件")]
for f in ck["findings"][:7]:
    lines.append(("r", f"［{f['level']}］{f['title'][:34]}"))
    lines.append(("s", f"根拠：{f['law'][:40]}"))
lines += [("n", "※ 点検の結果で、違反かどうかの判断ではない。判定は規則だけ（AI は判定に使わない）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:14px 30px;font-size:18px;line-height:1.45;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:8px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.s{color:#9aa0aa;padding-left:4em;font-size:16px}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（khyogen_mcp.php）を呼んだ結果 — 景品表示法・特定商取引法・業種の許可の決まり</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out, result_url=None):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200); pg.fill('input[name="url"]', SAMPLE); pg.wait_for_timeout(200); pg.screenshot(path=out("top"))
    if not result_url:
        pg.goto(LOCAL); pg.fill('input[name="url"]', SAMPLE); pg.click('form.box button'); pg.wait_for_url("**?r=*", timeout=180000); result_url = pg.url
    else: pg.goto(result_url)
    pg.wait_for_timeout(800); pg.screenshot(path=out("result"))
    pg.evaluate("(function(){var e=[...document.querySelectorAll('h2,h3,details,.finding,article')].find(x=>/設立|根拠|直し方/.test(x.innerText));if(e)e.scrollIntoView({block:'start'});window.scrollBy(0,-20)})()"); pg.wait_for_timeout(400); pg.screenshot(path=out("detail"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close(); return result_url
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ru = shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"), ru)
        b.close()
finally:
    srv.terminate(); shutil.rmtree(tmp.parent)
print("ok")
