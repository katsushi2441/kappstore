#!/usr/bin/env python3
"""heteml へ FTP で数ファイルを1つの接続で送る（2日シリーズの回の追加用・2026-12-05）。同時に2本走らせない（遮断される）。
  /usr/bin/python3 tools/ftp_put.py <リモートの起点> <ローカル>=<リモートの相対パス> ...
  例: tools/ftp_put.py /web/kappstore_exbridge_jp public/kapp_2days_episodes.php=kapp_2days_episodes.php"""
import ftplib, os, sys
for l in open("/home/kojima/work/aixec/.env", encoding="utf-8"):
    if "=" in l and not l.startswith("#"):
        k, v = l.rstrip("\n").split("=", 1); os.environ.setdefault(k, v.strip().strip('"').strip("'"))
base = sys.argv[1].rstrip("/")
f = ftplib.FTP(os.environ["FTP_HOST"], timeout=300); f.login(os.environ["FTP_USER"], os.environ["FTP_PASS"])
for a in sys.argv[2:]:
    loc, rem = a.split("=", 1)
    d = base
    for part in rem.split("/")[:-1]:
        d += "/" + part
        try: f.mkd(d)
        except ftplib.error_perm: pass
    with open(loc, "rb") as fh:
        f.storbinary(f"STOR {base}/{rem}", fh)
    print("  put", rem, os.path.getsize(loc), "B")
f.quit()
