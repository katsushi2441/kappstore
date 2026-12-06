#!/bin/bash
# 組み立て済み・コマ確認済みの PV を1本ずつ公開する（FTP を重ねないため直列）
cd /home/kojima/work/kappstore/ai2days
for s in "$@"; do echo "== $s"; bash tools/publish_pv.sh $s 2>&1 | tail -4; done
