#!/usr/bin/env python3
"""第16弾 Kurage Vibe Groupware の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kvgw/（架空の会社・営業課長 A-002 でログイン）と、
デモと同じ種データを手元に立て、AI の窓口（kvgw_mcp.php）を実際に呼んだ結果（端末風の画面にする）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, socket
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/groupware"
URL = "https://proto.exbridge.jp/kvgw/kvgwc.php"
KV = Path("/home/kojima/work/kvgw")

# --- 手元に種データで立てて、ブリッジ経由で AI の窓口を呼ぶ ---
def free_port():
    for p in range(18300, 18400):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0: return p
T = Path(tempfile.mkdtemp()); (T / "apps").mkdir()
for f in (KV / "public").glob("*.php"): shutil.copy(f, T)
for f in (KV / "public/apps").glob("*.php"): shutil.copy(f, T / "apps")
shutil.copy(KV / "demo/kvgwc_config.php", T)
tok = secrets.token_hex(32)
with open(T / "kvgwc_config.php", "a") as fh: fh.write(f"\nfunction kvgw_api_tokens() {{ return array('{tok}' => 'A-002'); }}\n")
subprocess.run(["php", str(KV / "scripts/seed_demo.php"), str(T / "kvgwc_data")], capture_output=True, check=True)
port = free_port(); srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    env = dict(os.environ, KVGW_URL=f"http://127.0.0.1:{port}/kvgwc.php", KVGW_TOKEN=tok, KVGW_AGENT="Claude")
    out = subprocess.run(["php", str(T / "kvgw_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=env).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
try:
    d0 = time.strftime("%Y-%m-%d"); d1 = time.strftime("%Y-%m-%d", time.localtime(time.time() + 3 * 86400))
    res = call("gw_reservations", {"from": d0, "to": d1})
    wf = call("gw_workflow", {"view": "todo"})
    td = call("gw_todos", {"filter": "asked"})
finally:
    srv.terminate(); shutil.rmtree(T)
lines = [("c", "gw_reservations（今日から3日・施設予約）")] + [("r", f"{r['date'][5:]} {r['start']}-{r['end']}  {r['facility']}  {r['title']}（{r['by']}）") for r in res[:6]]
lines += [("c", "gw_workflow（私の承認待ち）")] + [("r", f"No.{w['no']}  {w['form']}「{w['title']}」 申請 {w['from']}") for w in wf[:3]]
lines += [("c", "gw_todos（人に頼んだこと）")] + [("r", f"{t['due'][5:]}まで  {t['title']}（{t['to']}・優先度 {t['priority']}）") for t in td[:3]]
lines += [("n", "※ 読むだけ。送信・予約・承認はできない。呼び出しはサーバーに記録される")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kvgw_mcp.php）を呼んだ結果 — 営業課長 鈴木さんの合言葉・デモと同じ架空のデータ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")

def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL); pg.fill("#lid", "A-002"); pg.fill("#pw", "demo-chief"); pg.press("#pw", "Enter"); pg.wait_for_timeout(1500)
    pg.screenshot(path=out("home"))
    wd = time.localtime(); mon = time.strftime("%Y-%m-%d", time.localtime(time.time() + ((7 - wd.tm_wday) % 7 if wd.tm_wday >= 5 else 0) * 86400))
    pg.goto(URL + f"?m=facility&v=week&d={mon}"); pg.wait_for_timeout(1200); pg.screenshot(path=out("facility"))
    pg.goto(URL + "?m=workflow"); pg.wait_for_timeout(1200); pg.screenshot(path=out("workflow"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok", len(res), len(wf), len(td))
