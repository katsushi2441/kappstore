#!/bin/bash
# 2日シリーズの PV。H3 クリップ2本が揃うのを待って kpvgen で組み立てる（第11弾から共通・2026-12-05）
#   bash tools/wait_build.sh <slug>   → <slug>/build.log
S=$1; D=/home/kojima/work/kappstore/ai2days/$S; Q=/home/kojima/work/kpvgen/outputs/h3_queue
until [ -s $Q/h3-2d-$S-a-8s.mp4 ] && [ -s $Q/h3-2d-$S-b-8s.mp4 ]; do sleep 60; done
cd /home/kojima/work/kpvgen && /usr/bin/python3 kpvgen.py build $D/pv.json > $D/build.log 2>&1
echo "exit=$?" >> $D/build.log
