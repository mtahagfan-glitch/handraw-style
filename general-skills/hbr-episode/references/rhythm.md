# Eye rhythm: drawings + motion graphics, never one image drifting for long

The owner's rule (Nov 2026): a drawing must not sit on screen turning left-right or zooming in-out while the scene
goes on. Feed the eye: something new every few seconds, mixing the drawings, motion graphics and real moving shots.

Budget per format
| | Long episode | Shorts (7 per episode) | «سالفة في دقيقة» |
|---|---|---|---|
| camera move on a drawing | `SHOT=3.5` s | `SHOT=2.5` s | `SHOT=2.2` s |
| motion-graphic beat (kinetic / board / chart / stat / trace / name) | every 15-25 s | every 6-10 s | every 5-8 s |
| moving shot (Flow/Veo) | hook + every big turn (8-15 per episode) | the hook second | the hook + one peak |

What carries the change
1. **Cuts inside a scene** (`pipeline.py plan`): wide move → punch-in on the subject → another move → the far detail.
   A hard cut to a new framing of the same drawing reads as a second camera, not as a repeat.
2. **Kinetic beats on the key words** (`mg.py kinetic`, see [kinetic-style.md](kinetic-style.md)): the sentence that
   must stick becomes 2-4 words popping on the spotlight stage for 2-3 s, then back to the drawing.
3. **Cut-out objects** for the nouns that matter (the vial, the passport, the briefcase): gpt-image-2 with
   `--background transparent --format png` ("isolated object, black-and-white ink drawing, no background"), used in a
   kinetic beat with an arrow, or as a `stat`/`measure` companion.
4. **Overlays on the drawing** (trace circles, name tags, stamp, cctv) when the eye should stay on the picture.
5. **Real motion** (Flow/Veo) where the action happens.

Planning
- Write the beats into `episode.json` "graphics" while writing the script, anchored to words:
  `{"scene": 25, "tpl": "kinetic", "word": "تكفي", "lines": ["قطرة وحدة", "على الجلد.. تكفي"], "hi": ["وحدة","تكفي"], "dur": 2.6}`
- Render them all with `python3 "$SK/scripts/mg_all.py"` (`SIZE=1080x1920` for vertical), then `compose.py`.
- Never two graphics back to back with no drawing between; never a graphic over a Flow/Veo shot; full-card beats
  (kinetic, board, chart, stat, dots, quote, timeline) replace the picture, so keep them to 2-3 s unless the
  board/chart needs reading time (4-5 s).
- Sound: every kinetic beat gets a soft whoosh/hit on its first word (SFX rules in `mix.py`), so the ear changes
  with the eye.
