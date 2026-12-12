"""Mix voiceover clips (placed at scene starts) over music with ducking.
usage: mixaudio.py out.wav music.wav "start1,start2,..." vo_0.wav vo_1.wav ..."""
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
out, music = sys.argv[1], sys.argv[2]
starts = [float(x) for x in sys.argv[3].split(",")]; vos = sys.argv[4:]
m, SR = sf.read(music); m = m if m.ndim == 1 else m.mean(1)
voice = np.zeros_like(m)
for st, f in zip(starts, vos):
    v, vsr = sf.read(f); v = v if v.ndim == 1 else v.mean(1)
    if vsr != SR: v = resample_poly(v, SR, vsr)
    i = int((st + 0.2) * SR); seg = v[: len(m) - i]; voice[i:i + len(seg)] += seg
# duck music under speech (smoothed envelope)
env = np.abs(voice); w = int(0.25 * SR)
env = np.convolve(env, np.ones(w) / w, mode="same"); env = np.clip(env / (env.max() + 1e-9) * 6, 0, 1)
gain = 0.30 - 0.20 * env          # music at 30% alone, ~10% under voice
mix = m * gain + voice / (np.abs(voice).max() + 1e-9) * 0.85
mix /= max(1, np.abs(mix).max() / 0.98)
sf.write(out, mix.astype(np.float32), SR)
print("ok")
