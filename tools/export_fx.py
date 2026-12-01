#!/usr/bin/env python3
"""
Exports each preset in a pack's config.json to <pack>/FX/<nn>-<name>.json.

These are reference copies for reading, sharing, or pasting a single FX into
another config.json "presets" array (change "pos" to the slot you want).
The device itself only reads fx-mic-disk/config.json.
Usage: python3 tools/export_fx.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for pack in ["Lucid-Dreams", "The-Dream-Is-Watching"]:
    cfg = json.load(open(os.path.join(ROOT, pack, "fx-mic-disk", "config.json")))
    out = os.path.join(ROOT, pack, "FX")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".json"):
            os.remove(os.path.join(out, f))
    for p in cfg["presets"]:
        slug = re.sub(r"[^a-z0-9]+", "-", p["name"].lower()).strip("-")
        path = os.path.join(out, f"{p['pos']+1:02d}-{slug}.json")
        with open(path, "w") as fh:
            json.dump(p, fh, indent=2)
            fh.write("\n")
        print(path.replace(ROOT + "/", ""))
