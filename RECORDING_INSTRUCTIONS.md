# Acoustic Guitar IR Recording Guide

[English](RECORDING_INSTRUCTIONS.md) | [简体中文](RECORDING_INSTRUCTIONS.zh-CN.md) | [Back to README](README.md)

This guide is tailored for **Acoustic IR Generator (Desktop GUI & Batch CLI)** and reflects the actual DSP behavior and preflight thresholds of all 9 algorithms (`merged`, `vic_orig`, `cuki_py_*`, `octave_*`). Follow these steps to capture clean, accurate, pedal-ready acoustic guitar impulse responses.

> **Core Principle**: An IR is a **linear filter** that maps your direct pickup signal to your reference microphone signal. Whatever the microphone hears during capture is what the IR will try to recreate. You want a **clean, full-spectrum, noise-free, percussion-free, steady-posture** simultaneous take lasting **60–75 seconds**.

---

## 1. Setup & Signal Chain

### 1.1 Simultaneous Dual-Track Capture (Same Performance)

Record two independent mono tracks simultaneously from the exact same take:

| Track | Connection | Signal Chain Rules |
| --- | --- | --- |
| **Track 1: Pickup / Piezo** | Guitar output straight into your audio interface `Hi-Z` / `Inst` input or DI box | **Disable all FX** (compression, reverb, chorus, drive, external EQ). Set onboard preamp EQ to **Flat (center)**. If you use a dual-source pickup (piezo + SBT/internal mic), lock the blend to the **exact ratio you play live** and keep it unchanged when loading the IR. |
| **Track 2: Reference Mic** | Small-diaphragm condenser (SDC) or large-diaphragm condenser (LDC) into a clean preamp | **No compression, EQ, or reverb**. Software high-pass filtering is unnecessary (`merged` already prevents boosts and rolls off below 60 Hz); only engage a gentle `≤ 40 Hz` preamp HPF if your room has strong HVAC/floor rumble. |

### 1.2 Microphone Placement & Room

- **Classic Balanced Position**: Aim the mic at the **12th–14th fret neck-to-body joint**, **25–40 cm** away, optionally angled slightly toward the bridge.
  - **Avoid**: **Do NOT aim directly at the soundhole** — the strong 100–200 Hz air resonance there will make your IR boomy and muddy.
  - **Tonal Fine-Tuning**: Move slightly toward the bridge for extra warmth/body, or slightly toward the 12th fret for more clarity and chime.
- **Room Acoustics**: Choose a quiet room with soft furnishings (curtains, rugs, bed) and sit away from bare walls. Pronounced room reverb or standing waves captured by the mic will be baked into the IR.
- **Monitoring**: **Use closed-back headphones or mute your monitors completely.** Never let speaker audio bleed into the microphone, as it creates comb filtering and lowers cross-track correlation.

### 1.3 Export Format & Synchronization

- **Channels**: Export two separate **mono WAV** files (do not combine Pickup = L, Mic = R into a stereo file; if a multi-channel WAV is loaded, the tool extracts channel 1 with a warning).
- **Sample Rate**: **44.1 kHz** or **48 kHz**, identical on both tracks (most hardware pedals such as HX Stomp, NUX Optima Air / Pulse, Sonicake, and TC Impulse natively expect 48 kHz or 44.1 kHz).
- **Bit Depth**: **24-bit PCM** recommended (standard 24-bit offers 144 dB dynamic range, well beyond audio interface ADC limits; 32-bit Float is accepted but offers no quality gain on standard 24-bit interfaces).
- **Time Alignment**: Export both tracks with the **exact same start and end bounds** from your DAW.
  - `merged`'s GCC-PHAT auto-alignment searches up to **±50 ms** (normal 30 cm acoustic air delay is only ~0.9 ms and aligns accurately). Offsets larger than 50 ms or mismatched takes drop the correlation score below `0.15` and trigger a preflight warning.
- **Leading/Trailing Silence**: Trim long dead air at the start and end down to **≤ 0.5–1 s** identically on both tracks.

