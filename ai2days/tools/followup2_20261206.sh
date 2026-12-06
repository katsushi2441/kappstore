#!/bin/bash
cd /home/kojima/work/kappstore
while pgrep -f "tools/followup_20261206.sh|tools/publish_pv_batch.sh" >/dev/null; do sleep 30; done
bash ai2days/tools/deploy_pages.sh kouchou-ai paperless-ngx espocrm
