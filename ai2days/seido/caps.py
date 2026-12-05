#!/usr/bin/env python3
"""第34弾 Kurage 経営者の制度カレンダー（kseidocal）の画面を撮る（2026-12-05）。
画面は公開している kurage.exbridge.jp/kseidocal.php/ で、架空の会社の条件（従業員21〜35人・パートあり・外注なし・お客さま対応あり）を選んだところと、項目のページ（社会保険の適用拡大）。
AI の窓口（kseidocal_mcp.php）は同じ条件で呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/seido"
KW = Path("/home/kojima/work/kseidocal")
DEMO = "https://kurage.exbridge.jp/kseidocal.php/"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "kseidocal_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
cal = call("seido_calendar", {"employees": 25, "has_subcontracting": False})
it = call("seido_item", {"slug": "shaho-kibo"})
up = [x for x in cal["items"] if x.get("days_left")]
print("mcp", len(cal["items"]), len(up), it["kokkai"]["total_speeches"])
lines = [("c", "seido_calendar（従業員25人・パートあり・外注なし）"), ("r", f"関係する制度の変更 {len(cal['items'])}件・これから {len(up)}件")]
lines += [("r", f"{x['date']}  {x['status']:　<8} {x['name'][:30]}") for x in cal["items"][-5:]]
lines += [("c", "seido_item（社会保険の適用拡大）"), ("r", "21〜35人は " + it["dates_by_employees"]["21"] + " から・" + it["todo"][1][:34] + "…")]
if it["kokkai"]["latest"]:
    k = it["kokkai"]["latest"][0]; lines += [("r", f"国会の直近の議論：{k['date']} {k['house']}{k['meeting']}（{k['speaker']}）")]
lines += [("n", "※ 画面と同じ項目を読むだけ。入力は保存しない。日付は省庁の公式ページで確認（会社は架空）")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kseidocal_mcp.php）を呼んだ結果 — 架空の会社の条件</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def to(pg, js, up=20):
    pg.evaluate(f"""()=>{{const h={js};if(h){{h.scrollIntoView();window.scrollBy(0,-{up})}}}}"""); pg.wait_for_timeout(400)
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(DEMO); pg.wait_for_timeout(1200)
    pg.select_option("#size", "21")
    for cid, v in (("part", True), ("sub", False), ("face", True), ("inv2", False)):
        pg.set_checked(f"#{cid}", v)
    pg.wait_for_timeout(400); to(pg, "document.querySelector('#size')", 120); pg.screenshot(path=out("top"))
    to(pg, "document.querySelector('#tl li.hit:nth-last-child(3)') || document.querySelector('#tl')", 30); pg.screenshot(path=out("timeline"))
    pg.goto(DEMO + "i/shaho-kibo/"); pg.wait_for_timeout(1500); pg.screenshot(path=out("item"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
