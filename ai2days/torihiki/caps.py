#!/usr/bin/env python3
"""第31弾 Kurage 取引先チェック（ktorihiki）の画面を撮る（2026-12-05）。
画面は公開デモ（kurage.exbridge.jp/ktorihiki.php/）に、名の通った愛知県の会社と、グループ内の合併で解散した会社の一覧を貼った結果（国税庁の公表データ）。
AI の窓口（ktorihiki_mcp.php）は、手元に立てた同じ ktorihiki.php（同じデータベース・合言葉は撮るたびに作って捨てる）を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, secrets, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/torihiki"
KW = Path("/home/kojima/work/ktorihiki")
DEMO = "https://kurage.exbridge.jp/ktorihiki.php/"
LIST = ["トヨタ自動車株式会社", "株式会社デンソー", "中部電力株式会社", "トヨタホームリフォーム株式会社", "4180001056508", "T1000020230006", "名古屋商事"]
# 手元に同じ ktorihiki.php を立てる（ポートは 18300 番台の空きを実測）
tmp = Path(tempfile.mkdtemp()); (tmp / "ktorihiki_data").mkdir()
shutil.copy(KW / "php/ktorihiki.php", tmp); (tmp / "ktorihiki_data/ktorihiki.sqlite").symlink_to(KW / "php/ktorihiki_data/ktorihiki.sqlite")
tok = secrets.token_hex(32); (tmp / "ktorihiki_data/config.php").write_text(f"<?php define('KTH_API_TOKEN','{tok}');")
port = next(p for p in range(18300, 18400) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}"], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "ktorihiki_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KTH_URL=f"http://127.0.0.1:{port}/ktorihiki.php", KTH_TOKEN=tok, KTH_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    info = call("torihiki_info", {}); ck = call("torihiki_check", {"lines": LIST})
finally:
    srv.terminate(); shutil.rmtree(tmp)
print("mcp", info["as_of"], ck["summary"])
sm = ck["summary"]
lines = [("c", "torihiki_info（照合に使うデータ）"), ("r", f"{info['as_of']}時点・愛知県の法人 {info['corporations']:,}社（インボイス登録あり {info['with_invoice']:,}社）")]
lines += [("c", f"torihiki_check（取引先 {len(LIST)}行）"), ("r", f"要注意 {sm['要注意']}・未登録 {sm['インボイス未登録']}・登録あり {sm['登録あり']}・見つからない {sm['見つからない']}")]
for x in ck["rows"]:
    c = x["candidates"][0] if x["candidates"] else None
    w = sum(2 if ord(ch) > 255 else 1 for ch in x["input"])
    t = x["input"] + " " * max(1, 34 - w) + (f"{c['status']}（{c['status_note'][:24]}）" if c else "見つからない")
    if len(x["candidates"]) > 1: t += f"・同名候補{len(x['candidates'])}件"
    lines.append(("r", t))
lines += [("n", "※ 読むだけ。入力した一覧は保存しない。データは国税庁の公表データ（前月末時点）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（ktorihiki_mcp.php）を呼んだ結果 — 国税庁の公表データ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, text, up=20):
    pg.evaluate(f"""()=>{{const h=[...document.querySelectorAll('h2,h3')].find(e=>e.textContent.includes('{text}'));if(h){{h.scrollIntoView();window.scrollBy(0,-{up})}}}}"""); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    pg.evaluate("()=>document.querySelectorAll('script[src*=partner-bar],.partner-bar,#partner-bar').forEach(e=>e.remove())")
    pg.fill("#list", "\n".join(LIST)); pg.evaluate("()=>{const t=document.querySelector('#list');t.style.minHeight='240px';t.scrollTop=0}"); pg.screenshot(path=out("top"))
    pg.click("button.btn"); pg.wait_for_load_state(); pg.wait_for_timeout(1200)
    to(pg, "結果"); pg.screenshot(path=out("result"))
    pg.evaluate("()=>{const t=document.querySelector('.tbl');t.scrollIntoView();window.scrollBy(0,-20)}"); pg.wait_for_timeout(300); pg.screenshot(path=out("table"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
