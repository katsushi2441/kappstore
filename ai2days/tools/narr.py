#!/usr/bin/env python3
"""spec の narration.reading を Audio8 で読み上げて narration.wav に保存し、尺と whisper の聴き取り（時刻つき）を出す。
合格したら spec の narration.file にこの wav を固定して、build で読み上げを作り直さない。
  /usr/bin/python3 narr.py <spec.json>"""
import json, subprocess, sys, urllib.request, os
spec = json.load(open(sys.argv[1], encoding="utf-8"))
here = os.path.dirname(os.path.abspath(sys.argv[1]))
wav = os.path.join(here, "narration.wav")
reading = spec["narration"]["reading"]
print("文字数", len(reading))
req = urllib.request.Request("http://127.0.0.1:18350/tts", method="POST", headers={"Content-Type": "application/json"},
                             data=json.dumps({"text": reading}).encode())
open(wav, "wb").write(urllib.request.urlopen(req, timeout=600).read())
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).decode())
print(f"尺 {dur:.2f}秒（delay {spec['narration'].get('delay', 0)} 込みで {dur + spec['narration'].get('delay', 0):.2f}秒）")
w16 = os.path.join(here, "narration16.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "16000", "-ac", "1", w16], check=True)
out = subprocess.run(["/home/kojima/work/kaimom/vendor/whisper.cpp/build/bin/whisper-cli", "-m", "/mnt/data/kaimom/models/ggml-large-v3-turbo.bin",
                      "-l", "ja", "-f", w16, "-np"], capture_output=True, text=True).stdout
print(out)
os.remove(w16)