---

## 2. Levels & Gain Staging

| Metric | Target | Internal Tool Threshold & Effect |
| --- | --- | --- |
| **Peak Level** | **`-12 dBFS` to `-6 dBFS`** (loudest strum ≤ `-3 dBFS`) | Optimal signal-to-noise ratio with safe headroom |
| **Clipping Limit** | **Zero clipping** | Samples with `\|x\| ≥ 0.999` (~`-0.01 dBFS`) count as clipped. Exceeding `0.1%` raises a warning; `merged` drops clipped frames and `octave_jf45` skips clipped segments. Nonlinear clipping harmonics corrupt the spectral transfer function. |
| **Minimum Useful Level** | Normal playing peaks **well above `-15 dBFS`** | Preflight rejects silent audio (`RMS < -60 dBFS`). More importantly, **`octave_jf45` strictly requires analysis segment peaks ≥ `0.178` (`-15.0 dBFS`)** — overly quiet recordings cause `octave_jf45` to skip all segments and amplify high-frequency noise. |

**Practical Gain-Setting Routine**: Before recording, strum at your **loudest planned intensity** for 5 seconds and set both preamp gains so peaks hit **`-8` to `-6 dBFS`**. Do **not** touch either gain knob for the rest of the take.

---

## 3. Duration & Critical Time Windows

- **Recommended Total Duration: `60–75 seconds`** of continuous, steady playing.
- **Hard Algorithm Requirements** (directly from the codebase):

| Variant(s) | Minimum Duration | Internal Windowing Mechanism |
| --- | --- | --- |
| `merged`, `vic_orig` | ≥ 4 s / ≥ 2 s (≥ 30 s recommended) | More audio yields more robust Welch averaging and outlier rejection |
| `cuki_py_std` / `cuki_py_m` / `cuki_py_bld`<br>`octave_geq` / `octave_mph` / `octave_itp` | **≥ 20 s** (hard minimum) | Skips the first ~3 s and **specifically calibrates 1/3-octave GEQ on seconds 10–20** |
| `octave_jf45` | **≥ 51 s** (50.53 s @ 44.1 kHz; 46.42 s @ 48 kHz) | Slices 17 fixed segments × 131,072 samples and selects the first 4 odd segments meeting peak criteria |
| Preflight Max Duration | **≤ 600 s (10 minutes)** | Recordings longer than 10 minutes are rejected by preflight |

> **Pay Special Attention to Seconds 10–20 (Calibration Window)**:
> Both Cuki Python and Octave GEQ families always use **seconds 10 through 20** to compute 1/3-octave band energy differences. **Never pause, leave silence, or play thin single notes/mutes during seconds 10–20** — keep that window rich, full-range, and steady.

---

## 4. What to Play (Recommended 60–75 s Script)

The goal is clean, sustained string energy across the entire **70 Hz – 16 kHz** guitar spectrum so no frequency band is left under-excited:

1. **0–10 s | Open-Chord Strumming (Full-Spectrum Warmup)**
   - Strum open chords (`E / Em → G → C → D → A / Am`) evenly at a moderate tempo (2–4 strums per chord), letting all 6 strings ring to establish solid low-end fundamentals (down to ~82 Hz) and body resonance.
2. **10–25 s | Full Open Strumming + Even Arpeggios (Calibration Window)**
   - Alternate **medium-strength strumming** and **full fingerpicked arpeggios** across `C, G, D, Em, Am, F`. Keep level steady with zero silent gaps so seconds 10–20 cover lows, mids, and highs evenly.
3. **25–45 s | Moving Up the Neck (Low → 5th → 7th → 9th–12th Frets)**
   - Play barre chords, high-position open voicings, sixths/tenths, and arpeggios up the fretboard to thoroughly excite 1 kHz – 8 kHz upper mids and highs — ensuring the IR sounds natural for melodies and high voicings, not just cowboy chords.
