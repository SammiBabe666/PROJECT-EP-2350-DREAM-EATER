# DREAM EATER — EP-2350 FX Collection by Nola Drift

Two dreamlike performance FX packs for the **teenage engineering EP-2350 FX MIC**.

Dream pop, ethereal vocals, lucid dreaming, sleep paralysis, floating voices, shimmer, soft distortion: a beautiful dream that slowly becomes something you can't quite explain. These packs are the softer, more atmospheric side of the Nola Drift Witch House and Industrial collections.

| Pack | Idea | Feels like |
|---|---|---|
| **01 · LUCID DREAMS** | Drifting into a beautiful, surreal dream | Pillow-soft closeness, airy echoes, a voice that floats away, a dark reverb you can't wake from |
| **02 · THE DREAM IS WATCHING** | The dream starts peacefully, then behaves wrong | Hazy memory, a reflection that isn't you, time melting, sinking past the point of waking |

The orange button's **no-effect position is CLEAN**, the completely unaffected mic signal. It's built into the hardware, so nothing can colour it.

Each pack also has **four original samples** on the white button, synthesized from scratch and approved by Nola Drift (see [Sample Inventory](Documentation/Sample-Inventory.md)).

---

## 01 · LUCID DREAMS

| Orange | FX | What it does | Handle | Shake |
|---|---|---|---|---|
| 0 | **CLEAN** | Unaffected mic | — | — |
| 1 | **PILLOW TALK** | Close, warm, softly chorused voice in a small airy room | Natural voice → dreamy chorus softness | Brief bloom of the room |
| 2 | **LUCID ECHO** | Airy, high-passed ping-pong echoes drifting across the stereo field into a soft hall | Echo intensity: brings the repeats forward | Cascading feedback |
| 3 | **WEIGHTLESS** | A pitched twin rises out of the voice while a slow frequency-shift drift unmoors it | Lifts the twin from unison up to a fifth | Sudden upward frequency-shift lift |
| 4 | **SLEEP PARALYSIS** | Long dark reverb with an irregular, heartbeat-like throb under the voice | Closes the darkness in (and pushes the voice away) | Overwhelming reverb wash |

## 02 · THE DREAM IS WATCHING

| Orange | FX | What it does | Handle | Shake |
|---|---|---|---|---|
| 0 | **CLEAN** | Unaffected mic | — | — |
| 1 | **MEMORY BLOOM** | Band-limited, softly saturated voice whose focus flickers like an old memory | Thickens the haze | Sudden bloom of echoes |
| 2 | **MIRROR VOICE** | A slightly-wrong twin behind glass: detuned double through a shimmering metallic comb | The reflection replaces you | The reflection drops an octave |
| 3 | **MELTING HOURS** | Slow seasick pitch drift over smeared repeats | Sags the voice down (up to about a fourth) | Echo time lurches: repeats stretch and dive |
| 4 | **WAKELESS** | Slightly frequency-shifted voice into bending echoes and a long hall | Dissolves the direct voice into the dream | Echoes swell until they envelop everything |

---

## Install

1. Remove the lower lid, connect USB-C, press the handle to power on. The **fx-mic disk** drive mounts.
2. Back up what's on the drive.
3. Copy **all five files inside** `Lucid-Dreams/fx-mic-disk/` **or** `The-Dream-Is-Watching/fx-mic-disk/` to the root of the drive.
4. **Eject.** The unit restarts with the pack.

One pack fits at a time. Full steps, recovery and the sample-approval workflow: [Documentation/Installation.md](Documentation/Installation.md).

## Documentation

- [Installation](Documentation/Installation.md)
- [Performance Guide](Documentation/Performance-Guide.md): how to play each FX, handle and shake
- [Technical Specifications](Documentation/Technical-Specifications.md): every parameter, signal flow, hardware limitations and compromises
- [Sample Inventory](Documentation/Sample-Inventory.md): the eight samples and how they were made
- Pack notes: [Lucid Dreams](Lucid-Dreams/Documentation/README.md) · [The Dream Is Watching](The-Dream-Is-Watching/Documentation/README.md)

## Compatibility

- teenage engineering **EP-2350 FX MIC**, built against the official guide at teenage.engineering/guides/ep-2350. Latest firmware recommended (eject-to-reload needs 1.0.5+).
- Uses only documented effects and parameters: `SAMPLE`, `HIGHPASS`, `LOWPASS`, `DIST`, `DELAY`, `REVERB`, `HARMONY`, `SSB`, `RING`. No `BUS` routing, filter `Q`, `duck` or other firmware-specific keys.

## Repository

```
├── Lucid-Dreams/
│   ├── fx-mic-disk/      ← copy these files to the device
│   ├── FX/               one reference JSON per effect
│   ├── Samples/          the same 4 samples with descriptive names
│   └── Documentation/    pack notes
├── The-Dream-Is-Watching/  (same layout)
├── Documentation/
└── tools/
    ├── validate.py         checks configs + samples against the EP-2350 spec
    ├── generate_samples.py synthesizes the samples from scratch (deterministic)
    ├── install_samples.py  installs approved WAVs and adds the samples block
    └── export_fx.py        writes the per-FX reference JSONs
```

---

More Nola Drift FX-MIC packs: [unofficial TE FX-MIC hub](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub) · Support: [buymeacoffee.com/sammibabe666](https://buymeacoffee.com/sammibabe666)

Not affiliated with teenage engineering. Licensed as described in [LICENSE](LICENSE).

## Compliance

Self-audited for intellectual property, licensing and trademark issues on 14 December 2026: see [COMPLIANCE_AUDIT.md](COMPLIANCE_AUDIT.md).
