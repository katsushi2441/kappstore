#!/usr/bin/env python3
"""第19弾 Kurage テレアポCRM・SFA（kcallcrm）の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kcallcrm/（架空の会社・人。「佐藤（営業）として試す」で入る）と、
デモ設定の写しで製品の MCP（kcc_mcp.php・デモの種が自動で入る）を実際に呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/teleapo"
URL = "https://proto.exbridge.jp/kcallcrm/"
KV = Path("/home/kojima/work/kcallcrm/public")
T = Path(tempfile.mkdtemp())
for f in ("kcc_lib.php", "kcc_mcp.php"): shutil.copy(KV / f, T)
(T / "kcc_config.php").write_text("<?php return ['company' => '株式会社エクスブリッジ（デモ）', 'db' => __DIR__ . '/kcc_data/kcallcrm.sqlite', 'idle_min' => 120, 'backup_days' => 30, 'page_size' => 50, 'api_token' => '', 'mcp_user_email' => '', 'demo' => true];\n", encoding="utf-8")
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(T / "kcc_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, cwd=T).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
try:
    lists = call("kcc_lists", {}); rec = call("kcc_recalls", {}); st = call("kcc_stats", {})
finally:
    shutil.rmtree(T)
(HERE / "caps" / "mcp_raw.json").write_text(json.dumps({"lists": lists, "recalls": rec, "stats": st}, ensure_ascii=False, indent=1), encoding="utf-8")
lines = [("c", "kcc_recalls（今日までに期限の来た再コール）")] + [("r", f"{t['next_call']}  {t['company']} {t['contact']} 様  担当 {t['assignee']}") for t in list({t["company"]: t for t in rec["targets"]}.values())[:4]]
lines += [("c", f"kcc_stats（{st['from']}〜{st['to']}）"), ("r", f"架電 {st['total']['calls']}件・通話 {st['total']['talked']}件・アポ {st['total']['appo']}件")]
lines += [("r", f"{u['user']}  架電 {u['calls']}・通話 {u['talked']}・アポ {u['appo']}（アポ率 {round(100 * u['appo'] / u['calls']) if u['calls'] else 0}%）") for u in st["users"]]
lines += [("c", "kcc_lists（架電リスト）")] + [("r", f"{l['name']}（{l['total']}件）  " + "・".join(f"{k} {v}" for k, v in l["counts"].items())) for l in lists["lists"][:3]]
lines += [("n", "※ AI ができるのは、読むことと、架電の結果を記録することまで。架電先や顧客の書き換え・削除はできない（会社・人は架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; 製品の MCP（kcc_mcp.php）を呼んだ結果 — デモと同じ架空のデータ</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(URL + "?p=login"); pg.get_by_text("佐藤（営業） として試す").first.click(); pg.wait_for_timeout(1500)
    pg.goto(URL + "?p=home"); pg.wait_for_timeout(1000); pg.screenshot(path=out("home"))
    pg.goto(URL + "?p=call"); pg.wait_for_timeout(1200); pg.screenshot(path=out("call"))
    pg.goto(URL + "?p=deals"); pg.wait_for_timeout(1200); pg.screenshot(path=out("deals"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
