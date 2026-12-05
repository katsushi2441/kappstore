#!/usr/bin/env python3
"""第49弾 Kurage 陳情・名簿（kchinjomeibo）の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kchinjomeibo/ に「秘書・佐藤」で入り、今日の画面・陳情と相談の板・訪問計画（地図と回る順番）。
デモの氏名・住所・電話・相談はすべて架空（seed_demo）。
AI の窓口（kcm_mcp.php）は、同じデモの種で作ったデータベース（kchinjomeibo/outputs/mcptest/demo.sqlite）に対して呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/chinjo"
B = "https://proto.exbridge.jp/kchinjomeibo/"
REPO = Path("/home/kojima/work/kchinjomeibo")
DB = REPO / "outputs/mcptest/demo.sqlite"
for f in DB.parent.glob("demo.sqlite*"): f.unlink()
subprocess.run(["php", "-r", f'require "{REPO}/public/kcm_lib.php"; $KCM=array_merge($KCM,["demo"=>true,"geocode"=>false,"db"=>"{DB}"]); db();'], check=True)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(REPO / "public/kcm_mcp.php")], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True, env={**os.environ, "KCM_DB": str(DB)}).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
od = call("chinjo_cases", {"overdue": True}); cs = call("chinjo_cases", {"stage": "回答待ち"}); mb = call("meibo_summary", {"no_visit_days": 90}); ev = call("event_summary", {})
lines = [("c", "chinjo_cases（期限を過ぎたもの）"), ("r", f"{od['total']}件:")]
for c in od["items"][:4]:
    lines.append(("r", f"{c['due_status']:<6} {c['title'][:18]:<18} {c['stage']:<6} 担当 {c['owner']}  最後 {c['last_log']['at'] if c['last_log'] else '—'} {c['last_log']['kind'] if c['last_log'] else ''}"))
lines += [("c", "meibo_summary（90日以上訪問していない人）"),
          ("r", f"名簿 {mb['people']}人・直近30日の訪問 {mb['visits_last_30_days']}件"),
          ("r", "  ".join(f"{a['area']} {a['no_visit']}/{a['people']}人" for a in mb["areas"][:6])),
          ("c", "event_summary")]
for e in ev["events"][:2]:
    s = e["status"]; lines.append(("r", f"{e['on_date']} {e['name'][:14]:<14} 案内 {e['invited']}人・出席 {s['出席']}・欠席 {s['欠席']}・返事待ち {s['案内済み']}"))
lines.append(("n", "※ 読むだけ。名簿の人の氏名・住所・電話は返さない。呼んだことは操作の記録に残る（デモの架空データ）"))
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kcm_mcp.php）を呼んだ結果</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B + "?p=login"); pg.wait_for_load_state("networkidle")
    pg.get_by_role("button", name="秘書・佐藤 として試す").click(); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
    pg.goto(B + "?p=home"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400); pg.screenshot(path=out("home"))
    pg.goto(B + "?p=cases"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400); pg.screenshot(path=out("cases"))
    pg.goto(B + "?p=plan&id=1"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(2500); pg.screenshot(path=out("plan"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
