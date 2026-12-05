#!/usr/bin/env python3
"""第26弾 Kurage 切り抜き（kkirinuki）の画面を撮る（2026-12-05）。
画面は公開デモ（proto.exbridge.jp/kkirinuki/・見本は当社の防災AIチャットの実演動画）の、できあがった1本（#job=…）から。
AI の窓口（kkirinuki_mcp.py）は、本番と同じ jobs を写した手元の server.py を呼んだ結果（端末風）。
  /usr/bin/python3 caps.py"""
import html, json, os, shutil, subprocess, tempfile, time, secrets, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/kirinuki"
KK = Path("/home/kojima/work/kkirinuki")
JOB = "20261122-024952-8fa3e5"
DEMO = "https://proto.exbridge.jp/kkirinuki/"
port = next(p for p in range(18300, 18400) if subprocess.run(f"ss -ltn | grep -q ':{p} '", shell=True).returncode != 0)
T = Path(tempfile.mkdtemp()); shutil.copytree(KK / "outputs/jobs" / JOB, T / JOB)
tok = secrets.token_hex(32)
srv = subprocess.Popen([str(KK / ".venv/bin/python"), "-m", "uvicorn", "app.server:app", "--port", str(port)], cwd=KK,
                       env=dict(os.environ, KKIRINUKI_JOBS=str(T), KKIRINUKI_MCP_TOKEN=tok), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def call(name, args):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}]
    out = subprocess.run(["python3", str(KK / "kkirinuki_mcp.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                         env=dict(os.environ, KKIRINUKI_URL=f"http://127.0.0.1:{port}", KKIRINUKI_TOKEN=tok, KKIRINUKI_AGENT="Claude")).stdout
    r = json.loads(out.splitlines()[1])["result"]
    if r.get("isError"): raise SystemExit(f"{name}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])
try:
    for _ in range(30):
        try: urllib.request.urlopen(f"http://127.0.0.1:{port}/"); break
        except OSError: time.sleep(0.5)
    jobs = call("kk_jobs", {}); j = call("kk_job", {"id": JOB}); tr = call("kk_transcript", {"id": JOB})
    print("mcp", len(jobs), len(j["digest"]), len(tr))
    mmss = lambda s: f"{int(s)//60}:{int(s)%60:02d}"
    lines = [("c", "kk_jobs（受け付けた動画）"), ("r", f"{jobs[0]['id']}  {jobs[0]['status']}  ダイジェスト {jobs[0]['result_seconds']['digest']}秒・ショート {jobs[0]['result_seconds']['short']}秒")]
    lines += [("c", "kk_job（AI が選んだ場所と見出し）")]
    lines += [("r", f"{mmss(d['start'])}〜{mmss(d['end'])}  「{d['title']}」 {d['text'][:22]}…") for d in j["digest"]]
    lines += [("r", "ショートのタイトル: " + j["short"]["title"].replace("\\n", " "))]
    lines += [("c", f"kk_transcript（文字起こし {len(tr)}行・時刻つき）")]
    lines += [("n", "※ 読むだけ。動画を受け付ける・作り直す・消すことはできない。送り手の IP は返さない（見本は当社の実演動画）")]
    CSS = """body{margin:0;background:#1e1f24;font-family:"Noto Sans Mono CJK JP",monospace;color:#e6e6e6}
.win{margin:40px auto 0;width:1240px;background:#1a1b20;border:1px solid #3a3b42;border-radius:14px;overflow:hidden}
.bar{height:38px;background:#2a2b31;display:flex;align-items:center;padding:0 16px;gap:8px;color:#9aa0aa;font-size:16px}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block}.body{padding:18px 30px;font-size:19px;line-height:1.55;white-space:pre-wrap}
.c{color:#8fd3a0;margin-top:10px}.c:before{content:"AI → ";color:#d97757}.r{color:#d6dae2;padding-left:2em}.n{color:#9aa0aa;margin-top:14px;font-size:17px}"""
    body = "".join(f'<div class="{k}">{html.escape(t)}</div>' for k, t in lines)
    page = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="win"><div class="bar"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span>&nbsp; AI の窓口（kkirinuki_mcp.py）を呼んだ結果 — 見本の動画の1本</div><div class="body">{body}</div></div></body></html>'
    tf = HERE / "caps" / "ai.html"; tf.write_text(page, encoding="utf-8")
    def shoot(b, vp, scale, out):
        ctx = b.new_context(viewport=vp, device_scale_factor=scale); pg = ctx.new_page()
        pg.goto(DEMO); pg.wait_for_timeout(2500); pg.screenshot(path=out("top"))
        pg.goto(DEMO + "#job=" + JOB); pg.reload(); pg.wait_for_timeout(5000)
        pg.evaluate("""()=>{const v=[...document.querySelectorAll('video')];if(v[0])v[0].currentTime=12;if(v[1])v[1].currentTime=3;}""")
        pg.wait_for_timeout(2500)
        pg.evaluate("""()=>{const h=[...document.querySelectorAll('h2,h3,b,strong,div')].find(e=>e.textContent.trim()==='できあがり');(h||document.body).scrollIntoView();window.scrollBy(0,-20)}""")
        pg.wait_for_timeout(600); pg.screenshot(path=out("result"))
        pg.evaluate("""()=>{const h=[...document.querySelectorAll('h2,h3,b,strong,div')].find(e=>e.textContent.trim()==='選んだ場所とテロップを直す');(h||document.body).scrollIntoView();window.scrollBy(0,-20)}""")
        pg.wait_for_timeout(600); pg.screenshot(path=out("edit"))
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
