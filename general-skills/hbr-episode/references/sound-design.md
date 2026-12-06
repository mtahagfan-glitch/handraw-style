# Story sound (ElevenLabs sound effects)

Cut SFX (swish, drum, page, riser, boom) mark the edit. Story sound is what the viewer would hear *in the scene*:
hooves, a crowd, gunshots, a scream, a siren. One or two per minute are enough; under the voice, never over it.

Make a sound once, keep it in the channel library: `output/channel/sfx/story/el_<name>.wav`.
```python
POST https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128
{"text": "<what is heard, plain English>", "duration_seconds": 3-8, "prompt_influence": 0.5}
```
(the environment proxy adds the key). Convert: `ffmpeg -i x.mp3 -ar 48000 -ac 1 el_x.wav`.
Library so far: majlis, pistol, panic, siren, horses, tawaf, swords, chisel, caravan, wind.

Place them in `episode.json`:
```json
"sfx": {"rules": [], "events": [
  {"scene": 4, "word": "النار", "file": "pistol", "db": -8, "lead": 0.05},   // on the spoken word
  {"scene": 2, "at": 0.3, "file": "majlis", "db": -26, "len": 7}]}         // a bed from a time in the scene
```
Levels that worked (short 06, final -14 LUFS): a hit on its word -8 to -14 dB, panic or crowd under the voice -17,
room or wind beds -24 to -26. Anchor on the word that says the sound; if Whisper wrote it differently, use the
neighbouring word.
