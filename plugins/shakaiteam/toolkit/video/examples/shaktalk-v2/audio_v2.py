# ShakTalk v2 audio: synthesised music + 32-beat SFX map + VO, ducking, master.
# Stems:
#   bed   = pad, drone, bass, chords, risers (music)  -> ducked ~8.5 dB + 1.5-4.5k dip under VO
#   beatF = beat sounds (SFX + percussion), full range  -> used outside VO
#   beatU = same events band-limited (<150 Hz + >5 kHz) -> used while VO speaks, capped at -20 dBFS post-master
#   vo    = processed voice track (vo_build.py)
import json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000; DUR = 16.0; N = int(DUR * SR)
rng = np.random.default_rng(7)
BEAT = 0.5
VO = json.load(open('vo_place.json'))
vo, _ = sf.read('vo_track.wav'); vo = vo[:N]

# ---------- VO gate (60 ms ramps) ----------
tt = np.arange(N) / SR
gate = np.zeros(N)
RAMP = 0.06
for v in VO:
    a, b = v['start'], v['end']
    g = np.clip(np.minimum((tt - (a - RAMP)) / RAMP, ((b + RAMP) - tt) / RAMP), 0, 1)
    gate = np.maximum(gate, g)

def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, btype=kind, fs=SR, output='sos'), x, axis=0)

def stereo(x, pan=0.0):
    x = np.asarray(x)
    if x.ndim == 2: return x
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1) * 1.4142

bed = np.zeros((N, 2)); beat = np.zeros((N, 2))

def add(buf, sig, t0, gain=1.0, pan=0.0, peak_at=None):
    s = stereo(sig, pan) * gain
    if peak_at is not None:  # place so the signal's loudest point lands at peak_at
        t0 = peak_at - np.argmax(np.abs(s).sum(1)) / SR
    i = int(round(t0 * SR)); j = min(N, i + len(s))
    if i < 0: s = s[-i:]; j = min(N, len(s)); i = 0
    if j > i: buf[i:j] += s[:j - i]

EVENTS = []
def B(sig, t0, gain=1.0, pan=0.0, peak_at=None, kind='sfx'):
    buf = np.zeros((N, 2)); add(buf, sig, t0, gain, pan, peak_at); EVENTS.append((buf, kind))
    add(beat, sig, t0, gain, pan, peak_at)
def P(sig, t0, gain=1.0, pan=0.0): B(sig, t0, gain, pan, kind='perc')
def M(sig, t0, gain=1.0, pan=0.0): add(bed, sig, t0, gain, pan)

def n_(sec): return int(sec * SR)
def T(sec): return np.arange(n_(sec)) / SR
def noise(sec): return rng.standard_normal(n_(sec))
def sine(f, sec, ph=0): return np.sin(2 * np.pi * f * T(sec) + ph)
def glide(f0, f1, sec, curve='exp'):
    t = T(sec); k = t / sec
    f = f0 * (f1 / f0) ** k if curve == 'exp' else f0 + (f1 - f0) * k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def saw(f, sec, det=0.0): return 2 * ((T(sec) * f * (1 + det)) % 1) - 1
def ad(sec, a=0.002, d=0.2):
    t = T(sec); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def m2f(m): return 440 * 2 ** ((m - 69) / 12)
def sweep(x, kind, f0, f1, blk=256, q=1.0):
    out = np.zeros_like(x); n = len(x); zi = None
    for i in range(0, n, blk):
        k = i / max(1, n - 1); fc = f0 * (f1 / f0) ** k
        if kind == 'band': sos = butter(2, [fc / (1 + 0.5 / q), min(SR / 2 - 100, fc * (1 + 0.5 / q))], btype='band', fs=SR, output='sos')
        else: sos = butter(2, min(fc, SR / 2 - 100), btype=kind, fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + blk], zi = sosfilt(sos, x[i:i + blk], zi=zi)
    return out

