#!/bin/bash
# 2日シリーズの PV。H3 クリップ2本が揃うのを待って kpvgen で組み立てる（第11弾から共通・2026-12-05）
#   bash tools/wait_build.sh <slug>   → <slug>/build.log
# レンダリングの Chrome はメモリが足りないと earlyoom に止められる（2026-12-05 dealdesk で実測）。
# 空きが 8GB 以上になるまで待ってから、レンダリングを1並列（Chrome 1つ）で組み立て、失敗したら空きを待ってもう1回だけやり直す。
# （5GB から1並列で始めたら、空きが earlyoom の線（約3.2GB）を割り、別サービスの gemma4（llama-server）が止められた・2026-12-05 19:12。8GB は譲らない）
S=$1; D=/home/kojima/work/kappstore/ai2days/$S; Q=/home/kojima/work/kpvgen/outputs/h3_queue
until [ -s $Q/h3-2d-$S-a-8s.mp4 ] && [ -s $Q/h3-2d-$S-b-8s.mp4 ]; do sleep 60; done
memwait() { until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 8 ]; do sleep 30; done; }
# 組み立ては1本ずつ（同時に走らせるとメモリを取り合う）
LOCK=/tmp/claude-1000/kpvgen-2days-build.lock
cd /home/kojima/work/kpvgen; export KPVGEN_RENDER_WORKERS=1
for try in 1 2; do
  ( flock 9; memwait; /usr/bin/python3 kpvgen.py build $D/pv.json > $D/build.log 2>&1; echo "rc=$?" >> $D/build.log ) 9>$LOCK
  tail -1 $D/build.log | grep -q '^rc=0$' && break
  [ $try = 1 ] && cp $D/build.log $D/build.try1.log
done
echo "exit=$(tail -1 $D/build.log | sed 's/^rc=//')" >> $D/build.log