4. **45–60 s | Smooth Full-Range Scale + A Few Natural Harmonics**
   - Play a legato scale (diatonic or chromatic) smoothly from the open 6th string (include D2 if you use Drop D) up to the 1st string 12th–15th fret, letting notes sustain naturally without staccato chopping. Add 2–3 clean natural harmonics at the 12th and 7th frets to fill narrow gaps between chord overtones.
5. **60–75 s | Everyday Playing Texture & Natural Decay**
   - Finish with your typical rhythm or fingerstyle groove and let the final chord ring out naturally.

### Pick or Fingers?
- Accurate estimation in the upper band (**4 kHz – 16 kHz**) requires clean high-frequency string transients.
- **Strummers / Flatpickers**: Use your usual medium-light or medium pick.
- **Fingerstyle Players**: Even if you normally play flesh-only, use **nails / back-of-nail strums** (or a light pick) during 0–25 s, or include plenty of clear upper-fret 1st/2nd-string notes so high frequencies have strong SNR.

---

## 5. Playing Precautions (Why Percussive Body Tapping Must Be Excluded)

### Bottom Line: **Do NOT include any body percussion / tapping!**

Many fingerstyle guitarists ask whether they should include kick/snare body taps, slaps, or AM techniques during IR capture.

**The answer is a firm NO**, due to acoustics and DSP math:
- An under-saddle piezo senses **vertical string pressure at the bridge saddle**, whereas a microphone captures **airborne sound radiated by the entire body**.
- During body taps (kick/snare), the `Mic / Piezo` ratio is **drastically skewed** (the mic picks up huge low-end thump or crisp slap transients that the piezo barely registers or sees with a completely different spectrum).
- Because the estimator cannot distinguish taps from strings, it interprets that mismatch as a massive required EQ boost, baking **boomy 80–150 Hz peaks or harsh upper-mid spikes** into the IR — making normal string playing muddy and prone to live stage feedback.
- **Best Practice for Fingerstyle Percussive Players**:
  1. Generate your IR from a **pure string-only, percussion-free** recording so the IR focuses purely on transforming piezo tone into natural acoustic wood tone.
  2. Handle live body percussion via a **dual-source soundboard transducer / internal mic**, or set your IR pedal's `IR Mix / Blend` around **70%–85%** (retaining a touch of dry direct transient punch).

### Technique Reference Table

| Category | Technique / Behavior | Recommended? | Why |
| --- | --- | :---: | --- |
| **❌ Never Include** | **Body percussion / tapping** (top, bridge, side hits; kick/snare) | **No** | Severely skews Mic/Piezo ratio; causes boomy lows, harsh highs, and live feedback |
| **❌ Never Include** | **Heavy slap / chuck / palm mutes / AM hits** | **No** | Broadband non-harmonic transients clip easily and distort the body transfer function |
| **❌ Never Include** | **Deliberate string squeaks, nail scrapes, heavy fret buzz** | **No** | Friction noise is much stronger in the mic than piezo, making the IR bright/scratchy |
| **❌ Never Include** | **Talking, humming, foot tapping, breath on mic, clothing rub, chair creaks** | **No** | Enters mic only, causing the algorithm to boost noise frequencies |
| **❌ Never Include** | **Swaying or shifting guitar-to-mic distance/angle** | **No** | Phase, proximity effect, and direct/room balance drift, blurring the averaged IR |
| **⚠️ Minimize** | **Tapping, artificial harmonics, extreme bends, huge dynamic swings** | **Avoid** | Tapping skews pickup response; very quiet passages lose SNR while huge spikes risk clipping |
| **✅ Recommended** | **Clean open/barre strums, full arpeggios, smooth full-neck scales, light natural harmonics** | **Yes** | Steady, linear, full-band excitation producing the most natural wooden resonance |

### Extra Tips
- **Tuning & Capo**: Record **without a capo** in your primary tuning (Standard, Drop D, DADGAD, etc.) so the 70–150 Hz bass region is properly excited.
- **Strings**: Use fresh, settled strings (broken in for 1–2 hours) rather than dead strings lacking energy above 8 kHz.
- **Hold Your Posture**: Stay as still as possible during the 60–75 s take so the mic stays locked on one sweet spot.

