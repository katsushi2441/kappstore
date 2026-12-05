#!/usr/bin/env python3
"""第18弾 Kurage 予約・受付（kreserve）の画面を撮る（2026-12-05）。
公開デモの台帳は来訪者が入れた予約なので撮らない。製品とデモの設定を手元に写し、架空のお客様の予約（seed.py）を入れて撮る。
予約ページ（日の選択）・管理画面（日ごとの予約）・AI の窓口（kreserve_mcp.php）を実際に呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, socket, datetime as dt, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from seed import seed
LP = HERE.parents[1] / "public/assets/2days/reserve"
KV = Path("/home/kojima/work/kreserve")

def free_port():
    for p in range(18300, 18400):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0: return p
T = Path(tempfile.mkdtemp()); (T / "kres_data").mkdir()
for f in (KV / "public").glob("*.php"): shutil.copy(f, T)
shutil.copy(KV / "demo/kreserve_config.php", T)
tok = secrets.token_hex(32)
(T / "tok.php").write_text(f"<?php define('KRES_API_TOKEN', '{tok}');\n")
c = (T / "kreserve_config.php").read_text(encoding="utf-8"); (T / "kreserve_config.php").write_text(c.replace("<?php", "<?php require __DIR__ . '/tok.php';", 1), encoding="utf-8")
conf = json.loads(subprocess.run(["php", "-r", f'require "{T}/kreserve_config.php"; echo json_encode(["s"=>kres_services(),"h"=>kres_hours(),"c"=>kres_closed_days()]);'], capture_output=True, text=True).stdout)
h = conf["h"]
hf = lambda day: None if day.isoformat() in conf["c"] else (h[str((day.weekday() + 1) % 7)] if isinstance(h, dict) else h[(day.weekday() + 1) % 7])
(T / "kres_data/bookings.json").write_text(json.dumps(seed(conf["s"], hf), ensure_ascii=False), encoding="utf-8")
port = free_port(); BASE = f"http://127.0.0.1:{port}"
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    env = dict(os.environ, KRES_URL=f"{BASE}/kreserve_api.php", KRES_TOKEN=tok, KRES_AGENT="Claude")
    out = subprocess.run(["php", str(T / "kreserve_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=env).stdout
    return json.loads(json.loads(out.splitlines()[1])["result"]["content"][0]["text"])
# 営業日を2つ探す（今日から）
days = [dt.date.today() + dt.timedelta(days=i) for i in range(0, 10)]
open_days = [d for d in days if hf(d)]
d1 = open_days[1].isoformat(); d2 = open_days[2].isoformat()
try:
    day = call("rsv_day", {"date": d1}); free = call("rsv_free", {"date": d2, "menu": "cut"}); mon = call("rsv_month", {})
    lines = [("c", f"rsv_day（{d1} の予約）")] + [("r", f"{b['time']}-{b['end']}  {b['menu']}  {b['name']} 様  {b['status']}") for b in day["bookings"][:6]]
    lines += [("c", f"rsv_free（{d2}・カットの空き）"), ("r", "、".join(free["free"]) or "空きなし")]
    lines += [("c", f"rsv_month（{mon['month']}）"), ("r", f"予約 {mon['bookings']}件・キャンセル {mon['cancelled']}件  " + "・".join(f"{k} {v}件" for k, v in mon["by_menu"].items()))]
    lines += [("n", "※ 読むだけ。予約の追加・キャンセルはできない。メールとキャンセル URL は渡さない（架空のお客様）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{c}">{html.escape(t)}</div>' for c, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kreserve_mcp.php）を呼んだ結果 — 架空の予約</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(f"{BASE}/kreserve.php?s=cut"); pg.wait_for_timeout(800); pg.screenshot(path=out("book"))
        pg.goto(f"{BASE}/kreserve_admin.php"); pg.fill("input[name=password]", "demo"); pg.press("input[name=password]", "Enter"); pg.wait_for_timeout(800)
        pg.goto(f"{BASE}/kreserve_admin.php?date={d1}"); pg.wait_for_timeout(800); pg.screenshot(path=out("admin"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(T)
print("ok", d1, len(day["bookings"]), len(free["free"]))
