import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000; DUR = 15.0; N = int(SR * DUR)
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    mix[i:j, 0] += s * (1 - pan) ** 0.5 / 0.7071 * 0.7071
    mix[i:j, 1] += s * (1 + pan) ** 0.5 / 0.7071 * 0.7071

def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, btype=kind, fs=SR, output='sos'), x)

def noise(sec): return rng.standard_normal(int(sec * SR))
def saw(freq, sec, det=0.0):
    t = np.arange(int(sec * SR)) / SR
    return 2 * ((t * freq * (1 + det)) % 1) - 1
def sine(freq, sec):
    t = np.arange(int(sec * SR)) / SR
    return np.sin(2 * np.pi * freq * t)
def m2f(m): return 440 * 2 ** ((m - 69) / 12)

# ---- music ----
BEAT = 0.5
# pad: chords per bar (2 s)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
for b, ch in enumerate(chords):
    t0 = b * 2.0; sec = 2.0
    if t0 >= 12: break
    if b == 5: sec = 1.75
    x = sum(saw(m2f(m - 12), sec, d) for m in ch for d in (-0.004, 0.004))
    x *= np.minimum(1, np.arange(len(x)) / (0.08 * SR)) * np.minimum(1, (len(x) - np.arange(len(x))) / (0.05 * SR))
    cutoff = 600 if t0 < 2 else 1400
    add(filt(x, 'low', cutoff), t0, 0.035)
# end chord C major, opens wide
endc = [36, 48, 55, 60, 64, 67, 72]
x = sum(saw(m2f(m), 2.5, d) for m in endc for d in (-0.005, 0.005))
x = filt(x, 'low', 6000) * np.exp(-np.arange(len(x)) / SR / 1.6)
add(x, 12.5, 0.03)

# hats
for k in range(int(12 / 0.125)):
    t0 = k * 0.125
    if 11.75 <= t0: continue
    h = filt(noise(0.04), 'high', 8000) * env(int(0.04 * SR), 0.001, 0.012)
    g = 0.05 if t0 < 2 else 0.09
    if t0 >= 2 and (k % 4 == 2): h = filt(noise(0.15), 'high', 7000) * env(int(0.15 * SR), 0.001, 0.06); g = 0.08
    add(h, t0, g, pan=0.25 if k % 2 else -0.25)

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 55 + 120 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.12) + 0.3 * filt(noise(0.35), 'high', 3000) * np.exp(-t / 0.004)
K = kick()
for k in range(int(2 / BEAT), int(11.75 / BEAT)):
    add(K, k * BEAT, 0.55)
# claps on 2 & 4
def clap():
    x = filt(noise(0.25), 'band', [900, 3000]) * env(int(0.25 * SR), 0.001, 0.07)
    return x
for k in range(2, 24):
    if k % 2 == 1 and k * 0.5 < 11.75 and k * 0.5 >= 2: add(clap(), k * 0.5, 0.18)
# bass offbeat 8-11.75
roots = [45, 48, 43, 41]
for k in range(16, 47):
    t0 = k * 0.25
    if k % 2 == 0 or t0 >= 11.75: continue
    m = roots[int((t0 - 8) // 1) % 4] - 12
    x = filt(saw(m2f(m), 0.22) + saw(m2f(m), 0.22, 0.006), 'low', 900) * env(int(0.22 * SR), 0.003, 0.12)
    add(x, t0, 0.16)

# ---- SFX ----
def whoosh(sec, rev=False, lo=300, hi=6000):
    x = noise(sec); n = len(x); t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 2 if not rev else t ** 3
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = lo + (hi - lo) * (t[i] if not rev else t[i])
        out[i:i + seg] = filt(x[i:i + seg + 0], 'band', [max(80, fc * 0.6), min(20000, fc * 1.4)])[:len(out[i:i + seg])]
    return out * e
def tink(freq=3200, sec=0.6):
    return sine(freq, sec) * env(int(sec * SR), 0.001, 0.12)
def boom(sec=0.9):
    t = np.arange(int(sec * SR)) / SR
    return np.sin(2 * np.pi * (40 + 40 * np.exp(-t / 0.08)) * t) * np.exp(-t / 0.35)
def pop(freq=900):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * (1 + 2 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.025)

add(boom(), 0.0, 0.45); add(tink(3200), 0.0, 0.10); add(tink(4800, 0.4), 0.02, 0.05)
add(whoosh(0.6), 0.45, 0.25)
add(whoosh(0.3, rev=True), 1.72, 0.35)
add(boom(0.5), 2.0, 0.25)
for i, t0 in enumerate([2.0, 2.5, 3.0, 3.5]): add(pop(800 + i * 120), t0, 0.22)
for i in range(4): add(pop(1400), 3.0 + i * 0.08, 0.08, pan=(-0.5 if i % 2 == 0 else 0.5))
add(whoosh(0.35), 3.8, 0.35)
add(whoosh(0.25), 4.0, 0.18)
add(pop(900), 4.5, 0.18)
for i in range(16):
    add(pop(1500 + i * 90) * 0.6, 5.0 + i * 0.025, 0.12)
add(pop(1100), 5.4, 0.22)
sn = filt(noise(0.3), 'high', 1200) * env(int(0.3 * SR), 0.001, 0.08)
add(sn, 5.5, 0.35); add(boom(0.6), 5.5, 0.35)
add(whoosh(0.3), 5.78, 0.3)
# zip beam
t = np.arange(int(0.3 * SR)) / SR
zp = np.sin(2 * np.pi * np.cumsum(400 + 1600 * t / 0.3) / SR) * env(len(t), 0.005, 0.15)
add(zp, 6.2, 0.12)
add(tink(1318.5, 1.0) + tink(1975.5, 1.0), 6.5, 0.12)
add(whoosh(0.4, rev=True), 7.62, 0.35)
add(boom(0.6), 8.0, 0.25)
for i, t0 in enumerate([8.2, 8.5, 9.0, 9.5]):
    add(pop(m2f(81 + [0, 2, 4, 5][i])), t0 + 0.3, 0.18)
add(whoosh(0.25), 9.85, 0.25)
add(whoosh(0.35), 10.0, 0.3); add(boom(0.4), 10.05, 0.2)
add(pop(900), 10.4, 0.2); add(pop(1000), 10.8, 0.2)
add(whoosh(0.4), 11.0, 0.15)
# riser
r = filt(noise(0.75), 'high', 2000) * np.linspace(0, 1, int(0.75 * SR)) ** 2
add(r, 11.75, 0.25)
add(whoosh(0.3), 12.22, 0.15)
# shatter
for i in range(5):
    add(filt(noise(0.5), 'high', 2500 + i * 800) * env(int(0.5 * SR), 0.001, 0.08 + i * 0.03), 12.5 + i * 0.012, 0.18)
for i in range(10):
    add(tink(3000 + rng.random() * 5000, 0.4), 12.52 + rng.random() * 0.5, 0.05, pan=rng.random() * 1.6 - 0.8)
add(boom(1.4), 12.5, 0.6)
add(whoosh(0.5), 13.0, 0.15)
for t0 in [13.5, 14.0, 14.125, 14.25]: add(pop(1200), t0, 0.1)

# fade + normalise
fade = np.ones(N); i0 = int(14.7 * SR); fade[i0:] = np.linspace(1, 0, N - i0)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) / 0.89
wavfile.write('/home/claude/shaktalk_reel/build/music.wav', SR, (mix * 32767).astype(np.int16))
print('ok')
