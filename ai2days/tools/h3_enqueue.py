#!/usr/bin/env python3
"""2日シリーズの PV 用 H3 実写クリップ（8秒×2本）を rqdb4ai の h3 キューに投入する（第11弾から共通・2026-12-05）。
  /usr/bin/python3 tools/h3_enqueue.py <slug> <seed>
  <slug>/h3_a_prompt.txt・h3_b_prompt.txt を読み、完成物は kpvgen/outputs/h3_queue/h3-2d-<slug>-{a,b}-8s.mp4
"""
import copy, json, os, sys
from redis import Redis
from rq import Queue
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug, seed = sys.argv[1], int(sys.argv[2])
D = os.path.join(HERE, slug)
base = json.load(open("/home/kojima/work/kpvgen/h3_workflow_template.json"))
q = Queue("h3-192-168-0-14", connection=Redis.from_url("redis://127.0.0.1:6379/0"))
ids = []
for i, tag in enumerate("ab"):
    wf = copy.deepcopy(base)
    wf["6"]["inputs"]["prompt"] = open(os.path.join(D, f"h3_{tag}_prompt.txt"), encoding="utf-8").read().strip()
    wf["10"]["inputs"]["noise_seed"] = seed + i
    wf["15"]["inputs"]["filename_prefix"] = f"h3_2d_{slug}_{tag}"
    job = q.enqueue("rqdb4ai_h3_job.h3_generate_job", workflow=wf, output_filename=f"h3-2d-{slug}-{tag}-8s.mp4",
                    job_timeout=5400, result_ttl=86400, failure_ttl=86400)
    ids.append(f"{tag} {job.id}"); print("enqueued", tag, job.id)
open(os.path.join(D, "h3_job_ids.txt"), "w").write("\n".join(ids) + "\n")
print("queue count:", q.count)