# ---------- SFX library (one function each) ----------
def GLASS_PING_HI(): return sum(sine(f, .9) * ad(.9, .001, .45 / (1 + i * .4)) * g for i, (f, g) in enumerate([(3136, 1), (4699, .7), (7100, .5)]))
def GLASS_PING_LO(): return sum(sine(f, 1.2) * ad(1.2, .001, .6) * g for f, g in [(1568, 1), (2349, .6), (5200, .2)])
def GLASS_PING_AIR(): return sine(7000, .5) * ad(.5, .001, .3)
def SUB_OPEN(): return glide(70, 38, .8) * ad(.8, .004, .6)
def SUB_DROP(): return glide(80, 30, 1.3) * ad(1.3, .003, .8)
def SUB_SWELL(): t = T(.5); return glide(30, 40, .5) * (t / .5) ** 2
def AIR_PULL():
    x = filt(noise(.35), 'high', 6000, 4) * np.sin(np.pi * T(.35) / .35) ** 2
    l = x; r = np.roll(x, 300) * np.linspace(.2, 1, len(x))
    return np.stack([l * np.linspace(1, .6, len(x)), r], 1)
def AIR_WHOOSH(): return filt(noise(.4), 'high', 6000, 4) * np.sin(np.pi * T(.4) / .4) ** 2
def MORPH_WUB(): return glide(60, 40, .35) * ad(.35, .005, .2)
def TICK(): return filt(noise(.006), 'high', 7000, 4) * ad(.006, .0002, .002)
def TICK_ROLL(): pass
def GLASS_TICK(f): return sine(f, .12) * ad(.12, .0005, .03)
def STAMP():
    t = T(.4); body = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / .02)) / SR) * np.exp(-t / .14)
    click = filt(noise(.4), 'high', 2500) * np.exp(-t / .004) * .5
    return body + click
def STAMP_BIG():
    t = T(.6); body = np.sin(2 * np.pi * np.cumsum(60 + 100 * np.exp(-t / .02)) / SR) * np.exp(-t / .22)
    clap = sum(filt(noise(.6), 'band', [900, 4500]) * np.exp(-np.maximum(0, t - o) / .09) * (t >= o) for o in (0, .011, .023))
    return np.stack([body + .5 * clap, body + .5 * np.roll(clap, 240)], 1)
def ZIP_AIR(): return glide(5000, 9000, .08) * ad(.08, .002, .04)
def ZIP_CHORD(): return sum(glide(f, f * 1.8, .25) * ad(.25, .003, .12) for f in (5200, 6100, 7300))
def RISER_AIR(sec=.5):
    x = sweep(noise(sec), 'band', 4000, 12000, q=2); return x * (T(sec) / sec) ** 2
def SUCK(sec=.3): x = sweep(noise(sec), 'band', 400, 5000, q=1.5); return x * (T(sec) / sec) ** 3
def KICK(click=True):
    t = T(.4); f = 52 + 110 * np.exp(-t / .028)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)
    if click: x = x + .25 * filt(noise(.4), 'high', 3000) * np.exp(-t / .003)
    return x
def IMPACT_LITE():
    t = T(.9); k = np.r_[KICK(False), np.zeros(n_(.5))][:len(t)]
    s = np.r_[np.zeros(n_(.02)), sine(45, .88)][:len(t)]
    return k + s * np.exp(-t / .35) * .7
def GLASS_RISE(): return sum(glide(f, 2 * f, .6) * ad(.6, .02, .25) * g for f, g in [(5100, 1), (6300, .7), (7700, .5)])
def WHIP():  # band-passed noise sweep peaking at its 70% point
    x = sweep(noise(.18), 'band', 600, 6000, q=1.2); t = T(.18) / .18
    return x * np.where(t < .7, (t / .7) ** 3, np.exp(-(t - .7) / .06))
def THUD_WIDE():
    k = KICK(False); t = T(.8); sub = np.r_[sine(48, .8)] * np.exp(-t / .3)
    nz = np.stack([filt(noise(.8), 'low', 150), filt(noise(.8), 'low', 150)], 1) * np.exp(-t / .2)[:, None]
    air = np.stack([filt(noise(.8), 'high', 5000), filt(noise(.8), 'high', 5000)], 1) * np.exp(-t / .15)[:, None] * .3
    body = np.r_[k, np.zeros(n_(.4))][:len(t)] + sub * .8
    return stereo(body) + nz * .6 + air
