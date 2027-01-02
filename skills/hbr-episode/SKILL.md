---
name: hbr-episode
description: End-to-end production of a «حبر وسالفة» episode — Saudi-dialect narrated story with hand-drawn ink illustrations in 2.5D parallax, the owner's own voice, scored music sections with transitions, motion-graphics inserts, a moving hook, 1440p export, thumbnail, publish kit and native vertical shorts. Use for any new episode or re-cut of the channel ("حلقة جديدة", "نبدأ المقطع", "سوّ الفيديو", "حبر وسالفة"), and when improving the channel's pipeline.
---

# حبر وسالفة — episode pipeline

One folder per episode: `output/<slug>/`. Run every script **from that folder**. `SK` = this skill's folder.
Shared channel assets live in `output/channel/` (intro, music library, SFX library, avatar/banner).
**Back up after every stage** (drawings, recording, Flow clips, music, final): `bash "$SK/scripts/backup_assets.sh" <episode> [channel]`.
`output/` is gitignored and the cloud container can be replaced without warning (Dec 2026: a whole episode's drawings,
the intro, the music and SFX libraries were lost). Restore with `git clone --depth 1 -b hbr-assets` of general-skills.
**Font: Thmanyah, the owner's default for all work since 30 Dec 2026** (`scripts/brand_fonts.py`, used by `mg.py` and `shorts.py`): **Thmanyah Sans** for captions and on-screen text, **Serif Display** for titles and thumbnail headlines, **Serif Text** for long text such as quotes. The files are free to use but not to upload or share: keep them only in `output/channel/fonts/thmanyah/`, never in Git; if they are missing, ask the owner for the zip instead of switching font. Episodes delivered earlier stay on Amiri: `HBR_FONT=amiri` for a fix inside one of them.
Lessons from the first two episodes are in [references/lessons.md](references/lessons.md): read it first.

## 0. Pick the story and plan the episode

- Topics: true stories with a twist (football, crime, secrets). Check that published reporting supports every claim.
- Study what already works in the niche before choosing: `python3 "$SK/scripts/competitors.py" --search "<topic in Arabic>"
  [--channel URL] [--top 12] --out research/competitors`. It ranks videos by views a day and writes `report.md`
  (title shape, length, comments per thousand, the first ~35 s as said, words a minute). Read it and write the owner
  the lessons: which hooks open the strongest videos, what the titles promise, which stories are not yet told
  in Saudi dialect. Uses yt-dlp only (no login, no credits); the script uses the embedded-player client because
  cloud IPs get YouTube's bot check.
- Structure every long video: **hook (≤30 s, the most dramatic moment, told out of order) → channel intro → story**.
  The hook ends on a question; the story answers it at the end.
- Words follow the shared writing skill `story-writer` (one copy, `general-skills` repo, branch `main`, folder `story-writer`): its simplicity rule, long-video section and checklist for the episode, its short-video section for the shorts. It never changes an approved script.
- Write for the ear and give the owner a performance copy with delivery marks: [references/narration.md](references/narration.md).
- Write `scenes.json`: `[{"ar": "<Saudi-dialect narration>", "img": "<English image prompt>"}]`, one drawing per
  scene, a scene every 10–20 s of narration. Image prompts follow the channel style in
  [references/style.md](references/style.md) (noir graphic-novel painting, one crimson accent; collage accents on hooks
  and chapter openers); describe what is seen, never ask for text in the image.
- Mark in `episode.json` (see `scripts/mix.py` docstring for the full schema):
  - `alts` — second drawings, `{"scene": 3, "img": "03b", "word": "موظفين"}` (or `"at"`; `"at": 0` opens the scene on it):
    a hard cut to `plates/03b` on that word. Owner's rules: **no picture longer than 8–10 s** (a scene over 12 s of voice,
    ~18 words, needs a second drawing, a Flow clip or a full-frame graphic; `plan` lists offenders), and in the hook a
    new picture every 3–4 s once the Flow clip ends. Never `"hold": true` on the hook clip: it froze 15 s in episode 163.
  - `music` sections (see [references/music.md](references/music.md)),
  - `motion` — 2–3 scenes that become real moving shots ([references/motion-hooks.md](references/motion-hooks.md)),
  - `graphics` — stat cards, name tags, timeline, map, quotes (below),
  - `characters` — recurring people that need a reference sheet ([references/characters.md](references/characters.md)).