---

## 6. Pre-Import Quick Checklist

- [ ] **Synchronized Take**: Pickup and Mic are from the exact same take with identical start/end points (`≤ 50 ms` offset).
- [ ] **Correct Format**: Two separate **mono WAV** files at **44.1 kHz** or **48 kHz**, **24-bit PCM** recommended.
- [ ] **Healthy Levels**: Peaks around **`-12` to `-6 dBFS`**, **zero clipping**, and normal playing peaks clearly above **`-15 dBFS`** (for `octave_jf45`).
- [ ] **Full Duration**: **`60–75 s`** total, ≤ 1 s silence at ends, with **seconds 10–20** full and uninterrupted.
- [ ] **Clean Audio**: No body percussion, slap/chuck mutes, monitor bleed, room echo, or hum.
- [ ] **Verify in Software**: Check preflight for zero errors/clipping/low-correlation warnings, then use equal-loudness **A/B Audition** to judge `Merged` vs. baseline variants by ear.
- [ ] **Hardware Loader Note (e.g., NUX Optima Air NAI-5)**: Some hardware pedals re-normalize imported WAVs internally and ignore Peak/Unity scaling. See [docs/NUX_OPTIMA_AIR_NAI5_NOTES.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.md) for measured NAI-5 behavior and optimal gain staging.

---

## 7. FAQ: XY Stereo Summing & DAW Level Balancing

### 7.1 Should I record with an XY stereo pair and sum it to mono in a DAW?

- **Verdict**: **Workable, but not first choice.** A **single well-placed mono microphone** is still preferred. However, if you only own an XY recorder (e.g., Zoom H4n/H5/H6) or already have a coincident XY pair set up, XY is the **safest stereo technique to mono-sum**.
- **Why**:
  - At 25–40 cm, an acoustic guitar is an extended surface source, not a point source. Even coincident XY capsules sit 1–2 cm apart, so summing can gently soften highs (~5–12 kHz) and pick up slightly more room ambiance than a single cardioid mic.
  - Because inter-capsule time delay is minimal, summing matched-gain, in-phase XY tracks avoids severe phase cancellation and acts roughly like a wider-pattern single mic balancing neck clarity and bridge warmth.
- **What to Avoid**: **Never mono-sum spaced AB, ORTF, or dual-mic "12th fret + bridge" recordings.** Path-length differences cause severe comb filtering (hollow/tubular tone) that ruins the IR.
- **Practical Workflow**: If using XY, audition **`L only`**, **`R only`**, and **`L+R mono sum`** on headphones in your DAW, and export whichever single mono track sounds most natural and phase-clean.

### 7.2 Can I balance or normalize track levels in a DAW before generating IRs?

It depends on whether the processing is **static (linear)** or **dynamic (nonlinear)**:

| DAW Operation | Recommended? | Why |
| --- | :---: | --- |
| **Static Clip Gain / Peak Normalize** (e.g., normalize each track peak to `-6 dBFS`) | **✅ Yes (helpful if recorded quietly)** | Multiplying an entire track by a constant is strictly linear and preserves frequency response while helping quiet takes clear `octave_jf45`'s `-15 dBFS` (`0.178`) floor. *(Ensure original noise floor is clean; do not boost tiny recordings by 20–30 dB.)* |
| **Compressor / Limiter / Auto-Gain (AGC / Vocal Rider)** | **❌ Never** | Pickup and mic transients differ dramatically; dynamics processing varies the `Mic / Piezo` ratio over time and adds nonlinear distortion, breaking linear IR estimation. |
| **Static EQ** | **Pickup: ❌ Never; Mic: Generally No** | Keep the Pickup track 100% raw (matching live input into the IR). Keep the Mic track natural unless you deliberately want a gentle static cut (e.g., taming slight room mud) permanently baked into the IR. |
