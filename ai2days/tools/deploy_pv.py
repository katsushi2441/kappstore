#!/usr/bin/env python3
"""2日シリーズの回の PV を公開する（第11弾から共通・2026-12-05・再実行可）。
  /usr/bin/python3 tools/deploy_pv.py <slug>
1) kpvgen/outputs/ai-2days-<slug>-pv-40s/ の mp4 と poster を https://kurage.exbridge.jp/pv/ に
2) kpv 台帳（kpv_data/videos.json）に id=ai-2days-<slug>（page は回のページ）
3) 回の定義（kapp_2days_episodes.php）に 'video' を入れて kappstore に送る
製品ページ（kappstore 台帳）の video_url は触らない。"""
import datetime, ftplib, io, json, os, re, subprocess, sys, urllib.request
slug = sys.argv[1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB = os.path.join(os.path.dirname(HERE), "public")
ep = json.loads(subprocess.check_output(["/usr/bin/php", "-r", f"echo json_encode((require '{PUB}/kapp_2days_episodes.php')['{slug}']);"]))
KPV_ID = f"ai-2days-{slug}"
O = f"/home/kojima/work/kpvgen/outputs/{KPV_ID}-pv-40s"
PV, POSTER = f"{O}/{KPV_ID}-pv-40s.mp4", f"{O}/poster.jpg"
assert os.path.getsize(PV) > 1_000_000 and os.path.exists(POSTER), "PV が無い"
TITLE = f"{ep['short']}を2日で作る — 2日(8時間)でエンジニアと一緒につくる AI業務システム 第{ep['no']}弾（{ep['product']}）"
PAGE = f"https://kappstore.exbridge.jp/{KPV_ID}"
BASE = "https://kurage.exbridge.jp/pv/"; VNAME, PNAME = f"{KPV_ID}-pv-40s.mp4", f"{KPV_ID}-pv-poster.jpg"
WH = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", PV]).decode().strip().split(",")
PORTRAIT = int(WH[1]) > int(WH[0])   # 縦長（12/5〜・YouTube ショートと兼用）
SECS = int(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", PV]).decode())))
for l in open("/home/kojima/work/aixec/.env", encoding="utf-8"):
    if "=" in l and not l.startswith("#"):
        k, v = l.rstrip("\n").split("=", 1); os.environ.setdefault(k, v.strip().strip('"').strip("'"))
f = ftplib.FTP(os.environ["FTP_HOST"], timeout=300); f.login(os.environ["FTP_USER"], os.environ["FTP_PASS"])
f.cwd("/web/kurage_exbridge_jp/pv"); f.storbinary(f"STOR {VNAME}", open(PV, "rb")); f.storbinary(f"STOR {PNAME}", open(POSTER, "rb")); print(f"  pv/ に配置（{SECS}秒）")
f.cwd("/web/kurage_exbridge_jp/kpv_data"); b = io.BytesIO(); f.retrbinary("RETR videos.json", b.write)
k = json.loads(b.getvalue()); vs = k["videos"] if isinstance(k, dict) else k
hit = [v for v in vs if v.get("id") == KPV_ID]
if not hit:
    vs.append({"id": KPV_ID, "title": TITLE, "video": BASE + VNAME, "poster": BASE + PNAME, "page": PAGE, "seconds": SECS,
               "tags": ["ai-2days", slug, "kappstore", "ai"], "hidden": 0, **({"portrait": 1} if PORTRAIT else {}), "created_at": datetime.datetime.now().isoformat()})
    f.storbinary("STOR videos.json", io.BytesIO(json.dumps(k, ensure_ascii=False, indent=1).encode("utf-8"))); print("  kpv 台帳: 追加")
else:
    print("  kpv 台帳: 登録済み")
# 回の定義に video を入れる
p = os.path.join(PUB, "kapp_2days_episodes.php"); s = open(p, encoding="utf-8").read()
st = s.index(f"    '{slug}' => array(\n"); en = s.index("\n    ),\n", st)
block = s[st:en]
if "'video' =>" not in block:
    v = f"        'video' => array('src' => '{BASE}{VNAME}', 'poster' => '{BASE}{PNAME}', 'label' => '{ep['short'].split('・')[0]}を2日でつくる 紹介動画（約{SECS}秒）'" + (", 'portrait' => true" if PORTRAIT else "") + "),\n"
    block = block.replace("        'need_data' =>", v + "        'need_data' =>", 1)
    s = s[:st] + block + s[en:]; open(p, "w", encoding="utf-8").write(s)
    assert subprocess.run(["/usr/bin/php", "-l", p], capture_output=True).returncode == 0
    f.cwd("/web/kappstore_exbridge_jp"); f.storbinary("STOR kapp_2days_episodes.php", open(p, "rb")); print("  回の定義に動画を入れて送った")
f.quit()
for u in (BASE + VNAME, BASE + PNAME):
    r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=60); print(f"  {r.status} {r.headers.get('Content-Length')}B {u}")
pg = urllib.request.urlopen(f"https://kurage.exbridge.jp/kpv/{KPV_ID}", timeout=60); print(f"  /kpv/{KPV_ID}:", pg.status, "動画あり" if VNAME in pg.read().decode("utf-8", "replace") else "動画なし")
lp = urllib.request.urlopen(PAGE, timeout=60).read().decode("utf-8", "replace"); print("  回のページ:", "動画あり" if VNAME in lp else "動画なし")
