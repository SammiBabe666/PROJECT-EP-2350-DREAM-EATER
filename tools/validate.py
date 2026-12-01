#!/usr/bin/env python3
"""
Validates each Dream Eater pack's fx-mic-disk/ folder against the EP-2350
config.json specification in the official guide
(teenage.engineering/guides/ep-2350), plus audio checks on any samples.

Two valid states per pack:
  * SAMPLES PENDING  - fx-mic-disk holds only config.json and the config has
                       no "samples" block (the unit uses its internal sounds).
  * COMPLETE         - config.json has a "samples" block and 1.wav-4.wav exist.

Exit code 0 = all packs pass. Warnings do not fail the run.
Usage: python3 tools/validate.py
"""
import json, os, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = ["Lucid-Dreams", "The-Dream-Is-Watching"]
DISK_BUDGET = 1_000_000          # guide: "approx. 1 MB" total

EFFECTS = {
    "DELAY":    {"time": (0.0, 1.1), "lowpass-cutoff": (0, 1), "highpass-cutoff": (0, 1),
                 "wet-level": (0, 1), "dry-level": (0, 1), "echo": (0, 1),
                 "cross-feed": (0, 1), "balance": (0, 1)},
    "DIST":     {"amount": (0.0, 40.0), "lowpass-cutoff": (0, 1), "highpass-cutoff": (0, 1), "mix": (0, 1)},
    "HARMONY":  {"dry-level": (0, 1), "pitch": (0.5, 2.0)},
    "LOWPASS":  {"cutoff": (0, 1)},
    "HIGHPASS": {"cutoff": (0, 1)},
    "SAMPLE":   {"speed": (0.0, 4.0), "pitch": (-24.0, 24.0), "level": (0, 1), "balance": (0, 1)},
    "REVERB":   {"dry-level": (0, 1), "wet-level": (0, 1), "time": (0, 1)},
    "RING":     {"frequency": (0.0, 20000.0), "mix": (0, 1)},
    "SSB":      {"frequency": (-20000.0, 20000.0)},
}
ONCE_PER_CHAIN = {"DELAY", "REVERB", "HARMONY", "SSB"}
PLAYMODES = {"oneshot", "hold", "startstop"}
LFO_SHAPES = {"sine", "square", "sawtooth", "random"}
MAX_FEEDBACK = 0.85              # house rule: delays always decay

errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)


def mod_span(kind, mod):
    """(low, high) offset a modulator can add. LFO assumed bipolar (worst case)."""
    d = mod["depth"]
    return (-abs(d), abs(d)) if kind == "lfo" else (min(0, d), max(0, d))


def check_mods(where, preset):
    lst = preset["list"]
    targets = {}                                   # (row, param) -> [spans]
    for kind in ("handle", "shake", "lfo"):
        if kind not in preset:
            if kind != "lfo":
                warn(f"{where}: no {kind} mapping")
            continue
        mod = preset[kind]
        if kind == "lfo" and mod.get("shape") not in LFO_SHAPES:
            err(f"{where} lfo: bad shape {mod.get('shape')}")
        if mod.get("target") == "lfo":
            if "lfo" not in preset:
                err(f"{where} {kind}: targets lfo but preset has no lfo")
            if mod.get("param") != "speed":
                err(f"{where} {kind}: lfo target only documented for 'speed'")
            elif preset["lfo"]["speed"] + min(0, mod["depth"]) < 0:
                err(f"{where} {kind}: lfo speed would go negative")
            continue
        row = mod.get("row")
        if not isinstance(row, int) or not 0 <= row < len(lst):
            err(f"{where} {kind}: row {row} out of range"); continue
        eff, p = lst[row]["effect"], mod.get("param")
        if p not in EFFECTS[eff]:
            err(f"{where} {kind}: '{p}' is not a parameter of {eff}"); continue
        if p not in lst[row]:
            warn(f"{where} {kind}: {eff}.{p} uses firmware default as base"); continue
        targets.setdefault((row, p), []).append(mod_span(kind, mod))
    # every modulator on the same parameter can act at once: check the sum
    for (row, p), spans in targets.items():
        eff, base = lst[row]["effect"], lst[row][p]
        lo, hi = EFFECTS[eff][p]
        a = base + sum(s[0] for s in spans)
        b = base + sum(s[1] for s in spans)
        if a < lo - 1e-9 or b > hi + 1e-9:
            err(f"{where}: {eff}.{p} can reach {a:.3f}..{b:.3f}, outside {lo}..{hi}")
        if eff == "DELAY" and p == "echo" and b > MAX_FEEDBACK + 1e-9:
            err(f"{where}: DELAY echo can reach {b:.2f} (house limit {MAX_FEEDBACK})")
    for e in lst:
        if e["effect"] == "DELAY" and e.get("echo", 0) > MAX_FEEDBACK:
            err(f"{where}: DELAY echo base above {MAX_FEEDBACK}")


def read_wav(path):
    with open(path, "rb") as f:
        h = f.read(12)
    if h[:4] != b"RIFF" or h[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    with wave.open(path) as w:   # PCM only; 32-bit float WAVs are flagged as unreadable
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(float) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        x = np.where(v >= 1 << 23, v - (1 << 24), v).astype(float) / (1 << 23)
    elif sw == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(float) - 128) / 128.0
    else:
        x = np.frombuffer(raw, dtype="<i4").astype(float) / 2 ** 31
    return sr, ch, sw * 8, n, x