def SNAP(f=6000):
    c = np.r_[filt(noise(.002), 'high', 4000), np.zeros(n_(.04))]
    p = np.r_[np.zeros(n_(.002)), sine(f, .03) * ad(.03, .0005, .01), np.zeros(n_(.01))]
    m = min(len(c), len(p)); return c[:m] * .8 + p[:m]
def REVERSE_CYMBAL(sec=.5):
    x = filt(noise(sec), 'high', 3500) + .3 * filt(noise(sec), 'high', 8000); return x * (T(sec) / sec) ** 3
def FLIP_SWISH(): x = sweep(noise(.3), 'band', 800, 6000, q=1.3); t = T(.3) / .3; return x * np.sin(np.pi * t) ** 3
def POP(): t = T(.04); return filt(np.sin(2 * np.pi * np.cumsum(900 * (300 / 900) ** (t / .04)) / SR) * ad(.04, .001, .015), 'low', 1000)
def BUBBLE_BLIP(f): return glide(f, f * 1.3, .07) * ad(.07, .001, .02)
def MEMBRANE_CREAK(sec=.4):
    t = T(sec); f = 60 + 10 * np.sin(2 * np.pi * 7 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .05) * (1 - .3 * t / sec)
def RISER(sec=1.0):
    x = sweep(noise(sec), 'band', 800, 9000, q=1.5) * .6 + glide(200, 1200, sec) * .25
    return x * (T(sec) / sec) ** 2
def RISER_TIGHT(sec=.4): return sweep(noise(sec), 'high', 2000, 10000) * (T(sec) / sec) ** 2.5
def PAPER_TEAR(sec=.45):
    x = filt(noise(sec), 'band', [1500, 7000]) * (1 + .8 * np.sign(np.sin(2 * np.pi * 37 * T(sec))) * rng.random(n_(sec)))
    return x * ad(sec, .002, .14)
def LOCK_CHIME():  # C-E-G, all partials above 5 kHz (VO rule), soft attack
    return sum(sine(f, 1.2) * ad(1.2, .03, .4) * g for f, g in [(5232.5, 1), (6593, .8), (7840, .6)])
def SOFT_PING(): return (sine(2637, .8) + .5 * sine(5274, .8)) * ad(.8, .002, .4)
def SHIMMER(sec=.8):
    fs = [5100, 5900, 6600, 7300, 8100, 8900]
    return sum(sine(f * (1 + .003 * i), sec, i) * ad(sec, .05, sec / 2.5) for i, f in enumerate(fs)) / 3
def SHIMMER_TAIL(): return SHIMMER(1.0) + sum(sine(f, 1.0) * ad(1.0, .002, .5) * .4 for f in (2093, 3136, 4186))
def HAT(open_=False):
    sec = .16 if open_ else .04
    return filt(noise(sec), 'high', 7500, 4) * ad(sec, .001, .06 if open_ else .012)
def CLAP():
    t = T(.25); x = sum(filt(noise(.25), 'band', [900, 3200]) * np.exp(-np.maximum(0, t - o) / .07) * (t >= o) for o in (0, .01, .02))
    return x
def SNARE():
    t = T(.18); return filt(noise(.18), 'band', [1200, 7000]) * np.exp(-t / .05) + sine(190, .18) * np.exp(-t / .03) * .5

# ---------- MUSIC: bed ----------
def pad_chord(notes, sec, cutoff, gain, t0):
    x = sum(saw(m2f(m), sec, d) for m in notes for d in (-.004, .004))
    e = np.minimum(1, T(sec) / .06) * np.minimum(1, (sec - T(sec)) / .05)
    M(filt(x * e, 'low', cutoff), t0, gain)
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
for b, ch in enumerate(CH):
    t0 = b * 2.0; sec = min(2.0, 11.5 - t0)
    if sec <= 0: break
    cut = 600 if t0 < 2 else (1000 if t0 < 6 else 2000)
    pad_chord([m - 12 for m in ch], sec, cut, .05, t0)
# sub drone 0-12.4 (A1 / follows root)
roots = {0: 45, 1: 41, 2: 48, 3: 43, 4: 45, 5: 41}
for b in range(7):
    t0 = b * 2.0; sec = min(2.0, 12.4 - t0)
    if sec <= 0: break
    r = roots.get(b, 45) - 12
    e = np.minimum(1, T(sec) / .05) * np.minimum(1, (sec - T(sec)) / .05)
    M(sine(m2f(r), sec) * e, t0, .14)
