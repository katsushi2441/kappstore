#!/bin/bash
# 12/7 ユーザー許可で一時停止した kshoken-valhalla を、残りの PV の組み立てが全部終わったら（遅くとも 11:00 に）起こし直す
cd /home/kojima/work/kappstore/ai2days
L="nocodb rustdesk theyworkforyou kouchou-ai paperless-ngx espocrm libredesk decap ocrmypdf"
while [ "$(date +%H%M)" -lt 1100 ]; do
  n=0; for s in $L; do tail -1 $s/build.log 2>/dev/null | grep -q '^exit=' || n=$((n+1)); done
  [ $n = 0 ] && break; sleep 60
done
docker start kshoken-valhalla; sleep 10; echo "valhalla: $(docker inspect -f '{{.State.Status}}' kshoken-valhalla) $(date)"
