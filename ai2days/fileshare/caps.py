#!/usr/bin/env python3
"""第17弾 Kurage ファイル共有の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kfileshare/（架空の会社・社員 suzuki でログイン）と、
デモと同じ見本データを手元に立て、AI の窓口（kfileshare_mcp.php）を実際に呼んだ結果（端末風の画面にする）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, socket
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/fileshare"
URL = "https://proto.exbridge.jp/kfileshare/kfileshare.php"
KV = Path("/home/kojima/work/kfileshare")

def free_port():
    for p in range(18300, 18400):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0: return p
T = Path(tempfile.mkdtemp())
for f in ("kfileshare.php", "kfileshare_mcp.php"): shutil.copy(KV / "public" / f, T)
shutil.copytree(KV / "public/kfileshare_assets", T / "kfileshare_assets"); (T / "kfileshare_data").mkdir()
shutil.copytree(KV / "demo/kfileshare_seed", T / "kfileshare_seed")
port = free_port(); tok = secrets.token_hex(32)
cfg = (KV / "demo/kfileshare_config.php").read_text(encoding="utf-8").replace("https://proto.exbridge.jp/kfileshare", f"http://127.0.0.1:{port}")
cfg += f"\ndefine('KFS_ADMIN_PASSWORD', '{secrets.token_hex(8)}'); define('KFS_API_TOKEN', '{tok}');\n"
(T / "kfileshare_config.php").write_text(cfg, encoding="utf-8")
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    env = dict(os.environ, KFS_URL=f"http://127.0.0.1:{port}/kfileshare.php", KFS_TOKEN=tok, KFS_AGENT="Claude")
    out = subprocess.run(["php", str(T / "kfileshare_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=env).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
try:
    import urllib.request; urllib.request.urlopen(f"http://127.0.0.1:{port}/kfileshare.php").read()   # 見本データを入れる
    files = call("fs_files", {"limit": 6}); links = call("fs_links", {}); exp = call("fs_expiring", {"days": 10})
finally:
    srv.terminate(); shutil.rmtree(T)
lines = [("c", "fs_files（新しい順）")] + [("r", f"{f['partner']}  {f['name']}（{f['size']}）  {f['direction']}・DL {f['downloads']}回") for f in files[:5]]
lines += [("c", "fs_links（共有リンクの状態・URL は返さない）")] + [("r", f"{l['partner']}  {l['status']}・{l['mode']}  期限 {l['expires'][:10]}  DL {l['downloads']}  「{l['note']}」") for l in links[:3]]
lines += [("c", "fs_expiring（10日以内に期限）")] + [("r", f"リンク {l['partner']}  期限 {l['expires'][:10]}  「{l['note']}」") for l in exp['links'][:3]]
lines += [("n", "※ 読むだけ。ファイルの中身と共有リンクの URL は渡さない。呼び出しは記録に残る")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kfileshare_mcp.php）を呼んだ結果 — デモと同じ架空のデータ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")

def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL); pg.fill("input[name=login]", "suzuki"); pg.fill("input[name=pw]", "demo2026"); pg.click("button.btn"); pg.wait_for_timeout(1500)
    pg.goto(URL + "?p=partners"); pg.wait_for_timeout(1000); pg.screenshot(path=out("partners"))
    href = pg.locator("a[href*='p=partner&id=']").first.get_attribute("href")
    pg.goto(URL + href[href.index("?"):]); pg.wait_for_timeout(1000); pg.screenshot(path=out("partner"))
    pg.goto(URL + "?p=logs"); pg.wait_for_timeout(1000)
    # 接続元(IP)の列は当社の回線が出るので隠す
    pg.evaluate("""() => { for (const t of document.querySelectorAll('table')) { const hs = [...t.querySelectorAll('tr:first-child th')]; const i = hs.findIndex(h => h.textContent.includes('接続元')); if (i < 0) continue; for (const r of t.querySelectorAll('tr')) { const c = r.children[i]; if (c) c.style.display = 'none'; } } }""")
    pg.screenshot(path=out("logs"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok", len(files), len(links), len(exp["links"]))