def check_samples(pack, disk, cfg, raw_len):
    rows, total = [], raw_len
    for s in cfg["samples"]:
        if s.get("playmode") not in PLAYMODES:
            err(f"{pack}: bad playmode {s.get('playmode')}")
        path = os.path.join(disk, s["file"])
        if not os.path.exists(path):
            err(f"{pack}: missing {s['file']}"); continue
        size = os.path.getsize(path); total += size
        try:
            sr, ch, bits, n, x = read_wav(path)
        except Exception as e:
            err(f"{pack}/{s['file']}: unreadable WAV ({e})"); continue
        if sr > 96000 or ch not in (1, 2) or bits not in (8, 16, 24, 32):
            err(f"{pack}/{s['file']}: unsupported format {sr} Hz {bits}-bit {ch} ch")
        peak = 20 * np.log10(max(np.max(np.abs(x)), 1e-9))
        if peak > -0.9:
            err(f"{pack}/{s['file']}: peak {peak:.2f} dBFS (keep at least 0.9 dB headroom)")
        if abs(np.mean(x)) > 0.002:
            err(f"{pack}/{s['file']}: DC offset {abs(np.mean(x)):.4f}")
        lead = np.argmax(np.abs(x) > 10 ** (-50 / 20)) / sr / ch
        if lead > 0.03:
            warn(f"{pack}/{s['file']}: {lead*1000:.0f} ms leading silence")
        if s["playmode"] == "startstop" and abs(x[-1] - x[0]) > 0.05:
            warn(f"{pack}/{s['file']}: possible loop-seam click")
        rows.append((s["pos"], s["file"], sr, bits, ch, n / sr, size, peak, s["playmode"]))
    if sorted(s["pos"] for s in cfg["samples"]) != [0, 1, 2, 3]:
        err(f"{pack}: sample pos must be 0-3, each once")
    if total > DISK_BUDGET:
        err(f"{pack}: disk payload {total:,} B exceeds budget {DISK_BUDGET:,} B")
    return rows, total


def check_pack(pack):
    disk = os.path.join(ROOT, pack, "fx-mic-disk")
    raw = open(os.path.join(disk, "config.json"), encoding="utf-8").read()
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as e:
        err(f"{pack}: config.json is not strict JSON: {e}"); return None
    if set(cfg) - {"name", "samples", "presets"}:
        err(f"{pack}: unknown top-level keys {set(cfg) - {'name', 'samples', 'presets'}}")
    files = sorted(f for f in os.listdir(disk) if not f.startswith("."))
    if "samples" in cfg:
        state = "COMPLETE"
        if files != ["1.wav", "2.wav", "3.wav", "4.wav", "config.json"]:
            err(f"{pack}: fx-mic-disk should hold config.json + 1.wav-4.wav, has {files}")
        rows, total = check_samples(pack, disk, cfg, len(raw.encode()))
    else:
        state = "SAMPLES PENDING (internal sounds)"
        if files != ["config.json"]:
            err(f"{pack}: no samples block, but fx-mic-disk holds {files}")
        rows, total = [], len(raw.encode())

    presets = cfg["presets"]
    if sorted(p["pos"] for p in presets) != [0, 1, 2, 3]:
        err(f"{pack}: preset pos must be 0-3, each once")
    for p in presets:
        where = f"{pack} FX{p['pos'] + 1} '{p.get('name')}'"
        names = [e["effect"] for e in p["list"]]
        for i, e in enumerate(p["list"]):
            eff = e["effect"]
            if eff not in EFFECTS:
                err(f"{where}: unknown effect '{eff}'"); continue
            for k, v in e.items():
                if k == "effect": continue
                if k not in EFFECTS[eff]:
                    err(f"{where}: row {i} {eff} has unknown param '{k}'"); continue
                lo, hi = EFFECTS[eff][k]
                if not lo <= v <= hi:
                    err(f"{where}: {eff}.{k}={v} outside {lo}..{hi}")
        for eff in ONCE_PER_CHAIN:
            if names.count(eff) > 1:
                err(f"{where}: {eff} used more than once")
        if "SAMPLE" not in names:
            err(f"{where}: no SAMPLE row - samples would be silent")
        check_mods(where, p)
        trig = p.get("trigger", {}).get("row")
        if trig is not None and names[trig] != "SAMPLE":
            err(f"{where}: trigger row {trig} is {names[trig]}, expected SAMPLE")
    return cfg, state, rows, total


def main():
    for pack in PACKS:
        res = check_pack(pack)
        if not res: continue
        cfg, state, rows, total = res
        print(f"\n== {pack}  ({cfg['name']})  {state}  payload {total:,} B of {DISK_BUDGET:,} B")
        for r in rows:
            print(f"  slot {r[0] + 1}  {r[1]:<6} {r[2]} Hz {r[3]}-bit {r[4]}ch {r[5]:6.2f}s "
                  f"{r[6]:>9,} B  peak {r[7]:6.2f} dBFS  {r[8]}")
        for p in cfg["presets"]:
            print(f"  FX{p['pos'] + 1} {p['name']:<16} " + " > ".join(e["effect"] for e in p["list"]))
    print()
    for w in warnings: print("WARN ", w)
    for e in errors: print("ERROR", e)
    print("RESULT:", "PASS" if not errors else f"FAIL ({len(errors)} errors)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
