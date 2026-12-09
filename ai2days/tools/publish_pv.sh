#!/bin/bash
# 2日シリーズ：組み立て済みの PV を公開し、ブログを動画つきで公開する（映像のコマは人／AI が先に見てから流す）。
#   bash tools/publish_pv.sh <slug>
# deploy_pv → blog.json を video:true → make_blog → vwork publish.py（FTP。ほかの FTP と重ねない）→ 動画と画像の確認 → commit
set -uo pipefail
S=$1; H=/home/kojima/work/kappstore/ai2days; cd $H
if pgrep -f '^/usr/bin/python3 [^ ]*(scripts/publish.py|tools/ftp_put.py)' >/dev/null; then echo "FTP 使用中。待ってからやり直す"; exit 1; fi
tail -1 $S/build.log | grep -q '^exit=0$' || { echo "組み立てが終わっていない"; exit 1; }
/usr/bin/python3 tools/deploy_pv.py $S 2>&1 | tail -2
/usr/bin/python3 -c "import json;p='$S/blog.json';d=json.load(open(p));d['video']=True;json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)"
/usr/bin/python3 tools/make_blog.py $S 2>&1 | tail -1
F=$(python3 -c "import json;print(json.load(open('$S/blog.json'))['file'])")
NO=$(grep -o '第[0-9]*弾' $S/pv.json | head -1)
(cd /home/kojima/work/vwork && timeout 900 /usr/bin/python3 scripts/publish.py blog/$F.md > $H/$S/publish.log 2>&1; echo "exit=$?" >> $H/$S/publish.log)
tail -2 $S/publish.log
P=$(curl -s https://exbridge.jp/vibeblog/$F.html)
echo "動画: $(echo "$P" | grep -c "ai-2days-$S-pv-40s.mp4")"
printf '画像: '; for u in $(echo "$P" | grep -o 'src="[^"]*\.\(png\|jpg\|webp\)"' | sed 's/src="//;s/"$//' | head -8); do case $u in http*) ;; *) u="https://exbridge.jp/vibeblog/$u";; esac; curl -s -o /dev/null -w "%{http_code} " "$u"; done; echo
cd /home/kojima/work/kappstore && git add ai2days/$S && git commit -qm "$NO $S PV公開・blog video

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" && git push -q 2>&1 | tail -1; git log -1 --format=%h
