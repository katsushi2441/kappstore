#!/usr/bin/env python3
"""OHIF Viewer 日本語導入キットの商品名・要約・本文・説明文を直す（2026-12-24 PMDA の2回目の照会）。

見出しから「院内サーバーに」を外し、使う目的（研究・教育・操作の練習）を見出しと要約に出す。
本文は outputs/pmda_20261224/ohif_body.md。台帳のほかの項目は触らない。
  python3 scripts/pmda_ohif_listing_20261224.py --dry | --apply
"""
import json, os, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_body import env, fetch_ledger, put_ledger, OUT

ID = '0bb3640c5a9b243d'
D = os.path.join(OUT, 'pmda_20261224')
NEW = {
    'name': '研究・教育用の DICOM ビューアを自社サーバーに — OHIF Viewer＋Orthanc 日本語導入キット（公開データの CT・MRI のサンプル付き）',
    'summary': '公開データや匿名化した CT・MRI の画像を、研究・教育・操作の練習のために日本語の画面で開く環境を作る導入キット（参考閲覧用。診療・診断には使いません）。ブラウザで動く医療画像（DICOM）ビューア OHIF Viewer と、画像をためる Orthanc を Docker Compose で一度に立てます。v3.13.15 実測。本家の日本語は画面の文言665語のうち63語（9.5%）で検査一覧は英語の直書き→キットで665語すべてと直書きの部分を日本語化。入れて約1分、公開データ（胸部CT・頭部MRI）で検査一覧→3断面（MPR）の切り替え→長さの計測まで、日本語で出ることを画面写真で確認済み。入口の認証、読むだけの中継、バックアップ、版を上げるときの直し方、つまずき表つき。',
    'seo_desc': 'OHIF Viewer＋Orthanc 日本語導入キット。公開データや匿名化した CT・MRI を、研究・教育・操作の練習のために日本語の画面で開く環境を Docker Compose で立てる手順一式（参考閲覧用・診断には使いません）。v3.13.15 実測。',
    'body': open(os.path.join(D, 'ohif_body.md'), encoding='utf-8').read().strip(),
}

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode not in ('--dry', '--apply'):
        sys.exit('--dry か --apply')
    e = env(); data = fetch_ledger(e)
    app = [a for a in data['apps'] if a.get('id') == ID][0]
    for k, v in NEW.items():
        print(f'{k}: {len(app.get(k) or "")}字 → {len(v)}字')
    if mode == '--dry':
        return
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    with open(os.path.join(D, f'apps_before_{stamp}.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    app.update(NEW); app['updated_at'] = int(datetime.now().timestamp())
    put_ledger(e, data, os.path.join(D, f'apps_after_{stamp}.json'))
    print('書き戻しました')

main()
