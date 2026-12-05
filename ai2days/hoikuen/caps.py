#!/usr/bin/env python3
"""第41弾 Kurage 勤怠 保育園版（kkintai-hoiku）の画面を撮る（2026-12-05）。
公開デモ proto.exbridge.jp/kkintai-hoiku/ と同じ見本データ（scripts/seed_demo.php が作る架空の保育園・クラス6・職員13人）を手元に立てて撮る
（デモはログインが要るため。データと画面はデモと同じもの）。合言葉は撮るたびに作って捨てる。
画面はシフト表（予定での配置判定）、配置判定（15分ごと・不足の出る日）、月次の不足の一覧と充足率。AI の窓口（kkintai_hoiku_mcp.php）は同じデータを読んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, secrets, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/hoikuen"
KW = Path("/home/kojima/work/kkintai-hoiku")
tmp = Path(tempfile.mkdtemp()); shutil.copy(KW / "public/kkintai_hoiku.php", tmp); shutil.copytree(KW / "public/kkintai_hoiku_assets", tmp / "kkintai_hoiku_assets"); (tmp / "kkintai_hoiku_data").mkdir()
pw, tok = secrets.token_hex(8), secrets.token_hex(32)
(tmp / "kkintai_hoiku_config.php").write_text(f"<?php define('KKINTAI_TITLE','Kurage 勤怠 保育園版 デモ'); define('KKINTAI_PASSWORD','{pw}'); define('KKINTAI_KIOSK_TOKEN','{secrets.token_hex(8)}'); define('KKINTAI_DEMO', true); define('KKINTAI_API_TOKEN','{tok}');")
subprocess.run(["php", str(KW / "scripts/seed_demo.php"), f"--data-dir={tmp}/kkintai_hoiku_data"], check=True, capture_output=True)
port = next(p for p in range(18300, 18400) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}"], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
BASE = f"http://127.0.0.1:{port}/kkintai_hoiku.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(KW / "public/kkintai_hoiku_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KKINTAI_URL=BASE, KKINTAI_TOKEN=tok, KKINTAI_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    import datetime as dt
    today = dt.date.today(); prev = (today.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m"); cur = today.strftime("%Y-%m")
    st = call("kh_settings", {}); pm = call("kh_haichi_month", {"month": prev}); sh = call("kh_haichi_month", {"month": cur, "source": "shift"})
    future = [x for x in sh["shortages"] if x["date"] >= today.isoformat()]
    s = st["settings"]
    lines = [("c", "kh_settings（配置基準）"), ("r", f"0歳 {s['ratio_infant']}:1・1〜2歳 {s['ratio_age1_2']}:1・3歳 {s['ratio_age3']}:1・4〜5歳 {s['ratio_age4_5']}:1・最低 {s['min_staff']}人（省令第33条第2項の既定値）")]
    lines += [("c", f"kh_haichi_month（{prev}・打刻の実績）"), ("r", f"開所 {pm['days']}日・不足が出た日 {pm['short_days']}日・不足の時間帯 {len(pm['shortages'])}件")]
    lines += [("r", f"{x['date'][5:]}  {x['from']}〜{x['to']}  {x['group']:<6} 児童{x['children']}人 必要{x['required']}人 いた{x['staff']}人") for x in pm["shortages"][:4]]
    lines += [("c", f"kh_haichi_month（{cur}・シフトの予定で先読み）"), ("r", f"これから不足しそうな時間帯 {len(future)}件")]
    lines += [("r", f"{x['date'][5:]}  {x['from']}〜{x['to']}  {x['group']:<6} 必要{x['required']}人 予定{x['staff']}人") for x in future[:3]]
    lines += [("n", "※ 読むだけ。判定は設定された基準どおりの算数（法律の助言ではない）・園と職員は見本")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:30px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:16px 30px;font-size:18px;line-height:1.5;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:9px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:12px;font-size:16px}"""
    body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kkintai_hoiku_mcp.php）を呼んだ結果 — 見本の保育園</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    sday = pm["shortages"][0]["date"]
    print("mcp", pm["short_days"], len(future), sday)
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(BASE + "?p=home"); pg.fill('input[name="kk_pw"]', pw); pg.click("form button"); pg.wait_for_timeout(800)
        pg.goto(BASE + "?p=shift"); pg.wait_for_timeout(800); pg.screenshot(path=out("shift"))
        pg.goto(BASE + f"?p=haichi&d={sday}"); pg.wait_for_timeout(800); pg.screenshot(path=out("haichi"))
        pg.goto(BASE + f"?p=month&m={prev}"); pg.wait_for_timeout(800)
        pg.evaluate("(function(){var e=[...document.querySelectorAll('h2,h3')].find(x=>/不足/.test(x.innerText));if(e){e.scrollIntoView({block:'start'});window.scrollBy(0,-60)}})()"); pg.wait_for_timeout(300); pg.screenshot(path=out("month"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(tmp)
print("ok")
