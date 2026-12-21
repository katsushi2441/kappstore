#!/usr/bin/env python3
"""X-Direct Kurage 保守サービス（https://kappstore.exbridge.jp/helpdesk/）を置く。

中身は製品 Kurage Help（/home/kojima/work/khelp/helpdesk/）。ここでは kappstore 用の設定
（config.php）を作り、FTP で置く。サーバーの data/（台帳 SQLite）には触らない。

  /usr/bin/python3 scripts/helpdesk_deploy.py          # 設定を作って確かめるだけ
  /usr/bin/python3 scripts/helpdesk_deploy.py --go     # 置く

- 管理画面のパスワードは /memo/ と同じ（本番の kmemo_config.php からその都度ハッシュを写す。画面には出さない）。
- カード決済は exdirect.net の Kurage Mind と同じ Stripe（本番の exdirect/kv_config.php の $KV_STRIPE を、サーバー上で読む）。
- 振込先は kappstore の注文画面（public/order.php）と同じ口座。
"""
import argparse, ftplib, os, re, subprocess, sys
from pathlib import Path

KHELP = Path("/home/kojima/work/khelp/helpdesk")
# 管理画面のパスワードは /memo/ と同じ。本番の kmemo_config.php からその都度ハッシュを写す（控えは古くなる）
HASH_SRC = "/web/exbridge_jp/memo/kmemo_config.php"
REMOTE = "/web/kappstore_exbridge_jp/helpdesk"
FILES = ["index.php", "order.php", "done.php", "my.php", "admin.php", "api.php", "inc/lib.php", "inc/ui.php", "inc/.htaccess", ".htaccess"]

for line in open("/home/kojima/work/aixec/.env", encoding="utf-8"):
    if "=" in line and not line.startswith("#"):
        k, v = line.rstrip("\n").split("=", 1); os.environ.setdefault(k, v.strip().strip('"').strip("'"))
ap = argparse.ArgumentParser(); ap.add_argument("--go", action="store_true"); a = ap.parse_args()

tok = os.environ.get("KHELP_API_TOKEN", "")
if not re.fullmatch(r"[0-9a-f]{48}", tok):
    sys.exit("aixec/.env の KHELP_API_TOKEN が無い（vibe から時間を足す入口の合言葉）")
import io as _io
_f = ftplib.FTP(); _f.encoding = "utf-8"
_f.connect(os.environ["FTP_HOST"], 21, timeout=60); _f.login(os.environ["FTP_USER"], os.environ["FTP_PASS"])
_b = _io.BytesIO(); _f.retrbinary("RETR " + HASH_SRC, _b.write); _f.quit()
m = re.search(r"\$2y\$\d\d\$[./A-Za-z0-9]{53}", _b.getvalue().decode("utf-8", "replace"))
if not m:
    sys.exit("管理画面のパスワードのハッシュが見つからない")

config = """<?php
// kappstore.exbridge.jp/helpdesk/ の設定（scripts/helpdesk_deploy.py が作る。手で直さない）
define('KHELP_SITE', 'https://kappstore.exbridge.jp');
define('KHELP_BASE', '/helpdesk');
define('KHELP_SERVICE_NAME', 'X-Direct Kurage 保守サービス');
define('KHELP_OPERATOR', '株式会社エクスブリッジ');
define('KHELP_HOURS_PER_TICKET', 10);
define('KHELP_TICKET_PRICE', 100000);
define('KHELP_UNIT_MIN', 60);
define('KHELP_ADMIN_HASH', '%(hash)s');
define('KHELP_ADMIN_EMAILS', 'info@exbridge.jp');
define('KHELP_API_TOKEN', '%(tok)s');   // vibe（kurage.exbridge.jp）の保守の注文から時間を足す入口
define('KHELP_MAIL_FROM', 'info@exbridge.jp');
define('KHELP_KV_CONFIG', dirname(__DIR__, 2) . '/exbridge_jp/exdirect/kv_config.php');
define('KHELP_BANK', [
    ['金融機関', '三井住友銀行 上前津支店'],
    ['口座', '普通 7312531'],
    ['口座名義', 'カ）エクスブリッジ（株式会社エクスブリッジ）'],
]);
define('KHELP_LEGAL_URL', 'https://kurage.exbridge.jp/tokusho.php');
define('KHELP_TERMS_URL', 'https://kurage.exbridge.jp/terms.html');
define('KHELP_LOGO', 'https://kappstore.exbridge.jp/assets/kurage-face-192.webp');
define('KHELP_OG_IMAGE', 'https://kappstore.exbridge.jp/helpdesk/ogp.png');
define('KHELP_NAV', [['Kurage App Store', 'https://kappstore.exbridge.jp/#ref=helpdesk'], ['お問い合わせ', 'https://exbridge.jp/contact.php#ref=helpdesk']]);
define('KHELP_FOOTER_HTML', '<p>X-Direct Kurage 保守サービス — 運営 <a href="https://exbridge.jp/profile.html#ref=helpdesk">株式会社エクスブリッジ</a>（名古屋市瑞穂区）</p>');
define('KHELP_EXTRA_HEAD', "<script>(function(){var s=document.createElement('script');s.src='https://kappstore.exbridge.jp/simpletrack.php?url='+encodeURIComponent(location.href)+'&ref='+encodeURIComponent(document.referrer);document.head.appendChild(s)})();</script>");
define('KHELP_EXTERNAL_ORDER_NOTE', 'ご紹介の販売店さまを通じたお客様のチケットは、こちらの注文ページで承ります。𝕏 のアカウントでログインし、このページと同じメールアドレスでご注文ください。ご入金の確認後、残り時間に足されます。');
""" % {"hash": m.group(0), "tok": tok}
# 紹介元（販売代理店）のあるお客様のチケットは kurage 側の注文ページへ送る（2026-12-21）。決まりは helpdesk_order_hook.php
hook = (Path(__file__).resolve().parent / "helpdesk_order_hook.php").read_text(encoding="utf-8")
assert hook.startswith("<?php\n")
config += "\n" + hook[len("<?php\n"):]
cfg = KHELP / "config.php"
cfg.write_text(config); cfg.chmod(0o600)

for f in FILES + ["config.php"]:
    if f.endswith(".php"):
        r = subprocess.run(["php", "-l", str(KHELP / f)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"php -l で止める: {f}\n{r.stdout}{r.stderr}")
# OGP は自社の保守サービスのもの（製品の repo には入れない）
OGP = Path("/home/kojima/work/khelp-sales/ogp/helpdesk.png")
extra = ["ogp.png"]
print("置くもの:", ", ".join(FILES + ["config.php"] + extra))
print("触らないもの: data/（台帳）")
if not a.go:
    print("--go が無いので置いていない"); sys.exit(0)

f = ftplib.FTP(); f.encoding = "utf-8"
f.connect(os.environ["FTP_HOST"], 21, timeout=60); f.login(os.environ["FTP_USER"], os.environ["FTP_PASS"])
for d in (REMOTE, REMOTE + "/inc"):
    try: f.mkd(d)
    except ftplib.error_perm: pass
for name in FILES + ["config.php"] + extra:
    with open(OGP if name == "ogp.png" else KHELP / name, "rb") as fp:
        f.storbinary(f"STOR {REMOTE}/{name}.new", fp)
    f.rename(f"{REMOTE}/{name}.new", f"{REMOTE}/{name}")
    print("up:", name)
f.quit()
print("published: https://kappstore.exbridge.jp/helpdesk/")
