# Video repair guide

## Establish evidence

Use the script's decoded sizes to find encoded dimension switches. A constant frame size can contain a blurry, upscaled, or heavily compressed segment. Confirm local quality drops by viewing full-size crops of stable details from nearby frames in the same shot. Compare movement against the intended animation cadence, especially on holds and deliberate step animation. Check suspected duplicated motion with frame strips or local frame matching, and check repeated words by listening to the actual audio to rule out transcript duplication.

Use candidate timestamps to pull short review sections. If video or audio playback is unavailable, use image strips, keyframe crops, audio waveforms, subtitle data, and time-aligned speech recognition as supported. A transcript supports word and cue review. Evaluate delivery and sync against playback or reliable landmarks whenever possible.

For each actual defect, retain the playback time range, evidence, reference if one exists, and the intended change. Preserve shot order, story beats, title design, color grade, language, and assigned voice. A finished video may contain separate dialogue, music, and effects tracks or a single mix. Identify which track carries the defect before editing.

## Choose the smallest effective repair

| Confirmed issue | Repair |
| --- | --- |
| Glitch or missing frame | Replace from clean source frames or rerender the affected range when source assets are available. If the gap is short and bounded by matching motion, test local interpolation within the shot. Check edges, hands, faces, and lettering for warping. |
| Repeated motion or accidental freeze | Remove a confirmed duplicated range from picture and linked audio/captions together when runtime may change. For fixed runtime, restore clean frames or use a matching hold or bridge in the same shot if playback supports it. |
| Building, clothing, prop, or character changes | Repair the project layer or track a matching clean patch from reference footage. Match geometry, occlusion, lighting, and grain. Check the patch frame by frame through movement and cuts. Leave an uncertain detail intact and record the missing reference. |
| Incorrect, changing, or mistimed text | Correct editable text and subtitle cues using the script and audio. Preserve formatting and placement. For baked-in captions or signs, replace the region using clean background and matched type when the replacement can be verified. Keep the meaning and spelling of unverified signs or names. |
| Fixed dialogue delay | Measure it against landmarks near the start, middle, and end. Shift the affected track only. Check the first and last words for clipping and use the command below for a confirmed first-track offset in a compatible container. |
| Changing dialogue delay | Use multiple landmarks and retime only the affected audio, picture, or caption sections. Apply short fades on audio edits and verify mouth movements and cue boundaries after rendering. |
| Repeated words or poor delivery | Remove accidental repetitions at natural phrase edges. Use room tone or a short crossfade and handle linked picture and captions. Adjust dialogue level, pauses, and timing surgically. If emphasis or pronunciation requires a new read, use a clean alternate take or a user-approved replacement voice when available. |
| Local sharpness or resolution loss | Use the higher-quality project source or replacement shot first. Apply restrained localized restoration if it improves real legibility and texture. Check edges for halos and details for smearing. A larger export canvas does not restore missing detail. |
| Decode or container errors | Try a lossless remux when the elementary streams decode cleanly. Recover isolated damaged sections from a clean source or bridge a short verified gap. Check the resulting export with strict decoding. |

For a picture correction without source project access, use frame-exact trim and compositing on the affected shot with the original light, geometry, and camera motion. If total duration changes, map source times to the new timeline for audio, captions, and chapters. Preserve frame timestamps when variable cadence is intentional. For fixed runtime, compare decoded duration and key cue positions to the requested runtime at export.

### Bundled first-track audio edit

```bash
python3 scripts/video_qc.py audio input.mp4 output.mp4 --shift-ms 120 --gain-db -2
```

Positive shift delays the first audio track. Negative shift advances it. Provide either or both measured values. The command writes a new compatible MP4, MOV, or MKV, copies picture and other streams, and uses AAC for the adjusted track. Edge trimming or silence padding keeps track length during a shift. Verify the original and final dialogue edges, and check gain against measured peaks to avoid clipping. Use specialized editing for drifting offsets, stem-specific edits, unknown track duration, audio formats the target container cannot copy, or caption timing changes.

## Verify and deliver

- Re-run the audit on the rendered file. Require a clean strict decode for the inspected tracks. Check any alternate streams that were changed as well.
- Inspect before and after at the timestamp of each repair. Check transitions, framing, colors, rotation, captions, intentional motion, and unexpected artifacts. Keep the strongest verified export if a proposed repair looks worse.
- Confirm aspect ratio, displayed dimensions, cadence, requested runtime, audio tracks, and subtitle behavior. Listen across edits for clicks, missing syllables, level jumps, or newly shifted dialogue. Play the full export with sound when the environment supports it.
- Return the edited file with a short summary of verified changes and any source or tool limitation that affects the delivery.
