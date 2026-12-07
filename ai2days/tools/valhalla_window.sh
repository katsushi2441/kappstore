#!/bin/bash
# kshoken-valhalla を止めるのは「映像が全部そろって組み立てるあいだ」だけにする（12/7 ユーザー許可の一時停止）
cd /home/kojima/work/kappstore/ai2days; Q=/home/kojima/work/kpvgen/outputs/h3_queue
L="nocodb rustdesk espocrm libredesk decap ocrmypdf"
docker start kshoken-valhalla; echo "start $(date)"
until [ "$(date +%H%M)" -ge 1300 ]; do
  n=0; for s in $L; do [ -s $Q/h3-2d-$s-a-8s.mp4 ] && [ -s $Q/h3-2d-$s-b-8s.mp4 ] || n=$((n+1)); done
  [ $n = 0 ] && break; sleep 60
done
[ $n = 0 ] || { echo "13:00 までに映像がそろわない（止めない）"; exit 0; }
docker stop kshoken-valhalla; echo "stop $(date)"
until [ "$(date +%H%M)" -ge 1500 ]; do
  n=0; for s in $L; do tail -1 $s/build.log 2>/dev/null | grep -q '^exit=' || n=$((n+1)); done
  [ $n = 0 ] && break; sleep 60
done
docker start kshoken-valhalla; echo "start $(date) $(docker inspect -f '{{.State.Status}}' kshoken-valhalla)"
