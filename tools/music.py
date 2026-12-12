"""Original, royalty-free background music synthesised from scratch (no samples).
usage: music.py out.wav seconds [seed]  -- seed picks key/progression/tempo so tracks vary daily."""
import sys, numpy as np, soundfile as sf
out, secs = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed)
SR = 44100
bpm = rng.choice([100, 106, 112, 118]); beat = 60 / bpm
root = 48 + int(rng.choice([0, 2, 5, 7, 9]))          # C, D, F, G, A
progs = [[0, 9, 5, 7], [0, 7, 9, 5], [9, 5, 0, 7], [0, 5, 9, 7]]
prog = progs[rng.integers(len(progs))]
n = int(secs * SR); mix = np.zeros(n)

def hz(m): return 440 * 2 ** ((m - 69) / 12)

def add(sig, t0, gain):
    i = int(t0 * SR)
    if i >= n: return
    seg = sig[: n - i]; mix[i:i + len(seg)] += seg * gain

def pluck(f, d=0.45):
    t = np.arange(int(d * SR)) / SR
    env = np.exp(-t * 7) * np.minimum(1, t * 400)
    return env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))

def pad(fs, d):
    t = np.arange(int(d * SR)) / SR
    env = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)
    return env * sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs) / len(fs)

def kick():
    t = np.arange(int(0.25 * SR)) / SR
    return np.sin(2 * np.pi * (50 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 14)

def hat():
    t = np.arange(int(0.05 * SR)) / SR
    return rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.5

bar = beat * 4; t = 0.0; ci = 0
patt = rng.choice([[0, 2, 4, 2, 7, 4, 2, 4], [0, 4, 7, 4, 2, 4, 7, 9], [0, 7, 4, 7, 2, 7, 4, 7]])
while t < secs:
    deg = prog[ci % 4]; chord = [root + deg + x for x in (0, 4, 7)] if deg in (0, 5, 7) else [root + deg + x for x in (0, 3, 7)]
    add(pad([hz(m) for m in chord], bar), t, 0.18)
    add(pad([hz(chord[0] - 12)], bar), t, 0.22)
    for k in range(8):
        step = patt[k]; m = chord[0] + 12 + step
        add(pluck(hz(m)), t + k * beat / 2, 0.20)
    for b in range(4):
        add(kick(), t + b * beat, 0.45 if b % 2 == 0 else 0.3)
        add(hat(), t + b * beat + beat / 2, 0.12)
    t += bar; ci += 1
fade = np.ones(n); fl = int(1.2 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
mix *= fade; mix /= np.max(np.abs(mix)) + 1e-9
sf.write(out, (mix * 0.9).astype(np.float32), SR)
print(f"bpm={bpm} root={root} prog={prog}")
