---
name: youtube-publish-kit
description: Prepares everything a finished video needs to go on YouTube, in Saudi-dialect Arabic: a thumbnail with a short Arabic headline, three title options with a hook, a description, chapters and tags. Run it after every video made in this repo without being asked, and for "ثمبنيل", "عنوان للفيديو", "وصف الفيديو", "جهّز الفيديو للنشر", "thumbnail", "title and description".
---

# YouTube publish kit

The owner asked for this after every video: do not wait to be asked. Deliver it with the final video, in `output/<project>/publish/`.

## What to deliver

1. **Thumbnail** `thumbnail.jpg` at 2560x1440 (≤ 2 MB JPEG): upscale the drawing with SeedVR first, draw the headline at that size.
2. **Titles** three options, the recommended one first.
3. **Description** ready to paste.
4. **Chapters** from the final voice timing (only once the voice is final).
5. **Tags** 10 to 15, Arabic and English names.

Put 2 to 5 in one `publish.md`.

## Thumbnail: the evidence board (owner's choice, 2026-12-29)

Default for every long episode of «حبر وسالفة». Look at [evidence-board/example.jpg](evidence-board/example.jpg) first.

- **Board**: brown cork, warm light, dark edges, the right third falling to black for the headline.
- **One hero**: a face from the episode's drawings in black and white, the biggest thing on the board, a hand-drawn red ring around it. Nobody accused but not convicted goes in the ring.
- **Four or five clues** around it from the episode's own drawings, printed as photos: the odd object, a torn map of the two places, a note card with the one number, the key event. Red threads and pins join them and **never cross the face**. Only the key object keeps its strong colour.
- **Headline** on the right: a short question, two to four words on three lines, white, **Thmanyah Serif Display Black** (the owner's default font since 30 Dec 2026, see hbr-episode `scripts/brand_fonts.py`), clear of the pictures and of YouTube's duration badge (bottom right corner).
- **Channel mark**: the intro's orange brush stroke (242, 98, 22) behind one word of the headline. It sets us apart from other channels that use boards.
- The video title completes the headline with the number or the consequence and does not repeat it.
- A picture must not say something false: a missing object is a photo with a question mark, not an item in an evidence bag.
- How: copy `evidence-board/example_blue_diamond.py` and `map.json` into `output/<episode>/thumb/`, change the crops, clues, map view and `LINES`. Drawn by code, so a draft costs nothing. For the final, upscale the hero drawing only, once, with SeedVR (paid: ask first), and keep the result as that scene's plate so the episode does not pay for it again.
- Check at 320 px wide beside the previous thumbnails: the headline and the face must still read. 2560x1440, JPEG under 2 MB.
- An episode with no mystery or crime can use the older look: one drawing, one third dark, same headline font.

## Title

- Saudi dialect, under 60 characters, the hook in the first five words.
- A real fact from the video, never something the video does not deliver.
- Shapes that fit this channel: a contradiction ("زعيم الألتراس اللي قتل أعز أصحابه"), a question the video answers, or a number with a consequence.

## Description

- First two lines are the hook: they show before "عرض المزيد" and in search.
- Then three to five bullet points of what the viewer will learn, the chapters, a line asking for a subscribe, and the sources.
- Say that the illustrations are drawn for the video and that the story follows published reporting.

## Channel intro (every long video)

Every long video opens with its hook, then the channel intro, then the story.

- The owner records `output/channel/intro/intro_script.txt` once; the same recording is reused in every video.
- `output/channel/intro/make_intro.py --voice <intro.wav>` renders the intro in the ink style (ink blot, logo, title, tagline, a three-picture montage for جرايم / كورة / أسرار, subscribe line) and stretches it to the recording. Swap the montage pictures (`MONTAGE`) for illustrations from the new video when it fits.
- Insert it after the hook scenes (usually after scene 2) as its own segment: the story's music fades out under it and back in after it.

## Shorts (after every long video)

Cut 3 to 5 vertical shorts from each finished long video, for TikTok and YouTube Shorts, without being asked.

- Pick stretches of 45 to 80 seconds that start on a hook and **end on an open question or a cliffhanger**, cut on scene boundaries so no sentence is clipped.
- `skills/hbr-episode/scripts/shorts.py <work> <video> <out_dir>` builds them from `shorts.json` (first scene, last scene, a two-line title, a closing question): 1440x2560, the picture in the middle over a blurred copy, a title on top, burned captions from the voice timing, the channel name, and a 3 second end card that says "القصة كاملة في القناة".
- Arabic text is burned with ffmpeg's `ass` filter and `shaping=complex`. The `subtitles` filter has no shaping option and leaves boxes for some letters.
- Write `captions.md` with one caption per short: a hook line, "القصة كاملة في القناة", the full video's link (ask the owner for it once the video is published), and five hashtags.
- Look at one frame of each short and of the end card before sending.

## Research (optional)

`skills/youtube-research/` holds TubeLab's title, thumbnail, ideation and script-breakdown skills. They need the TubeLab connector and a TubeLab account; without it, use the rules above.

## Channel

Name, avatar and bio live in `output/channel/`. Keep the thumbnail style and headline font the same across videos so the channel is recognisable.
