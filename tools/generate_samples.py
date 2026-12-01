#!/usr/bin/env python3
"""
Synthesizes the eight Dream Eater sample CANDIDATES from scratch (no recordings).

Output goes to candidates/<Pack>/<n>-<name>.wav for Nola Drift to audition.
Nothing here touches fx-mic-disk/: approved files are installed separately
with tools/install_samples.py.  Deterministic (fixed random seed).
Usage: python3 tools/generate_samples.py [output_dir]
"""
import os, sys, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt

SR = 22050
rng = np.random.default_rng(2350)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "candidates")


def t(sec): return np.arange(int(sec * SR)) / SR
def hz(midi): return 440.0 * 2 ** ((midi - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def reverb(x, wet=0.3, size=1.0, damp=3500):
    """Small Schroeder reverb: 4 damped combs + 2 allpasses."""
    y = np.zeros(len(x))
    for d, g in [(1116, .84), (1188, .83), (1277, .82), (1356, .81)]:
        D = int(d * size * SR / 44100)
        a = np.zeros(D + 1); a[0] = 1; a[D] = -g
        y += lfilter([1], a, lp(x, damp, 1))
    y /= 4
    for d in (556, 341):
        D = int(d * SR / 44100); g = 0.5
        b = np.zeros(D + 1); b[0] = -g; b[D] = 1
        a = np.zeros(D + 1); a[0] = 1; a[D] = -g
        y = lfilter(b, a, y)
    return x * (1 - wet) + y * wet * 2.2


def loopify(x, xf):
    """Seamless loop: equal-power crossfade of the last xf seconds into the start."""
    n = int(xf * SR)
    body, tail = x[:-n].copy(), x[-n:]
    w = np.linspace(0, np.pi / 2, n)
    body[:n] = body[:n] * np.sin(w) + tail * np.cos(w)
    return body


def env(n, a, r, sus=1.0, curve=2):
    e = np.full(n, sus)
    A, R = int(a * SR), int(r * SR)
    e[:A] = np.linspace(0, 1, A) ** curve * sus
    if R: e[-R:] *= np.linspace(1, 0, R) ** 2
    return e


def finish(x, peak_db=-3.0, fade_in=0.003, fade_out=0.01, loop=False):
    x = x - np.mean(x)
    if not loop:
        x[:int(fade_in * SR)] *= np.linspace(0, 1, int(fade_in * SR))
        x[-int(fade_out * SR):] *= np.linspace(1, 0, int(fade_out * SR))
    x = x / np.max(np.abs(x)) * 10 ** (peak_db / 20)
    return x


def trim_lead(x, db=-50):
    i = np.argmax(np.abs(x) > np.max(np.abs(x)) * 10 ** (db / 20))
    return x[max(0, i - 20):]


def save(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    d = rng.uniform(-.5, .5, len(x)) + rng.uniform(-.5, .5, len(x))   # TPDF dither
    q = np.clip(np.round(x * 32767 + d), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes())
    print(f"{os.path.relpath(path, OUT)}  {len(x) / SR:.2f}s  {os.path.getsize(path):,} B")


# ---------------------------------------------------------------- LUCID DREAMS
def dream_pad():
    """Fmaj9 (F2 C3 A3 E4 G4) of detuned soft saws, slowly breathing filter. 7 s loop."""
    L, xf = 7.0, 1.5
    tt = t(L + xf); x = np.zeros(len(tt))
    for m in (41, 48, 57, 64, 67):
        for det in (-0.07, 0.0, 0.08):
            f = hz(m + det); ph = rng.uniform(0, 1)
            saw = 2 * ((f * tt + ph) % 1) - 1
            x += saw * (0.6 if m > 50 else 0.8)
    breathe = 900 + 700 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / (L + xf)))
    y = np.zeros_like(x)          # time-varying one-pole lowpass, done in blocks
    blk = 256; z = None
    for i in range(0, len(x), blk):
        sos = butter(2, breathe[i], "low", fs=SR, output="sos")
        from scipy.signal import sosfilt_zi
        if z is None: z = sosfilt_zi(sos) * 0
        y[i:i + blk], z = sosfilt(sos, x[i:i + blk], zi=z)
    y = hp(y, 60)
    y = reverb(y, 0.35, 1.2)
    return finish(loopify(y, xf), -3, loop=True)


def music_box():
    """Six music-box tines (comb-like inharmonic partials) in a soft room. 3 s."""
    notes = [(0.00, 88), (0.30, 84), (0.60, 91), (0.95, 86), (1.35, 83), (1.70, 88)]
    x = np.zeros(int(3.0 * SR))
    for st, m in notes:
        n = int(1.4 * SR); tt = t(1.4); f = hz(m)
        tone = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.6)
                + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 5)
                + 0.12 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 14))
        tone[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
        s = int(st * SR); e = min(len(x), s + n)
        x[s:e] += tone[:e - s] * 0.8
    x = reverb(x, 0.3, 0.8, 5000)
    return finish(x, -3, fade_out=0.25)


def sleep_breath():
    """Close, soft inhale then a longer, lower exhale (formant-shaped noise). 3 s."""
    x = np.zeros(int(3.0 * SR))
    def breath(dur, f1, f2, air, a, r):
        n = rng.standard_normal(int(dur * SR))
        b = bp(n, f1 * 0.7, f1 * 1.3) * 1.0 + bp(n, f2 * 0.8, f2 * 1.2) * 0.6 + hp(n, 3000) * air
        return b * env(len(b), a, r)
    inh = breath(1.1, 800, 1900, 0.25, 0.55, 0.35)
    exh = breath(1.6, 550, 1300, 0.12, 0.12, 1.1)
    x[:len(inh)] += inh * 0.8
    s = int(1.25 * SR); x[s:s + len(exh)] += exh
    x = lp(x, 6000)
    x = reverb(x, 0.15, 0.6)
    return finish(trim_lead(x, -45), -4, fade_out=0.1)


def shimmer_swell():
    """Airy glass-choir halo on A (A3 up to E6 and A6), slow swell, held. 7 s."""
    tt = t(7.0); x = np.zeros(len(tt))
    for i, m in enumerate((57, 64, 69, 73, 76, 81, 88, 93)):
        for det in (-0.05, 0.05):
            vib = 0.004 * np.sin(2 * np.pi * (0.23 + 0.07 * i) * tt + i)
            ph = np.cumsum(hz(m + det) * (1 + vib)) / SR
            x += np.sin(2 * np.pi * ph) * (0.5 + 0.12 * i if i < 6 else 0.35)
    air = hp(rng.standard_normal(len(tt)), 5000) * 0.02
    x = (x + air) * env(len(tt), 1.8, 0.8, curve=1.2)
    x = reverb(x, 0.4, 1.3, 7000)
    return finish(x, -3)


# ------------------------------------------------------ THE DREAM IS WATCHING
def distant_lullaby():
    """Original 8-bar lullaby phrase on a soft hummed tone, far away and wobbly. 8 s loop."""
    L, xf = 8.0, 0.6
    tt = t(L + xf)
    mel = [(0, 1, 69), (1, 1, 72), (2, 2, 71), (4, .5, 69), (4.5, .5, 67), (5, 1, 64),
           (6, 1.5, 65), (7.5, .5, 64), (8, 1, 69)]              # beats at 60 BPM
    x = np.zeros(len(tt))
    wow = 1 + 0.006 * np.sin(2 * np.pi * 0.45 * tt)
    for st, d, m in mel:
        s = int(st * SR); n = int(min(d + 0.5, L + xf - st) * SR)
        if n <= 0: continue
        ph = np.cumsum(hz(m) * wow[s:s + n]) / SR
        tone = np.sin(2 * np.pi * ph) + 0.3 * np.sin(4 * np.pi * ph) + 0.1 * np.sin(6 * np.pi * ph)
        x[s:s + n] += tone * env(n, 0.12, min(0.5, n / SR / 2))
    x = bp(x, 250, 2500)                          # old-speaker band
    x = reverb(x, 0.3, 1.0, 2500)
    return finish(loopify(x, xf), -4, loop=True)


def melting_clock():
    """Tick/tock that slows and sags in pitch, then catches itself. 3 s loop."""
    L = 3.0; x = np.zeros(int(L * SR))
    gaps = [0.30, 0.31, 0.33, 0.36, 0.40, 0.45, 0.51, 0.34]       # sums to 3.0 s
    pos = 0.0
    for i, g in enumerate(gaps):
        f = (2400 if i % 2 == 0 else 1700) * (1 - 0.04 * i)
        n = int(0.09 * SR); tt = t(0.09)
        click = bp(rng.standard_normal(n), f * 0.8, f * 1.2) * np.exp(-tt * 140)
        ring = np.sin(2 * np.pi * f * 0.5 * tt) * np.exp(-tt * 60) * 0.4
        s = int(pos * SR); e = min(len(x), s + n)
        x[s:e] += (click + ring)[:e - s]
        pos += g
    full = reverb(np.concatenate([x, x]), 0.25, 0.7)[len(x):]    # tail wraps into loop
    return finish(full, -3, loop=True)


def reversed_whisper():
    """Synthetic whispered 'sleep' with a long reverb, played backwards. 2 s."""
    seg = []
    def noise(d): return rng.standard_normal(int(d * SR))
    s_ = hp(noise(0.22), 4500) * env(int(.22 * SR), .05, .06) * 0.9          # s
    l_ = (bp(noise(.08), 300, 500) + bp(noise(.08), 1200, 1600) * .5) * 0.5   # l
    ee = noise(0.32)
    ee = (bp(ee, 250, 380) * 0.8 + bp(ee, 2100, 2600) + bp(ee, 2900, 3400) * 0.6) * env(len(ee), .04, .12)
    burst = hp(noise(.05), 800) * np.exp(-t(.05) * 60) * 1.4
    p_ = np.concatenate([np.zeros(int(.07 * SR)), burst])
    w = np.concatenate([s_, l_ * env(len(l_), .02, .02), ee, p_, np.zeros(int(1.4 * SR))])
    w = reverb(w, 0.55, 1.4, 4000)
    r = w[::-1]
    return finish(trim_lead(r, -42)[:int(2.0 * SR)], -4, fade_out=0.02)


def wakeless_drone():
    """D1/A1 sub drone with slowly beating detuned saws under a moving dark filter. 7 s."""
    tt = t(7.0)
    x = np.sin(2 * np.pi * hz(26) * tt) * 1.2 + np.sin(2 * np.pi * hz(33) * tt) * 0.6
    for m, det in [(38, -.1), (38, .1), (45, .07), (50, -.06)]:
        x += (2 * ((hz(m + det) * tt + rng.uniform()) % 1) - 1) * 0.35
    lfo = 260 + 160 * np.sin(2 * np.pi * 0.11 * tt - 1.2)
    y = np.zeros_like(x); blk = 256
    from scipy.signal import sosfilt_zi
    z = None
    for i in range(0, len(x), blk):
        sos = butter(2, lfo[i], "low", fs=SR, output="sos")
        if z is None: z = sosfilt_zi(sos) * 0
        y[i:i + blk], z = sosfilt(sos, x[i:i + blk], zi=z)
    y = y * env(len(y), 0.35, 1.0) * (1 + 0.08 * np.sin(2 * np.pi * 0.37 * tt))
    y = reverb(y, 0.3, 1.4, 1200)
    return finish(y, -3)


PACKS = {
    "Lucid-Dreams": [("1-dream-pad", dream_pad), ("2-music-box-fragment", music_box),
                     ("3-sleep-breath", sleep_breath), ("4-shimmer-swell", shimmer_swell)],
    "The-Dream-Is-Watching": [("1-distant-lullaby", distant_lullaby), ("2-melting-clock", melting_clock),
                              ("3-reversed-whisper", reversed_whisper), ("4-wakeless-drone", wakeless_drone)],
}

if __name__ == "__main__":
    for pack, items in PACKS.items():
        total = 0
        for name, fn in items:
            p = os.path.join(OUT, pack, name + ".wav"); save(p, fn()); total += os.path.getsize(p)
        print(f"  {pack}: {total:,} B of samples (budget about 990,000 B)\n")
