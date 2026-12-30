# Lessons from the first episodes (Milan ultras, Messi 2026)

Read before starting an episode; add to it after each one.

## Voice and timing
- The owner's real voice beat the cloned voice. Keep real recordings; the clone is only for fixes.
- Pause trimming must check the audio, not only word timings: Whisper mistimes words, and a "gap" can hold
  speech (it cut «تسعطعش» from «عمره تسعطعش اسمه كيليان مبابي»). `align_real.py` checks the energy.
- Scene cuts land 0.2 s after a sentence ends; a shot split mid-sentence feels like a jump — merge it.

## Music
- One mood for 18 minutes is flat. Split the score into sections that follow the story beats (6–11 per episode).
- Abrupt music changes confused the viewer: every section change now gets riser → soft boom → 0.45 s → fade-in.
- Line up the best part of a track (its lift, its hit) with the exact sentence it belongs to (`at` in episode.json).
- Generated tracks mastered to -14 LUFS sit ~2 dB too loud next to the old beds: gain 0.58–0.68.
- Prompts that say "calm enough to sit under a voice" make bland music. Ask for emotion and arc; ducking handles the voice.
- The owner liked the older ElevenLabs tension/bed cues — reuse what works, whatever the source.
- Never use copyrighted references (Einaudi, Brand X…) directly; describe their feel instead.

## Picture
- gpt-image-2 drawings are 1088×608: upscale before rendering or the 1440p export looks soft.
  SeedVR keeps the ink and paper; ESRGAN anime models turn it into cartoon.
- One real moving shot at the climax (the sprint) was the most-remembered moment. Use 2–3 per episode.
- Keep faces consistent with a character sheet; without it the same person changes between scenes.

## Delivery
- Files sent to the owner must be under the upload limit (now 400 MB): HEVC copy at ~2.7 Mbps 1440p.
- The container disk is small (a few GB): delete superseded renders and parts as you go.
- The background-task limit is 2 hours: long renders must be resumable and restarted.

## Hook and persuasion (marketing ideas that transfer to storytelling)
- **Visual hook**: start inside the action (the stadium, the crime scene), not with context. The first frame moves.
- **Answer the doubt early**: if the story sounds unbelievable, show the proof (date, source, number) in the first
  minute, before the viewer starts doubting.
- **Anchor with contrast**: give the reference number first, then the surprising one (the record he broke, the
  normal age vs his age). A stat card makes the contrast stick.
- **Shorts are the free sample**: a short gives the best 45 s and ends on the open question; the long video is the
  full answer. Each short points to the long video.

## Shorts captions (episode 3)
- **Arabic word order**: libass shapes each colour-tagged word as its own run and, with a left-to-right base direction,
  lays the runs out left to right, so a karaoke line reads backwards. Every ASS style must use `Encoding -1`
  (auto base direction → RTL). shorts.py does this; any new caption script must too. Check one frame with a
  highlighted word in the middle of the line before rendering a batch.
- **Captions ahead of the voice**: estimating word times by letter count inside a sentence drifts by up to a second
  whenever the narrator pauses mid-sentence. shorts.py now takes Whisper's real word times (1:1 when the word counts
  match, otherwise mapped by character position and snapped to the nearest real onset).
- **Thmanyah in libass**: ascent + descent = 1.25 em, so sizes are half of the Amiri ones (`K` in `shorts.py`). Use the `... Black` family
  with Bold 0. Keep each caption on one line (`fit`): a wrapped one hits the brand line and libass throws it off the frame.
- **Amiri size** (old episodes, `HBR_FONT=amiri`): libass fits ascent+descent into the point size, and Amiri's are tall, so its glyphs come out
  about 57% of a normal font. Captions are 330, title 270/200: do not "fix" them back down.

- 2026-11 (سالفة في دقيقة ١–٥): owner asked for more of the characters' feelings in the script, with direct questions to
  the viewer («تخيّل يا عزيزي المشاهد..»); see narration.md. `$200,000` was cut off and gone before it could be read in
  vertical: stat numbers are now fitted to width, comma-grouped, count up in 0.8 s and hold. A graphic `word` on the
  first word of a scene can miss the shot window; anchor on the second word.
- 2026-12 (الملك فيصل): a real historical figure drawn from a text description came out looking like someone else (the
  owner noticed at once). For a known face, ask the owner for (or use) a reference photo and run ONE gpt-image-2 edit
  with the scene + the photo ("redraw his face and headwear to resemble image 2, keep everything else"); do not burn
  fal credit on repeated text-only generations.
