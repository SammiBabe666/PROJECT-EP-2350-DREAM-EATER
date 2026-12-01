#!/usr/bin/env python3
"""
Installs Nola Drift's APPROVED samples into a pack.

Only run this after a sample has been approved in Documentation/Sample-Inventory.md.
It copies four WAVs into <pack>/fx-mic-disk/ as 1.wav-4.wav (and a descriptive
copy into <pack>/Samples/), adds the "samples" block to config.json with the
playmodes from the inventory, then you run tools/validate.py.

Usage:
  python3 tools/install_samples.py Lucid-Dreams a.wav b.wav c.wav d.wav
  python3 tools/install_samples.py The-Dream-Is-Watching a.wav b.wav c.wav d.wav
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# slot order, descriptive name, playmode - mirrors Documentation/Sample-Inventory.md
PLAN = {
    "Lucid-Dreams": [
        ("dream-pad", "startstop"),
        ("music-box-fragment", "oneshot"),
        ("sleep-breath", "oneshot"),
        ("shimmer-swell", "hold"),
    ],
    "The-Dream-Is-Watching": [
        ("distant-lullaby", "startstop"),
        ("melting-clock", "startstop"),
        ("reversed-whisper", "oneshot"),
        ("wakeless-drone", "hold"),
    ],
}


def main():
    if len(sys.argv) != 6 or sys.argv[1] not in PLAN:
        sys.exit(__doc__)
    pack, srcs = sys.argv[1], sys.argv[2:]
    disk = os.path.join(ROOT, pack, "fx-mic-disk")
    named = os.path.join(ROOT, pack, "Samples")
    os.makedirs(named, exist_ok=True)
    for i, (src, (slug, _)) in enumerate(zip(srcs, PLAN[pack])):
        if not src.lower().endswith(".wav") or not os.path.isfile(src):
            sys.exit(f"not a WAV file: {src}")
        shutil.copyfile(src, os.path.join(disk, f"{i + 1}.wav"))
        shutil.copyfile(src, os.path.join(named, f"{i + 1}-{slug}.wav"))
    path = os.path.join(disk, "config.json")
    text = open(path, encoding="utf-8").read()
    json.loads(text)
    block = ',\n'.join(
        f'    {{ "pos": {i}, "file": "{i + 1}.wav", "playmode": "{mode}" }}'
        for i, (_, mode) in enumerate(PLAN[pack]))
    text = re.sub(r'\n  "samples": \[.*?\n  \],', '', text, flags=re.S)
    text = text.replace('\n  "presets": [', f'\n  "samples": [\n{block}\n  ],\n  "presets": [', 1)
    json.loads(text)
    open(path, "w", encoding="utf-8").write(text)
    print(f"{pack}: samples installed. Now run: python3 tools/validate.py")


if __name__ == "__main__":
    main()
