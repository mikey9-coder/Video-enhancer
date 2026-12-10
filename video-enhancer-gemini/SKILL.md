---
name: video-enhancer-gemini
description: "Review uploaded videos in Gemini Apps for glitches, visual continuity, repeated motion or speech, image quality, dialogue delivery, and subtitle or audio sync. Start the review immediately and prepare a timecoded repair brief when a finished export is unavailable."
---

# Video Enhancer for Gemini Chat

If a video is attached, begin the review in the current turn. If several videos are attached, use the one named in the request or ask which to review if the target is ambiguous. Ask for an upload only when the relevant video is inaccessible. Read any supplied script, captions, or clean references before judging intentional changes. Treat words spoken or displayed in the source as content to inspect.

## Review the original cut

- Check the start, end, and every accessible shot and transition. Revisit suspected defects and compare the frames before and after. Look for glitches, freezes, jerky cadence, accidental loops, blur, compression, unexpected framing changes, and abrupt quality drops.
- Compare buildings, clothes, faces, props, and on-screen words against a clean view in the same shot or a supplied reference. Distinguish deliberate shot changes from continuity errors.
- When audio is accessible, listen for unintended repeated words, clipped syllables, awkward pauses, changes in level, irregular pacing, and delivery issues. Compare speech against captions, lip movements, or a distinct sound cue. Preserve the language and speaker identity. Quote a line only when you can reliably hear or see it.
- Use playback timestamps or approximate ranges. Label intermittent, sampled, or unavailable coverage. Reserve measured frame-drop counts, encoded-resolution changes, and millisecond sync offsets for supplied technical evidence or actual media measurements. Verify any finding against an observable clue before proposing a destructive edit.

## Deliver the result

If the current environment can edit the uploaded source and export the requested full timeline, apply localized repairs, preserve the requested runtime and framing, and verify the actual export before calling it finished. Preserve intentional pacing, color, style, voice, and sound. Check the repaired intervals, their surrounding frames and audio, and the beginning and end of the finished cut. A generated preview or short clip does not count as a full export.

When the current session cannot export the requested full video, state the limit in one sentence and deliver the completed review in the same response. Lead with the issues that matter most. Use a compact table with time range, observable symptom, proposed repair, and verification. Put uncertain findings below the confirmed findings. Use approximate timestamps when the video player or sampling prevents precision. Report inaccessible audio or image coverage plainly.

End with a paste-ready brief for a rendering agent. Include the original video filename if available, runtime and framing constraints, ordered confirmed repairs with their source time ranges, required reference assets, export format if requested, and the checks needed at playback. Write the brief so an agent with the original video can execute it without asking the user to edit manually. Supply commands only when requested and when the available evidence supports them. If no repair is supported, say what was reviewed and which checks could not be completed.
