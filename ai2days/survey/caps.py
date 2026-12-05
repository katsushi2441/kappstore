#!/usr/bin/env python3
"""第25弾 Kurage お客様アンケート（kanketo）の画面を撮る（2026-12-05）。
お客様の画面と集計の画面は公開デモ（proto.exbridge.jp/kanketo/・架空のお店・管理画面の合言葉 demo は公開済み）から。
AI の窓口（kanketo_mcp.php）は、デモと同じ設定と見本のデータで手元に写して呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, re, shutil, subprocess, tempfile, time, secrets, urllib.request, urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/survey"
KA = Path("/home/kojima/work/kanketo")
DEMO = "https://proto.exbridge.jp/kanketo/kanketo.php"
port = next(p for p in range(18300, 18400) if subprocess.run(f"ss -ltn | grep -q ':{p} '", shell=True).returncode != 0)
T = Path(tempfile.mkdtemp()); shutil.copy(KA / "public/kanketo.php", T); shutil.copy(KA / "public/kanketo_mcp.php", T)
tok = secrets.token_hex(32)
cfg = (KA / "demo/kanketo_config.php").read_text(encoding="utf-8").replace("__KA_API_KEY__", "")
cfg = re.sub(r"define\('KA_API_BASE'.*\n", "define('KA_API_BASE', '');\n", cfg) + f"\ndefine('KA_API_TOKEN', '{tok}');\n"
(T / "kanketo_config.php").write_text(cfg, encoding="utf-8")
srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
BASE = f"http://127.0.0.1:{port}/kanketo.php"
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["php", str(T / "kanketo_mcp.php")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KA_URL=BASE, KA_TOKEN=tok, KA_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
def raw(t):
    rq = urllib.request.Request(BASE + "?api=mcp", data=b'{"cmd":"stats"}', headers={"X-KA-Token": t})
    try: return urllib.request.urlopen(rq).status
    except urllib.error.HTTPError as e: return e.code
try:
    urllib.request.urlopen(BASE).read()   # 見本のデータを入れる
    assert raw("x" * 64) == 401
    st = call("survey_stats", {"period": "all"}); low = call("survey_low", {"period": "all", "limit": 3}); sm = call("survey_summary", {})
    print("mcp", st["answers"], st["overall_average"], st["low_score"], len(low["rows"]), sm.get("text") is None)
    lines = [("c", "survey_stats（すべての期間）"), ("r", f"回答 {st['answers']}件・総合の平均 {st['overall_average']}・低い評価（{st['low_score_is']}）{st['low_score']}件")]
    lines += [("r", "席・担当ごとの平均: " + "・".join(f"{k} {v['average']}" for k, v in list(st["by_spot"].items())[:4]))]
    lines += [("c", "survey_low（低い評価の回答・新しい順）")]
    lines += [("r", f"★{x['stars']} {x['spot']}（{x['language']}）{x['comment'][:30]}") for x in low["rows"]]
    lines += [("n", "※ 読むだけ。回答は名前も連絡先も持っていない。削除・設定の変更・メールはできない（お店とデータは架空）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kanketo_mcp.php）を呼んだ結果 — デモと同じ架空のお店</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(DEMO + "?s=t1"); pg.wait_for_timeout(1500); pg.screenshot(path=out("survey"))
        pg.goto(DEMO + "?p=admin"); pg.fill("input[name=password]", "demo"); pg.press("input[name=password]", "Enter"); pg.wait_for_timeout(1200)
        pg.goto(DEMO + "?p=stats&period=all"); pg.wait_for_timeout(1500); pg.screenshot(path=out("stats"))
        pg.goto(DEMO + "?p=admin"); pg.wait_for_timeout(1200); pg.screenshot(path=out("admin"))
        pg.goto(f"file://{tf}"); pg.wait_for_timeout(400); pg.screenshot(path=out("ai"))
        ctx.close()
    with sync_playwright() as p:
        b = p.chromium.launch()
        shoot(b, {"width": 1366, "height": 768}, 1, lambda n: str(LP / f"{n}.png"))
        shoot(b, {"width": 1600, "height": 900}, 1.2, lambda n: str(HERE / "caps" / f"2d-{n}.png"))
        b.close()
finally:
    srv.terminate(); shutil.rmtree(T)
print("ok")
