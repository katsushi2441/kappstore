#!/bin/bash
# 組み立て済みの OSS 回のページを公開する（回の定義・画面・OGP・exbridge.jp トップ・ainews・ブログ）。FTP は1本ずつ（2026-12-06）
#   bash ai2days/tools/deploy_pages.sh <slug> …
set -uo pipefail
cd /home/kojima/work/kappstore; W=/home/kojima/work; FP="/usr/bin/python3 ai2days/tools/ftp_put.py"
while pgrep -f '^/usr/bin/python3 [^ ]*(scripts/publish.py|tools/ftp_put.py)' >/dev/null; do sleep 20; done
php -l public/kapp_2days_episodes.php || exit 1
/usr/bin/python3 scripts/make_2days_ogp.py | tail -1; /usr/bin/python3 scripts/make_2days_banner.py | tail -1; /usr/bin/python3 scripts/make_2days_partner_ogp.py | tail -1
args="public/kapp_2days_episodes.php=kapp_2days_episodes.php public/assets/og/ai-2days.png=assets/og/ai-2days.png public/assets/og/ai-2days-banner.png=assets/og/ai-2days-banner.png public/assets/og/ai-2days-banner-sp.png=assets/og/ai-2days-banner-sp.png"
for s in "$@"; do for f in public/assets/2days/$s/*.png; do args="$args $f=${f#public/}"; done; done
$FP /web/kappstore_exbridge_jp $args 2>&1 | tail -1
$FP /web/exbridge_jp $W/exbridge_jp/index.html=index.html $W/exbridge_jp/images/ogp/sales-partner-2days.png=images/ogp/sales-partner-2days.png $W/ainews/theme/php/ai2days.php=ai-it-news/bl-themes/saasnews/php/ai2days.php 2>&1 | tail -1
$FP /web/kurage_exbridge_jp $W/kurage_web/images/reseller-2days-ogp.png=images/reseller-2days-ogp.png 2>&1 | tail -1
for s in "$@"; do echo "$s: $(curl -s -o /dev/null -w '%{http_code}' https://kappstore.exbridge.jp/ai-2days-$s) $(curl -s https://kappstore.exbridge.jp/ai-2days-$s | grep -c 'Fatal error')"; done
cd $W/vwork && for s in "$@"; do F=$(python3 -c "import json;print(json.load(open('$W/kappstore/ai2days/$s/blog.json'))['file'])"); git add blog/$F.md blog/assets 2>/dev/null; done
git commit -qm "2日シリーズ OSS回のブログ: $*

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; git push -q 2>&1 | tail -1
cd $W/kpayload && npx tsx scripts/build-vibeblog.ts 2>&1 | tail -1 && (set -a; . ../aixec/.env; set +a; bash scripts/deploy.sh vibeblog 2>&1 | tail -1)
for s in "$@"; do F=$(python3 -c "import json;print(json.load(open('$W/kappstore/ai2days/$s/blog.json'))['file'])"); echo "blog $s: $(curl -s -o /dev/null -w '%{http_code}' https://exbridge.jp/vibeblog/$F.html)"; done
echo deploy_pages_done
