# Sample Inventory — approval required

Nola Drift provides every sound in this collection. **Nothing is generated, substituted or installed without her approval.** Each slot below is a *proposal* for what the sound should be. Supply a file (or approve a replacement), and it's installed with `tools/install_samples.py` only after it's marked **APPROVED**.

Until then, each pack's `config.json` has no `samples` block and the white button plays the EP-2350's internal sounds.

## Format and budget

- WAV, mono preferred (stereo doubles the size), 16-bit, **22.05 kHz** (warm and fits the budget) or 32 kHz for brighter material.
- Peak no higher than −1 dBFS, no DC offset, no silence at the start of one-shots. Loops (`startstop`) should cross zero at both ends so they don't click.
- About **990 KB per pack** for all four samples together: roughly 22 s of mono 16-bit audio at 22.05 kHz. Suggested split below.

## PACK 01 · LUCID DREAMS

| White | Proposed sound | Role in the pack | Playmode | Suggested length | Status |
|---|---|---|---|---|---|
| 1 | **Dream Pad**: soft, slowly evolving ambient chord bed (dream-pop pad, e.g. major 7th or sus2) | A cushion to sing over. Sounds best through Lucid Echo and Sleep Paralysis. | startstop (seamless loop) | 8 s | ⏳ awaiting file |
| 2 | **Music Box Fragment**: a few delicate music-box or celesta notes | Nostalgic sparkle. Try it through Weightless with the handle up. | oneshot | 3 s | ⏳ awaiting file |
| 3 | **Sleep Breath**: your own slow inhale/exhale or a soft sigh, close-mic'd | Intimacy and the edge of sleep. Through Pillow Talk it becomes a lullaby breath. | oneshot | 3 s | ⏳ awaiting file |
| 4 | **Shimmer Swell**: airy, bright tone that swells while held (bowed glass, sine choir, reversed bell) | Held under a phrase as a glowing halo. | hold | 8 s | ⏳ awaiting file |

## PACK 02 · THE DREAM IS WATCHING

| White | Proposed sound | Role in the pack | Playmode | Suggested length | Status |
|---|---|---|---|---|---|
| 1 | **Distant Lullaby**: a hummed or played lullaby phrase, slightly detuned, far away | The peaceful start of the dream. Memory Bloom makes it a half-remembered tune. | startstop (loop) | 8 s | ⏳ awaiting file |
| 2 | **Melting Clock**: a clock tick, slightly uneven or slowing | Time going wrong. Through Melting Hours the ticks stretch and sag. | startstop (loop) | 3 s | ⏳ awaiting file |
| 3 | **Reversed Whisper**: your own whisper (a word or name), reversed | "Something is watching." Through Mirror Voice it becomes a second presence. | oneshot | 2 s | ⏳ awaiting file |
| 4 | **Wakeless Drone**: deep, slow, dark drone with soft movement | The floor dropping away. Held while Wakeless's handle dissolves the dry voice. | hold | 8 s | ⏳ awaiting file |

## Approval workflow

1. Send the WAV for a slot (or say "use my existing *X*" from an earlier pack, such as your recorded whispers and breaths in WitchHouseFXforep2350).
2. It's checked for format, level, clicks and size, and you hear it in context.
3. You reply **approve** or **change it**. Only then does its Status above become ✅ APPROVED.
4. When all four slots in a pack are approved:
   ```
   python3 tools/install_samples.py Lucid-Dreams 1.wav 2.wav 3.wav 4.wav
   python3 tools/validate.py
   ```
   This copies them into `fx-mic-disk/` as `1.wav`–`4.wav`, keeps descriptive copies in `Samples/`, and adds the `samples` block to `config.json` with the playmodes above.

Want a different sound for any slot? Change this table first, then the matching line in `PLAN` in `tools/install_samples.py`.
