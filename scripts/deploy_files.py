#!/usr/bin/env python3
"""public/ の指定したファイルだけを本番に置く。本番が HEAD と同じことを確かめ、.new に送って名前を付け替える（2026-12-29）。
  set -a; . ../aixec/.env; set +a; /usr/bin/python3 scripts/deploy_files.py kapp_ui.php kapp_books.php
  commit のあとに置くときは、本番と比べる版を環境変数で: DEPLOY_BASE=HEAD~1"""
import ftplib, io, os, subprocess, sys
R = '/web/kappstore_exbridge_jp/'
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f = ftplib.FTP_TLS(os.environ['FTP_HOST'], timeout=60); f.login(os.environ['FTP_USER'], os.environ['FTP_PASS']); f.prot_p()
def get(n):
    b = io.BytesIO(); f.retrbinary('RETR ' + R + n, b.write); return b.getvalue()
for n in sys.argv[1:]:
    if get(n) != subprocess.run(['git', 'show', os.environ.get('DEPLOY_BASE', 'HEAD') + ':public/' + n], capture_output=True, check=True).stdout: sys.exit(n + ': 本番が HEAD と違う。何も置いていない')
for n in sys.argv[1:]:
    new = open('public/' + n, 'rb').read(); f.storbinary('STOR ' + R + n + '.new', io.BytesIO(new)); f.rename(R + n + '.new', R + n)
    print(n, '一致' if get(n) == new else '違う')
