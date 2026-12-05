#!/usr/bin/env python3
"""第21弾 Kurage HR Post（khrpost）の画面を撮る（2026-12-05）。
公開デモはパスワードを出していないので、製品とデモの設定を手元に写し、デモと同じ種（scripts/seed_demo.php・架空の社員と職）を入れて撮る。
ホーム（職の一覧）・職の画面・AI の窓口（khrpost_mcp.php）で引き継ぎの記録を読んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, socket
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/hrpost"
KV = Path("/home/kojima/work/khrpost")
def free_port():
    for p in range(18300, 18400):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0: return p
T = Path(tempfile.mkdtemp())
for f in ("khrpost.php", "khrpost_mcp.php"): shutil.copy(KV / "public" / f, T)
shutil.copytree(KV / "public/khrpost_assets", T / "khrpost_assets")
tok = secrets.token_hex(32); pw = secrets.token_hex(8)
cfg = (KV / "demo/khrpost_config.php").read_text(encoding="utf-8")
cfg = "\n".join(l for l in cfg.splitlines() if "PASSWORD" not in l) + f"\ndefine('KHP_PASSWORD', '{pw}'); define('KHP_API_TOKEN', '{tok}');\n"
(T / "khrpost_config.php").write_text(cfg, encoding="utf-8")
subprocess.run(["php", str(KV / "scripts/seed_demo.php"), str(T / "khrpost_data")], capture_output=True, check=True)
port = free_port(); BASE = f"http://127.0.0.1:{port}/khrpost.php"
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    env = dict(os.environ, KHP_URL=BASE, KHP_TOKEN=tok, KHP_AGENT="Claude")
    out = subprocess.run(["php", str(T / "khrpost_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=env).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
try:
    vac = call("hr_vacant", {}); ho = call("hr_handover", {"post_id": vac[0]["id"] if vac else 1})
    lines = [("c", "hr_vacant（欠員の職）")] + [("r", f"{p['name']}  {p['status']}  達成率 {p['score']}%・{p['grade']}") for p in vac]
    lines += [("c", f"hr_handover（{ho['name']}・引き継ぎ）")] + [("r", f"任命: {a['who']} {a['from']}〜{a['to']}") for a in ho["assignments"]]
    lines += [("r", f"目標: {d['goal']}（{d['done']}件／{d['target']}）") for d in ho["duties"][:3]]
    lines += [("r", f"{t['on']}  {t['by']}: {(t['done'] or t['todo'])[:40]}") for t in ho["tasks"][:4]]
    lines += [("n", "※ 読むだけ。職・任命・職務・タスクは書き換えられない（社員と職は架空）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（khrpost_mcp.php）を呼んだ結果 — デモと同じ架空のデータ</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(BASE); pg.fill("input[name=password]", pw); pg.press("input[name=password]", "Enter"); pg.wait_for_timeout(1000)
        pg.screenshot(path=out("home"))
        pg.goto(BASE + "?p=post&id=1"); pg.wait_for_timeout(1000); pg.screenshot(path=out("post"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(T)
print("ok", len(vac), len(ho["tasks"]))