# offbeat saw bass 6-10.5: A1-F1-C2-G1 one note per bar
bassroots = [33, 29, 36, 31]
for k in range(12, 21):
    t0 = k * .5 + .25
    if t0 >= 10.5: break
    m = bassroots[int((t0 - 6) // 2) % 4]
    x = filt(saw(m2f(m), .22) + saw(m2f(m), .22, .006), 'low', 700) * ad(.22, .003, .1)
    M(x, t0, .2)
# build riser 10.5-11.5 (pitch up) and wall riser 11.5-12.4
M(RISER(1.0), 10.5, .35)
M(RISER_TIGHT(.9), 11.5, .25)
# C-major chord hit at 12.5, LP opens to 8k then settles to soft pad
endc = [36, 48, 55, 60, 64, 67, 72]
x = sum(saw(m2f(m), 3.5, d) for m in endc for d in (-.005, .005))
hit = sweep(x, 'low', 8000, 900) * (np.exp(-T(3.5) / .5) * .8 + .2) * np.minimum(1, (3.5 - T(3.5)) / .3)
M(hit, 12.5, .05)
# resolve chord 15.0-16.0 sustained
x = sum(saw(m2f(m), 1.0, d) for m in [48, 55, 60, 64, 67] for d in (-.004, .004))
M(filt(x, 'low', 2500) * np.minimum(1, T(1.0) / .15), 15.0, .045)

# ---------- MUSIC: beat sounds (percussion) ----------
for k in range(int(2.0 / .125)):  # 0-2 s: 1/16 closed hats at -26 dB-ish
    P(HAT(), k * .125, .05, pan=.25 if k % 2 else -.25)
for k in range(4, 21):  # kick 2.0-10.0 four on the floor
    P(KICK(), k * .5, .7)
for k in range(4, 21):  # offbeat open hats 2-10.5
    P(HAT(True), k * .5 + .25, .12, pan=.3 if k % 2 else -.3)
for k in range(12, 21):  # claps on 2 & 4 (6-10.5)
    if k % 2 == 1: P(CLAP(), k * .5, .25)
# build: 1/8 snare roll -> 1/16
for i in range(4): P(SNARE(), 10.5 + i * .125, .18 + .03 * i)
for i in range(8): P(SNARE(), 11.0 + i * .0625, .25 + .03 * i)
# end: light kicks on beats 1 and 3
for t0 in (13.0, 14.0, 15.0): P(KICK(), t0, .4)

# ---------- 32-BEAT SFX MAP ----------
B(GLASS_PING_HI(), 0.00, .35); B(SUB_OPEN(), 0.00, .8)                         # b1
B(AIR_PULL(), 0.50, .5)                                                         # b2
B(MORPH_WUB(), 1.00, .6); B(TICK(), 1.00, .6)                                   # b3
B(GLASS_PING_LO(), 1.50, .3); B(SHIMMER(), 1.50, .25)                           # b4
B(STAMP(), 2.00, .7)                                                            # b5
for i in range(3): B(ZIP_AIR(), 2.50 + i * .125, .35, pan=(-.4, 0, .4)[i])      # b6
for i in range(6): B(GLASS_TICK(6000 + i * 400), 3.00 + i * .125, .3, pan=(-.5 + .2 * i))  # b7
B(RISER_AIR(.5), 3.48, .5); B(SUCK(.3), 0, .6, peak_at=4.0)                     # b8
B(IMPACT_LITE(), 4.00, .8); B(GLASS_RISE(), 4.00, .2)                           # b9
B(TICK(), 4.50, .6); B(TICK(), 4.75, .6)                                        # b10
B(WHIP(), 0, .7, peak_at=5.00)                                                  # b11
B(GLASS_PING_AIR(), 5.50, .3)                                                   # b12
B(THUD_WIDE(), 6.00, .8)                                                        # b13
B(SNAP(6000), 6.50, .5); B(SNAP(6700), 7.00, .5)                                # b14 b15
B(SNAP(7400), 7.50, .5)                                                         # b16
for i in range(4): B(GLASS_TICK(6200 + i * 500), 7.50 + .0625 + i * .0625, .25)
B(REVERSE_CYMBAL(.5), 8.00, .45)                                                # b17
B(FLIP_SWISH(), 0, .55, peak_at=8.50); B(GLASS_PING_LO(), 8.50, .3)             # b18
B(POP(), 9.00, .4); B(TICK(), 9.0625, .6)                                       # b19
B(BUBBLE_BLIP(6500), 9.50, .3); B(BUBBLE_BLIP(8000), 9.625, .3)                 # b20
B(SUCK(.45), 0, .6, peak_at=10.45); B(SUB_SWELL(), 10.00, .8)                   # b21
for i in range(4):                                                              # b22 tick roll 1/8 rising + smears
    B(SNAP(5200 + 600 * i), 10.5 + i * .25, .5); B(AIR_WHOOSH()[:n_(.2)], 10.5 + i * .25, .2)
B(ZIP_CHORD(), 11.00, .4); B(ZIP_CHORD(), 11.25, .3)                            # b23
B(STAMP_BIG(), 11.50, .8)                                                       # b24
B(MEMBRANE_CREAK(.4), 12.00, .6)                                                # b25
B(KICK(), 12.50, 1.0); B(SUB_DROP(), 12.50, 1.0); B(PAPER_TEAR(), 12.50, .5)    # b26
B(LOCK_CHIME(), 0, .25, peak_at=12.97)                                          # b27
B(AIR_WHOOSH(), 13.50, .3)                                                      # b28
for t0 in (13.55, 13.80, 14.00): B(TICK(), t0, .5)                              # b29
B(SOFT_PING(), 14.50, .3)                                                       # b30
B(GLASS_PING_LO(), 15.00, .3)                                                   # b31
B(SHIMMER_TAIL(), 15.50, .3)                                                    # b32

# ---------- air gap 12.40-12.50: total silence ----------
def silence(a, b, buf):
    i, j = int(a * SR), int(b * SR); buf[i:j] = 0
    f = int(.004 * SR); buf[i - f:i] *= np.linspace(1, 0, f)[:, None]  # 4 ms declick
silence(12.40, 12.50, bed); silence(12.40, 12.50, beat)

# ---------- VO-aware routing ----------
G = gate[:, None]
for buf, _k in EVENTS: silence(12.40, 12.50, buf)
band = filt(bed, 'band', [1500, 4500], 2)
bed_dip = bed - (1 - 10 ** (-4 / 20)) * band * G       # -4 dB 1.5-4.5k dip under VO
duck = 10 ** (-8.5 / 20)
bedD = bed_dip * (1 - G * (1 - duck))
vo2 = np.stack([vo, vo], 1)
beatF = beat * (1 - G)
def onset(b):
    a = np.abs(b).max(1); return np.nonzero(a > a.max() * 0.05)[0][0]
BL = [((filt(b, 'low', 150, 4) + filt(b, 'high', 5000, 4)) * G, k, gate[onset(b)] > 0.5) for b, k in EVENTS]   # band-limited, VO-gated
BL = [(b, k, st) for b, k, st in BL if np.abs(b).max() > 1e-5]
CAP = {'sfx': -22.0, 'perc': -25.0}   # post-master peak targets for beat sounds while VO speaks (all <= -20 dBFS)
def build_U(Gm):
    U = np.zeros((N, 2))
    for b, k, starts_under in BL:
        pk = np.abs(b).max() * BEAT_GAIN * Gm
        tgt = 10 ** (CAP[k] / 20)
        sc = tgt / pk if ((k == 'sfx' and starts_under) or pk > tgt) else 1.0
        U += b * BEAT_GAIN * sc
    # safety: sum of overlapping beat sounds under VO stays <= -21 dBFS post-master
    pkU = np.abs(U).max(1) * Gm; c = 10 ** (-21 / 20)
    g = np.minimum(1, c / np.maximum(pkU, 1e-9)); L = int(.002 * SR)
    g = uniform_filter1d(minimum_filter1d(g, 2 * L + 1), L + 1)
    g = np.minimum(g, uniform_filter1d(minimum_filter1d(g, int(.03 * SR)), int(.03 * SR)))
    return U * g[:, None]
BED_GAIN = 1.1; BEAT_GAIN = 0.26
meter = pyln.Meter(SR)
f = np.ones(N); i0 = int(15.5 * SR); f[i0:] = np.linspace(1, 0, N - i0) ** 1.5
FADE = f[:, None]

def tp(x):
    return np.abs(resample_poly(x, 4, 1, axis=0)).max()

def limiter(x, ceil_db=-2.0, look=0.0015, rel=0.06):
    os_ = resample_poly(x, 4, 1, axis=0); fs = SR * 4
    pk = np.abs(os_).max(1); c = 10 ** (ceil_db / 20)
    req = np.minimum(1, c / np.maximum(pk, 1e-9))
    L = int(look * fs)
    g = minimum_filter1d(req, 2 * L + 1)
    g = uniform_filter1d(g, L + 1)
    a = np.exp(-1 / (rel * fs)); out = np.empty_like(g); s = 1.0
    for i in range(0, len(g), 64):
        blk = g[i:i + 64]; m = blk.min()
        s = m if m < s else a ** 64 * s + (1 - a ** 64) * m
        out[i:i + 64] = np.minimum(blk, s)
    return resample_poly(os_ * out[:, None], 1, 4, axis=0)

Gm = 1.0
for it in range(6):
    U = build_U(Gm)
    mix = (vo2 + bedD * BED_GAIN + beatF * BEAT_GAIN) * FADE + U * FADE / Gm * Gm  # U already at final scale / Gm
    mix = (vo2 + bedD * BED_GAIN + beatF * BEAT_GAIN) * FADE * Gm + U * FADE * Gm
    out = limiter(mix, -2.0)
    out[int(12.40 * SR):int(12.50 * SR)] = 0
    Lo = meter.integrated_loudness(out)
    if abs(Lo + 14) < .05: break
    Gm *= 10 ** ((-14 - Lo) / 20)
sf.write('master.wav', out, SR, subtype='PCM_24')

# ---------- report ----------
print('LUFS %.2f  TP(4x) %.2f dBTP  Gm %.2f' % (meter.integrated_loudness(out), 20 * np.log10(tp(out)), Gm))
Uf = U * FADE * Gm
print('beat sounds under VO peak (post-master): %.1f dBFS' % (20 * np.log10(np.abs(Uf).max())))
vo_s = vo2 * Gm; bed_s = (bedD * BED_GAIN + beatF * BEAT_GAIN) * Gm + Uf
def lufs_masked(x, spans):
    return meter.integrated_loudness(np.concatenate([x[int(a * SR):int(b * SR)] for a, b in spans]))
spans = [(v['start'], v['end']) for v in VO]
print('VO in windows %.1f LUFS | bed+beats in windows %.1f LUFS' % (lufs_masked(vo_s, spans), lufs_masked(bed_s, spans)))
gaps = [(0, .28), (1.35, 2.0), (9.95, 12.4), (12.5, 12.7), (14.45, 15.5)]
print('gaps (music only) %.1f LUFS' % lufs_masked(out, gaps))
print('gap check 12.40-12.50 max %.2e' % np.abs(out[int(12.40 * SR):int(12.50 * SR)]).max())
# per-beat presence: peak in each beat slot of the beat stems (post-master)
allb = (beatF * BEAT_GAIN * Gm + Uf)
print('per-beat peak dBFS:', ' '.join('%d:%.0f' % (k + 1, 20 * np.log10(np.abs(allb[int(k * .5 * SR):int((k * .5 + .5) * SR)]).max() + 1e-9)) for k in range(32)))
if __name__ == '__main__' and 'DEBUG' in __import__('os').environ:
    i = np.argmax(np.abs(Uf).max(1)); print('U peak at t=%.3f gate=%.2f' % (i / SR, gate[i]))
    for b, k, _s in BL:
        pk = np.abs(b).max()
        if np.abs(b[i]).max() > 1e-4: print('  contrib', k, 'span %.2f-%.2f' % (np.nonzero(np.abs(b).max(1) > 1e-6)[0][[0, -1]] / SR).tolist() if False else '', 'pk_raw %.2e' % (pk*BEAT_GAIN*Gm), 'val %.2e' % np.abs(b[i]).max(), 'first nz %.3f' % (np.nonzero(np.abs(b).max(1) > pk * .01)[0][0] / SR))
