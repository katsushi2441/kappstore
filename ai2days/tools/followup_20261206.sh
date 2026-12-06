#!/bin/bash
cd /home/kojima/work/kappstore/ai2days
while pgrep -f "tools/publish_pv_batch.sh" >/dev/null; do sleep 30; done
bash tools/republish_blog_video.sh leantime zammad vikunja docmost krayin docuseal baserow budibase
bash tools/publish_pv_batch.sh planka kaigo
