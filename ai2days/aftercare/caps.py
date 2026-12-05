#!/usr/bin/env python3
"""第45弾 Kurage AfterCare Navi（kacnavi）の画面を撮る（2026-12-05）。
公開版 kurage.exbridge.jp/kacnavi.php/ で、見本の状況（後期高齢者医療・年金・世帯主・持ち家）をえらんで撮る。
画面は状況のえらび方・当てはまる手続き（期限の順）・死亡届の詳細（根拠の条文）。AI の窓口（kacnavi_mcp.php）は同じ状況で aftercare_check と aftercare_procedure を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/aftercare"
B = "https://kurage.exbridge.jp/kacnavi.php"
MCP = "/home/kojima/work/kacnavi/php/kacnavi_mcp.php"
SEL = "kouki,nenkin,setainushi,fudosan"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", MCP], input="\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + "\n", capture_output=True, text=True).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
ck = call("aftercare_check", {"text": "75歳の父。後期高齢者医療で、年金をもらっていた。世帯主で、持ち家がある"})
pr = call("aftercare_procedure", {"id": "shibo-todoke"})
lines = [("c", "aftercare_check（75歳の父・後期高齢者医療・年金・世帯主・持ち家）"), ("r", f"拾った状況 {'・'.join(ck['conditions'])} → 当てはまる手続き {ck['count']}件（全48件から）")]
for p in ck["procedures"][1:7]:
    lines.append(("r", f"{p['when']:<8} {p['name'][:18]:<18} {p['deadline'][:16]}{'  ※出さなくてよい場合あり' if p['maybe_unneeded'] else ''}"))
law = pr["law"][0]
lines += [("c", "aftercare_procedure（死亡届）"), ("r", f"期限 {pr['deadline']}・数え始める日 {pr['count_from']}"),
          ("r", f"根拠 {law['law']} {law['article']}「{law['text'][:44]}…」"),
          ("n", "※ 読むだけ。期限は e-Gov法令検索の条文で確かめたもの（AI は書き換えない）・法律・税務の助言ではない")]
CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1260px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kacnavi_mcp.php）を呼んだ結果 — 見本の状況</div><div class="body">{body}</div></div></body></html>'
tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
def shoot(b, vp, scale, out):
    ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
    pg.goto(B + "/"); pg.wait_for_load_state("networkidle")
    pg.evaluate("(sel)=>{document.querySelectorAll('form.panel details').forEach(d=>d.open=true);sel.split(',').forEach(v=>{var e=document.querySelector('input[value=\"'+v+'\"]');if(e){e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}})}", SEL)
    pg.evaluate("()=>{var e=document.querySelector('form.panel');e.scrollIntoView({block:'start'});window.scrollBy(0,-20)}"); pg.wait_for_timeout(300); pg.screenshot(path=out("select"))
    pg.goto(B + "/?c=" + SEL); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{var e=[...document.querySelectorAll('h2')].find(x=>/まず7日以内/.test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,-90)}}"); pg.wait_for_timeout(300); pg.screenshot(path=out("result"))
    pg.goto(B + "/p/shibo-todoke"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{var e=[...document.querySelectorAll('h3')].find(x=>/持っていく/.test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,-260)}}"); pg.wait_for_timeout(300); pg.screenshot(path=out("detail"))
    pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
    shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
    b.close()
print("ok")
