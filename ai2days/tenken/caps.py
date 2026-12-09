#!/usr/bin/env python3
"""第82弾 Kurage 点検 の画面を公開デモ proto.exbridge.jp/ktenken/ から撮る（2026-12-09）。
  LP 用 → kappstore/public/assets/2days/tenken/*.png（phone.png はスマホの画面3枚を横に並べたもの・ほかは PC 1366×768）
  PV 用（縦長 1080×1920）→ caps/sp-*.png（スマホの画面 432×768×2.5）
カメラの映像の代わりに、設備の QRラベルの動画（ktenken/tests/fake_cam_ok.y4m）を Chrome に流して「QRを撮る」から点検表まで進める。
デモは訪問者ごとの置き場なので、撮影で付けた記録はほかの人には見えない。"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
LP = HERE.parents[1] / "public/assets/2days/tenken"; LP.mkdir(parents=True, exist_ok=True); (HERE / "caps").mkdir(exist_ok=True)
APP = "https://proto.exbridge.jp/ktenken/ktenken.php"
CAM = "/home/kojima/work/ktenken/tests/fake_cam_ok.y4m"
ARGS = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", f"--use-file-for-fake-video-capture={CAM}"]

def phone(p, out):
    """スマホの画面で 一覧 → QRを撮る → 点検表 → 保存 → 一覧 → 記録 を進めて撮る。"""
    b = p.chromium.launch(channel="chrome", args=ARGS)
    ctx = b.new_context(viewport={"width": 432, "height": 768}, device_scale_factor=2.5, locale="ja-JP", is_mobile=True, has_touch=True, permissions=["camera"])
    pg = ctx.new_page()
    hide = "['kurage-partner-bar','kurage-sns-promo'].forEach(function(i){var e=document.getElementById(i); if(e) e.style.display='none'})"
    def shot(n, top=None):
        pg.wait_for_timeout(700); pg.evaluate(hide)
        if top: pg.evaluate(f"(s)=>{{var e=document.querySelector(s); if(e) window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 12)}}", top)
        pg.wait_for_timeout(400); pg.evaluate(hide); pg.screenshot(path=out(n))
    pg.goto(APP); pg.wait_for_load_state("networkidle"); shot("home", ".nums")
    pg.goto(APP + "?p=scan"); pg.wait_for_function("document.getElementById('video').videoWidth>0", timeout=30000); pg.wait_for_timeout(1200); shot("scan", ".cam")
    pg.click("#b-shot"); pg.wait_for_selector("#allok", timeout=40000)
    pg.click("#allok"); pg.click("label[for=i2ng]"); pg.fill("#who", "山田"); pg.fill("#memo", "本体の底にさびがある。交換を手配する。")
    shot("check", "h1")
    pg.click("form button.btn.big"); pg.wait_for_selector(".res", timeout=30000); shot("saved", ".res")
    pg.goto(APP); pg.wait_for_load_state("networkidle"); shot("home2", ".nums")
    pg.goto(APP + "?p=records"); pg.wait_for_load_state("networkidle"); shot("records", "h1")
    pg.goto(APP + "?p=labels"); pg.wait_for_selector(".qrs svg"); shot("labels", ".qrs")
    state = ctx.storage_state(); b.close(); return state

def pc(p, state):
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1366, "height": 768}, locale="ja-JP", storage_state=state); pg = ctx.new_page()
    for n, q, sel in [("home", "", None), ("records", "?p=records", None), ("labels", "?p=labels", ".qrs svg")]:
        pg.goto(APP + q); pg.wait_for_load_state("networkidle")
        if sel: pg.wait_for_selector(sel)
        pg.wait_for_timeout(600); pg.evaluate("['kurage-partner-bar','kurage-sns-promo'].forEach(function(i){var e=document.getElementById(i); if(e) e.style.display='none'})"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(LP / f"{n}.png"))
    b.close()

def ai(p):
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 432, "height": 768}, device_scale_factor=2.5)
    pg.goto((HERE / "caps" / "ai.html").as_uri()); pg.wait_for_timeout(300); pg.screenshot(path=str(HERE / "caps" / "sp-ai.png"))
    pg2 = b.new_page(viewport={"width": 1366, "height": 768}); pg2.goto((HERE / "caps" / "ai.html").as_uri() + "?pc=1"); pg2.wait_for_timeout(300); pg2.screenshot(path=str(LP / "ai.png"))
    b.close()

with sync_playwright() as p:
    state = phone(p, lambda n: str(HERE / "caps" / f"sp-{n}.png"))
    pc(p, state)
    ai(p)
# LP 用：スマホの画面3枚（QRを撮る → 点検表 → 保存）を横に並べる
W, H = 1366, 768; im = Image.new("RGB", (W, H), (238, 244, 246)); ph = 700; pw = round(ph * 1080 / 1920)
gap = (W - pw * 3) // 4
for i, n in enumerate(["scan", "check", "saved"]):
    s = Image.open(HERE / "caps" / f"sp-{n}.png").convert("RGB").resize((pw, ph), Image.LANCZOS)
    x = gap + i * (pw + gap); im.paste((200, 210, 216), (x - 3, (H - ph) // 2 - 3, x + pw + 3, (H - ph) // 2 + ph + 3)); im.paste(s, (x, (H - ph) // 2))
im.save(LP / "phone.png", optimize=True)
print("ok")
