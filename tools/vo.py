import sys, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k = Kokoro("/home/claude/voices/kokoro-v1.0.onnx", "/home/claude/voices/voices-v1.0.bin")
lines = json.load(open(sys.argv[1])); voice = sys.argv[2]; out = sys.argv[3]
durs = []
for i, line in enumerate(lines):
    s, sr = k.create(line, voice=voice, speed=1.08, lang="en-us")
    sf.write(f"{out}_{i}.wav", s, sr); durs.append(round(len(s) / sr, 2))
print(json.dumps(durs))