- Plan the shorts at the same time and draw their key scenes vertical ([references/vertical-shorts.md](references/vertical-shorts.md)).

## 1. Drawings

1. Character sheets first for recurring people, then every scene: `python3 "$SK/scripts/draw.py" prompts.txt imgs/`
   (gpt-image-2, one request per scene, 3 at a time, resumable; a refused prompt is reported FAILED and the rest
   go on: rephrase it and rerun). Use the `gpt-image-2` skill with `--image` <sheet> for scenes with a recurring face.
2. Look at a contact sheet of all scenes before going on; redo the weak ones.
3. Upscale: `python3 "$SK/scripts/upscale.py" imgs/ plates/` (SeedVR on fal → `plates/NN/plate.jpg` 2560×1440).
4. Depth: `bash "$SK/../parallax/scripts/depth.sh" plates/NN/plate.jpg plates/NN/depth.png` per scene.

No fal credit for SeedVR? `python3 "$SK/scripts/upscale_free.py" plates imgs/16.png ...` does it on the CPU for nothing, close enough to mix
with SeedVR plates in one episode. (`upscale.py` falls back to plain Lanczos, which is softer: its log says `local`.)

## 2. Voice

The owner records the narration (their own voice is the channel's voice) and sends `real/raw.m4a`.
- Word timings: ElevenLabs Scribe (`creative_transcribe_audio`) → `real/stt.json`, or Whisper via
  `npx hyperframes transcribe`. Ask before spending ElevenLabs credits.
- Then re-time the words: `python3 "$SK/scripts/word_times.py"` (short windows, free). A long Whisper pass drifts by up to a
  second and squeezes sentences; cuts, captions and picture changes all land on these times.
- A strong moment: `"holds": [{"scene": 18, "word": "قرابة", "len": 1.6}]` (silence before a word) and
  `"music_drops"` (the music goes silent there, see `mix.py`) in `episode.json`.
- Pickups (scenes recorded later, or a take of an older script): `python3 "$SK/scripts/splice_takes.py" splice_plan.json`
  stitches main take + pickup into `real/raw.m4a` + `real/stt.json` in script order (scenes found by their words,
  pickup level matched to the main take), then align as usual. Check `align_real.py --check` per scene first: a low
  match on a run of scenes means the owner read another version of the script.
- `python3 "$SK/scripts/align_real.py" --check` (match rate, retakes), then without `--check`
  → `parallax_real/voice.wav` + `align.json`. It shortens pauses > 0.75 s but never cuts a "pause" that still has
  voice in it (Whisper mistimes words; that bug once cut a player's age out of a sentence).
- Listen to the joins around every removed pause in the first minute before rendering.

## 3. Picture

Eye rhythm first: [references/rhythm.md](references/rhythm.md). No drawing drifts on screen for long; cuts inside a
scene (wide → punch-in → move → far detail), kinetic beats on the key words, cut-out objects, overlays and Flow shots
keep the eye fed.

```sh
export WORK=$PWD/parallax_real
python3 "$SK/scripts/pipeline.py" plan            # shots.json: a new framing every SHOT s (3.5 long, 2.5 shorts)
python3 "$SK/scripts/pipeline.py" render          # one HyperFrames render per scene, resumable
```
Rendering is ~2 frames/s on CPU (an 18-min episode ≈ 4 h). Run it in the background; a 2-hour limit kills it,
just start it again — finished scenes are skipped. Merge two shots of a scene by editing `shots.json` when a cut
lands mid-sentence.

- **Moving shots**: `python3 "$SK/scripts/motion.py" plates/NN/plate.jpg veo/NN.mp4 "<motion only>"` then splice
  over the parallax scene with `xfade` so the action peaks on the spoken word ([motion-hooks](references/motion-hooks.md)).
- **Graphics**: `python3 "$SK/scripts/mg.py" <stat|name|timeline|map|quote> '<json>' out.(mp4|webm)`.
  `.mp4` = full card (cut it in as its own beat), `.webm` = transparent overlay (name tags on a scene).
  Episode accent: graphics and the shorts end card use crimson; for an episode with another accent colour (e.g. a blue
  diamond) run mg_all.py and shorts.py with `HBR_ACCENT=#2f6bff`. Avoid «≈» in Arabic labels (it flips); write «قرابة».
  Templates: stat, name, timeline, map, quote, kinetic, board, chart, trace (red ink circles/arrows on a detail), chapter (ink-flood
  part title that parks in the corner), dots (one dot per unit, hits turn red), stamp, measure (ruler), cctv.
  Use: a chapter card on every part change, a name tag the first time each key person appears, a stat/dots/measure
  for every number the viewer must remember, a trace when the sentence points at a detail, cctv for scenes retold
  from real footage. Fast explainer beats (`kinetic`, `board`, `chart`) follow
  [references/kinetic-style.md](references/kinetic-style.md): the main graphic language of shorts. 12–20 per episode; only where it makes the sentence land harder; never two at once.
  Plan them in `episode.json` "graphics" (scene, at = seconds into the scene, tpl, params, dur).
  Overlay: `ffmpeg -i video/NN.mp4 -c:v libvpx-vp9 -i tag.webm -filter_complex "[0][1]overlay=enable='between(t,1,5)'" ...`
  (keep the scene's exact frame count).

Render every planned graphic: `python3 "$SK/scripts/mg_all.py"` (entries anchored to a spoken word with `"word"`).
Put it together per scene: `WORK=$PWD/parallax_real python3 "$SK/scripts/compose.py"` dissolves the moving shots in
(`episode.json` "motion": scene, file, at, len) and lays the graphics ("graphics", files from `mg.py` in `mg/`),
writing `video_comp/`; assemble with `VDIR=video_comp`.

**Protect heads**: list a `"keep"` box (and a `"face"` point) per drawing in `episode.json` (see `protect` in `pipeline.py`); then `plan` and
`python3 "$SK/scripts/preview_shots.py" <work>` shows the start and end crop of every shot in seconds, before any render. It works before the
recording too: `python3 "$SK/scripts/rehearse.py"` writes an estimated `rehearsal/align.json`, so crops, word anchors, music and SFX are all checked early.

## 4. Sound

`W=parallax_real python3 "$SK/scripts/mix.py"` → `parallax_real/final_audio.wav`:
voice, an SFX on every scene cut (rules in `episode.json`), music sections ducked under the voice, and a
riser + soft boom + breath at every music change so the viewer feels a new chapter. Then
`VDIR=video_comp python3 "$SK/scripts/pipeline.py" assemble parallax_real/final_audio.wav` → `parallax_real_25d.mp4` + `.srt`.
Watch every music change and the first 2 minutes before exporting.

## 5. Export

`bash "$SK/scripts/final.sh" parallax_real <slug>` (uses `intro_orange.mp4`, 3.4 s, the intro the owner approved for every video; `INTRO=<file>` overrides) → hook + intro + story at 2560×1440 (YouTube gives 1440p
uploads its better codec, so even 1080p viewers see a sharper picture), shifted `.srt`, `<slug>_times.json`
(chapter times), and `<slug>_1440p_hevc.mp4` under 400 MB for sending. Disk is small: delete superseded renders.

Before sending or uploading: `python3 "$SK/scripts/check_upload.py" <video> [--shorts]` (codec, 1440p, 9:16 for
Shorts ≤ 3 min, loudness -14 ±2 LUFS, true peak, long silences, black stretches, size).

## 5b. Look before delivery (every video, every short)

`python3 "$SK/scripts/qa_frames.py" parallax_real parallax_real_25d.mp4 qa` pulls labelled frames from where films
break: first and last frame, both sides of every scene join, each Flow clip's start, middle, end and just after,
and each graphic as it lands, at its middle and as it leaves (times from `video_comp/placements.json`, written by
`compose.py`). Read every `qa/sheet_*.jpg` before sending anything. Look for text cut at a frame edge, text over
the captions, a clip filling only part of the frame, a black or frozen frame at a join, a wrong face. Fix it,
re-render, and run it again. Every past delivery bug (cut stamp, cut $200,000, half-frame Flow clip, name card
over captions) shows up on these frames.

## 6. Publish kit, thumbnail, shorts

- `youtube-publish-kit` skill: thumbnail, 3 titles, description, chapters (from `<slug>_times.json`), tags.
  Thumbnail at **2560×1440** in the evidence-board style (owner's choice, Dec 2026): see that skill (JPEG ≤ 2 MB).
- Shorts: `python3 "$SK/scripts/shorts.py" parallax_real parallax_real_25d.mp4 shorts_hd` (1440×2560, burned
  captions, end card «القصة كاملة في القناة») + `captions.md`. Better: render the short's scenes natively
  vertical ([vertical-shorts](references/vertical-shorts.md)).
- **One channel colour (owner's choice, Dec 2026): the intro's orange (242, 98, 22) with white.** In shorts it is the brush
  behind «حبر وسالفة», the first title line, the spoken word and the name on the end card; in thumbnails, the brush mark; in the video,
  the big numbers and lines of the graphics. No yellow. The episode's own accent (`HBR_ACCENT`) stays for the story's drawings and graphics.
- **7 shorts per episode** (medium length, 45–80 s), posted around the long video, each linked to it.
- Standalone daily shorts «سالفة في دقيقة» (3–4 a week): [references/daily-shorts.md](references/daily-shorts.md).
- **Every video and every short opens on a Flow moving shot at 0:00** (owner's rule, Dec 2026: openers that move
  get clearly more views). Long episodes: the hook's first shot is a Flow clip. Shorts cut from an episode: plan one
  Flow clip for the first scene of each of the 7 shorts (put them in the owner's Flow list with the short's number).
  «سالفة في دقيقة»: scene 1 is always a Flow clip, `{"scene": 1, "file": "flow/01.mp4", "at": 0, "len": 7.85}`.
  No short is rendered without its opener; if the clip is missing, ask the owner for it before assembling.
- Shorts rules: motion + the question in the first second, big karaoke captions, loop endings for standalone ones,
  YouTube "Related video" link to the long episode.

## 7. After publishing

A week after release, review retention with the owner: [references/retention-review.md](references/retention-review.md).
Write what was learnt into `references/lessons.md` so the next episode starts better.

## Tracking board (TickTick)

The owner tracks the channel in TickTick, project «🎨 حبر وسالفة» (kanban, id `6b09636b8f088d92a765c7ea`), columns:
«🎙️ عليك» (owner: recording, Flow motion clips, uploads), «⚙️ عند Claude», «✅ جاهز للنشر» (one checklist task
per episode and one for its shorts), «📺 منشور». Keep it current: add a card when work starts, move it when it
changes hands or is ready, and never mark the owner's cards complete (they tick them).

## Generators available

- Images: `gpt-image-2` skill (fal). Upscale: SeedVR (fal). Video: Kling / Veo on fal (`motion.py`).
- Music: library in `output/channel/music/library.json` first; new cue via `music_gen.py` (Lyria 2 on fal) or a
  prompt for the owner to run in Google Flow Music ([music.md](references/music.md)). Do not lock onto one source.
- ElevenLabs is connected (voice design, SFX, Scribe). Ask the owner before spending its credits until they say the
  subscription issue is solved.
- Google Flow / Flow Music have no API: when they are the best tool, hand the owner a ready prompt and the exact
  part of the result to keep.
- Division of work with the owner: **all stills are drawn here** (gpt-image-2 + SeedVR on fal); the owner only makes
  the moving shots in Google Flow (Veo image-to-video). Give them the stills to animate plus one motion prompt each,
  named by scene number, and splice what comes back with `compose.py`.
