#!/bin/bash
# OSS 回の PV をまとめて仕込む：H3 を積む → ナレーション → 組み立て待ち（wait_build）を起動（2026-12-06）
#   bash tools/pv_batch.sh <slug> <slug> …   → <slug>/pv_batch.log
cd /home/kojima/work/kappstore/ai2days
for s in "$@"; do
  { /usr/bin/python3 tools/h3_enqueue.py $s $((RANDOM+10000)) | tail -1
    timeout 600 /usr/bin/python3 tools/narr.py $s/pv.json | grep -E "尺|NG|-->"
    /usr/bin/python3 - "$s" <<'PY'
import json,sys,os;s=sys.argv[1];p=f'{s}/pv.json';d=json.load(open(p,encoding='utf-8'))
w=f'/home/kojima/work/kappstore/ai2days/{s}/narration.wav'
if os.path.getsize(w)>0: d['narration']['file']=w
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
PY
    nohup bash tools/wait_build.sh $s >/dev/null 2>&1 &
  } > $s/pv_batch.log 2>&1
  echo "$s ok"
done
