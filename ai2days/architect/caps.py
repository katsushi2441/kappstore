#!/usr/bin/env python3
"""第22弾 Kurage Architect（karchitect）の画面を撮る（2026-12-05）。
本番の DB には触らない。空の DB に架空の要件定義を1件入れ（seed.py）、別ポートでバックエンドを立て、
karchitect.php を手元の PHP で動かして撮る（Xログインは手元だけの身代わりで通す）。
設計の画面・要件の画面・AI の窓口（karchitect_mcp.php）で未決事項と要件を読んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, socket, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/architect"
KA = Path("/home/kojima/work/karchitect"); PY = str(KA / ".venv/bin/python")
OWNER = "demo_2days"
def free_ports(n):
    out = []
    for p in range(18300, 18400):
        if subprocess.run(f"ss -ltn | grep -q ':{p} '", shell=True).returncode != 0: out.append(p)
        if len(out) == n: return out
T = Path(tempfile.mkdtemp()); DB = T / "karchitect.db"
itok = secrets.token_hex(24); mtok = secrets.token_hex(32)
env = dict(os.environ, KARCHITECT_DB=str(DB), KARCHITECT_INTERNAL_TOKEN=itok, KARCHITECT_RQDB4AI_URL="")
pid = subprocess.run([PY, str(HERE / "seed.py"), OWNER], env=env, capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
bport, wport = free_ports(2)
api = subprocess.Popen([str(KA / ".venv/bin/uvicorn"), "app.main:app", "--host", "127.0.0.1", "--port", str(bport)], cwd=KA, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
W = T / "web"; (W / "assets").mkdir(parents=True); (W / "karchitect_data").mkdir()
for f in ("karchitect.php", "karchitect_billing.php", "karchitect_mcp.php"): shutil.copy(KA / "public" / f, W)
shutil.copy(KA / "static/index.html", W / "karchitect_app.html")
shutil.copy(KA / "static/styles.css", W / "assets/karchitect.css"); shutil.copy(KA / "static/app.js", W / "assets/karchitect.js")
shutil.copy(KA / "static/vendor/mermaid.min.js", W / "assets/karchitect-mermaid.min.js")
(W / "images").mkdir(); shutil.copy("/home/kojima/work/klogogen/landing/assets/kurage_avatar_face.webp", W / "images")
(W / "config.php").write_text("<?php\n", encoding="utf-8")
(W / "auth_common.php").write_text(f"""<?php
// 撮影用の身代わり（本番は url2ai の X ログイン）
session_start();
function url2ai_auth_bootstrap() {{ return array('logged_in' => true, 'session_user' => '{OWNER}'); }}
function url2ai_auth_login_url($r) {{ return $r; }}
function url2ai_auth_logout_url($r) {{ return $r; }}
""", encoding="utf-8")
(W / "karchitect_config.php").write_text(f"""<?php
define('KARCHITECT_API_BASE', 'http://127.0.0.1:{bport}');
define('KARCHITECT_API_TOKEN', '{itok}');
define('KARCHITECT_API_TIMEOUT', 60);
define('KARCHITECT_MCP_TOKEN', '{mtok}');
define('KARCHITECT_MCP_USER', '{OWNER}');
""", encoding="utf-8")
web = subprocess.Popen(["php", "-S", f"127.0.0.1:{wport}", "-t", str(W)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
BASE = f"http://127.0.0.1:{wport}/karchitect.php"; time.sleep(3)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    e = dict(os.environ, KARCHITECT_URL=BASE, KARCHITECT_TOKEN=mtok, KARCHITECT_AGENT="Claude")
    out = subprocess.run(["php", str(W / "karchitect_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=e).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    # 閉じている／合言葉違いの確認
    import urllib.request, urllib.error
    def raw(tok):
        rq = urllib.request.Request(BASE + "?api=mcp", data=b'{"cmd":"projects"}', headers={"X-KArchitect-MCP-Token": tok, "Content-Type": "application/json"})
        try: return urllib.request.urlopen(rq).status
        except urllib.error.HTTPError as e: return e.code
    assert raw("x" * 64) == 401, "bad token"
    projs = call("arch_projects", {}); q = call("arch_questions", {"project_id": pid}); pr = call("arch_project", {"project_id": pid})
    print("mcp", projs, len(q["open_questions"]), len(pr["functional_requirements"]))
    lines = [("c", "arch_projects（設計の一覧）")] + [("r", f"{p['name']}  段階 {p['stage']}・埋まり具合 {p['completeness']}%") for p in projs]
    lines += [("c", "arch_questions（まだ決まっていないこと）")]
    lines += [("r", f"[{x['importance']}] {x['question'][:46]}") for x in q["open_questions"][:4]]
    lines += [("c", "arch_project（機能要件）")] + [("r", f"{f['id']} {f['title']}（{f['priority']}・{f['status']}）") for f in pr["functional_requirements"]]
    lines += [("n", "※ 読むだけ。要件の書き換え・設計書の出力はできない（会社と設計は架空）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（karchitect_mcp.php）を呼んだ結果 — 架空の会社の設計</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(BASE); pg.wait_for_timeout(2500)
        pg.screenshot(path=out("chat"))
        pg.click("button[data-tab=questions]"); pg.wait_for_timeout(700); pg.screenshot(path=out("questions"))
        pg.click("button[data-tab=requirements]"); pg.wait_for_timeout(700); pg.screenshot(path=out("requirements"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    web.terminate(); api.terminate(); shutil.rmtree(T)
print("ok")
