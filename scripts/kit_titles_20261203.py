#!/usr/bin/env python3
"""OSS 日本語導入キット28点の題名（seo_title）を「<OSS名> 日本語導入キット｜<用途>」にする（2026-12-03 ユーザー「1,2,…4やって」の1）。
Search Console で kappstore に来る検索語は OSS の名前そのもの（docmost 135回・5.4位・CTR1.5%、vikunja、「paperless-ngx 日本語」など）なのに、
題名が用途から始まり、paperless-ngx は名前すら入っていなかった。中身・説明文・見た目は変えない。
  /usr/bin/python3 scripts/kit_titles_20261203.py          # 差分と長さだけ
  /usr/bin/python3 scripts/kit_titles_20261203.py --apply  # 台帳を控えてから書き戻し、seo_meta.json もそろえる"""
import argparse, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from apply_seo_meta import ftp_base, visible_length, REMOTE, TITLE_MAX
OUT = os.path.join(ROOT, 'outputs', 'kit_titles_20261203')
T = {
 '9d27eb0ebe2fc7e0': 'EspoCRM 日本語導入キット｜顧客管理をレンタルサーバーに',
 '11e7c1d9a83d1ca3': 'Krayin CRM 日本語導入キット｜かんばん式の顧客管理',
 '6d0e2c491e4170da': 'FreeScout 日本語導入キット｜問い合わせ管理',
 '495b5aca4ee119db': 'BillionMail 日本語導入キット｜メルマガ配信を自社VPSに',
 'a3b60acb11b65f47': 'Decap CMS 日本語導入キット｜GitHub Pagesで更新できるHP',
 '104c05db7779a709': 'LibreDesk 日本語導入キット｜ヘルプデスクを自社サーバーで',
 '53493d74a09cfd8c': '広聴AI 日本語導入キット｜APIキーなしでローカル分析',
 'b81d730eb535b454': 'CodeAlmanac 日本語導入キット｜コーディング規約をAIに',
 '767ea5a2f7963f2a': 'Vikunja 日本語導入キット｜プロジェクト管理を自社サーバーで',
 '7495b31ca104b483': 'Docmost 日本語導入キット｜社内マニュアルを自社サーバーで',
 '1364b33c7d1cde58': 'Planka 日本語導入キット｜カンバンボードを自社サーバーに',
 '7f9481c10a09b560': 'Docspell 日本語導入キット｜書類のペーパーレス化',
 '8adb859f30cb8cc5': 'PDFMathTranslate 日本語導入キット｜PDF翻訳',
 '2c8193abe130c90c': 'paperless-ngx 日本語導入キット｜書類の電子化を自社で',
 'a5109169d3b23989': 'Appsmith 日本語導入キット｜起動しない時の復旧まで',
 'b34e36cfaad27a14': 'FixMyStreet 日本語導入キット｜道路の穴・不法投棄の通報',
 '025aa9bee5dd411e': 'Alaveteli 日本語導入キット｜情報公開請求サイトを自前で',
 '1e290ba90da9b3e9': 'TheyWorkForYou 日本語版｜国会会議録検索を自前で',
 '302ada8100bb954f': 'OpenVPM 日本語版｜動物病院の電子カルテを自院で',
 'f543c9cbd613871b': 'DocuSeal 日本語導入キット｜電子契約を自社サーバーで',
 'df2e650ed0c59bae': 'Zammad 日本語導入キット｜問い合わせ管理を自社サーバーで',
 '38cdb7bf9e3504b9': 'OCRmyPDF 日本語導入キット｜紙の書類を検索できるPDFに',
 'b3654ce58ec539b3': 'Leantime 日本語導入キット｜案件管理を自社サーバーで',
 '105556250f6cfa8d': 'NocoDB 日本語導入キット｜Excelの台帳をWebデータベースに',
 'db3bf74ddbe29835': 'Baserow 日本語導入キット｜Excelの台帳をWebデータベースに',
 'd5227ad09ccf969e': 'Budibase 日本語導入キット｜申請・承認の社内アプリ',
 '1cc9b2d4ba1a853f': 'listmonk 日本語導入キット｜メール配信を自社サーバーで',
 '0bb3640c5a9b243d': 'OHIF Viewer 日本語導入キット｜DICOMビューア＋Orthanc',
}
ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true'); a = ap.parse_args()
bad = {k: (v, visible_length(v)) for k, v in T.items() if visible_length(v) > TITLE_MAX}
if bad: print('長すぎ', bad); sys.exit(1)
os.makedirs(OUT, exist_ok=True)
live = os.path.join(OUT, 'apps_live.json')
subprocess.run(['curl', '-s', '-o', live, ftp_base() + REMOTE], check=True)
data = json.load(open(live, encoding='utf-8'))
n = 0
for app in data['apps']:
    if app['id'] in T:
        print(app['id'], visible_length(T[app['id']]), (app.get('seo_title') or ''), '→', T[app['id']]); app['seo_title'] = T[app['id']]; n += 1
print('対象', n, '/ 想定', len(T))
if not a.apply or n != len(T): sys.exit(0)
from datetime import datetime
bk = os.path.join(OUT, 'ledger_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.json')
subprocess.run(['cp', live, bk], check=True)
new = os.path.join(OUT, 'apps_new.json')
json.dump(data, open(new, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
subprocess.run(['curl', '-s', '-T', new, ftp_base() + REMOTE], check=True)
chk = os.path.join(OUT, 'apps_check.json')
subprocess.run(['curl', '-s', '-o', chk, ftp_base() + REMOTE], check=True)
back = {x['id']: x.get('seo_title') for x in json.load(open(chk, encoding='utf-8'))['apps']}
print('書き戻し', sum(1 for k, v in T.items() if back.get(k) == v), '/', len(T), '控え', bk)
mp = os.path.join(ROOT, 'scripts', 'seo_meta.json'); m = json.load(open(mp, encoding='utf-8'))
s = 0
for k, v in T.items():
    if k in m['items']: m['items'][k]['title'] = v; s += 1
json.dump(m, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('seo_meta.json', s)
