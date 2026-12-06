"""proto.exbridge.jp の公開デモ（EspoCRM・FreeScout・Krayin。ログインは公開ページに載っている demo 用）を撮る（2026-12-06）。
出力は各プロジェクトの outputs/shots_demo/。"""
import os, sys
from playwright.sync_api import sync_playwright
P = "https://proto.exbridge.jp"
which = sys.argv[1:] or ["espocrm", "freescout", "krayin"]
def outdir(n):
    d = f"/home/kojima/work/{ {'espocrm':'espocrm','freescout':'freescout','krayin':'krayin-kit'}[n] }/outputs/shots_demo/"
    os.makedirs(d, exist_ok=True); return d
with sync_playwright() as p:
    b = p.chromium.launch()
    def page():
        return b.new_page(viewport={"width": 1280, "height": 900}, locale="ja-JP")
    if "espocrm" in which:
        O = outdir("espocrm"); pg = page(); pg.goto(P + "/espocrm/"); pg.wait_for_timeout(4000)
        pg.fill("#field-userName", "demo"); pg.fill("#field-password", "demo2026"); pg.click("#btn-login"); pg.wait_for_timeout(6000)
        pg.screenshot(path=O + "home.png")
        for name, h in [("calls", "#Call"), ("accounts", "#Account"), ("leads", "#Lead"), ("opps", "#Opportunity"), ("opps_kanban", "#Opportunity/list/mode=kanban")]:
            pg.goto(P + "/espocrm/" + h); pg.wait_for_timeout(4500); pg.screenshot(path=O + name + ".png")
        pg.goto(P + "/espocrm/#Call"); pg.wait_for_timeout(4000)
        a = pg.query_selector("a.link[data-id]") or pg.query_selector("td a[href*='#Call/view']")
        if a:
            a.click(); pg.wait_for_timeout(4500); pg.screenshot(path=O + "call_detail.png")
        pg.close()
    if "freescout" in which:
        O = outdir("freescout"); pg = page(); pg.goto(P + "/freescout/login"); pg.wait_for_timeout(3000)
        pg.fill("input[name=email]", "demo@exbridge.jp"); pg.fill("input[name=password]", "demo2026"); pg.keyboard.press("Enter"); pg.wait_for_timeout(5000)
        pg.screenshot(path=O + "dashboard.png")
        m = pg.query_selector("a[href*='/mailbox/']")
        if m:
            m.click(); pg.wait_for_timeout(4500); pg.screenshot(path=O + "mailbox.png")
            c = pg.query_selector("a.conv-row-link") or pg.query_selector("tr.conv-row a") or pg.query_selector("a[href*='/conversation/']")
            if c:
                c.click(); pg.wait_for_timeout(4500); pg.screenshot(path=O + "conversation.png")
        pg.close()
    if "krayin" in which:
        O = outdir("krayin"); pg = page(); pg.goto(P + "/krayin/admin/login"); pg.wait_for_timeout(3000)
        pg.fill("input[name=email]", "demo@exbridge.jp"); pg.fill("input[name=password]", "demo2026"); pg.keyboard.press("Enter"); pg.wait_for_timeout(6000)
        pg.screenshot(path=O + "after_login.png")
        for name, u in [("leads", "/krayin/admin/leads"), ("dashboard", "/krayin/admin/dashboard"), ("quotes", "/krayin/admin/quotes"), ("contacts", "/krayin/admin/contacts/persons"), ("activities", "/krayin/admin/activities")]:
            pg.goto(P + u); pg.wait_for_timeout(5000); pg.screenshot(path=O + name + ".png")
        pg.goto(P + "/krayin/admin/leads"); pg.wait_for_timeout(5000)
        a = pg.query_selector("a[href*='/admin/leads/view/']")
        if a:
            a.click(); pg.wait_for_timeout(5000); pg.screenshot(path=O + "lead_view.png")
        pg.close()
    b.close()
print("done")
