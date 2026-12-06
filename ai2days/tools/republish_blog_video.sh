#!/bin/bash
# PV は公開済みなのにブログに動画が入らなかった回を、動画つきで出し直す（AIxSNS の告知はしない・2026-12-06）
#   bash tools/republish_blog_video.sh <slug> …
H=/home/kojima/work/kappstore/ai2days; cd $H
for S in "$@"; do
  echo "== $S"
  /usr/bin/python3 -c "import json;p='$S/blog.json';d=json.load(open(p));d['video']=True;json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)"
  /usr/bin/python3 tools/make_blog.py $S 2>&1 | tail -1
  F=$(python3 -c "import json;print(json.load(open('$S/blog.json'))['file'])")
  (cd /home/kojima/work/vwork && timeout 900 /usr/bin/python3 scripts/publish.py blog/$F.md --no-sns 2>&1 | tail -1)
  echo "動画: $(curl -s "https://exbridge.jp/vibeblog/$F.html?r=$RANDOM" | grep -c "ai-2days-$S-pv-40s.mp4")"
done
cd /home/kojima/work/kappstore && git add ai2days && git commit -qm "OSS回のブログに動画を入れ直す

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q 2>&1 | tail -1
