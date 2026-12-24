# Arabic text (العربي)

Local addition, not part of upstream cinetic. Tested on 2026-12-24 with IBM Plex Sans Arabic Medium in a 6 second portrait film. Read this before setting any Arabic line.

## Rules

1. **Keep `tracking=0`.** Any other value cuts the joins between letters. The upstream examples use -0.012 and -0.015, so do not copy them for Arabic.
2. **Set digits and Latin words as separate runs.** The shaper handles one direction per run, so inside an Arabic line `3:00` is drawn as `00:3` and `YouTube` as `ebuTuoY`. Arabic digits (٠-٩) come out reversed even as a separate run, so their text has to be flipped first. `rtl_row` below handles all three.
3. **Portrait must be explicit.** Pass `frame=(1080, 1920)` to the type functions and `1080, 1920` to `stage.render`.
4. **Animate by word, never by letter.** Splitting letters breaks the joins.

## What works

`kinetic.title`, `kinetic.Phrase` (also with `balance=True`), `Transfer`, `select` on a whole word, and `roll` on digits set as their own run.

## What does not

- `kinetic.alternates(..., prefix=...)` stops with "Use a stable left-to-right prefix". Set each version as a complete line and cut between them.
- `SharedText` can stop with "The selection changes shaped outlines" when a word gains a prefix, such as باب to الباب.

## Fonts

- IBM Plex Sans Arabic passes as `sans`. Alexandria, Almarai and Readex Pro report `inspect`, which is allowed. Look at a specimen first.
- Faces classed as serif or script are refused.
- `title` and `caption` accept weights 350-550. `lettering.shape` has no weight limit.
- Letters can merge into one cluster (بر in حبر). Search with `'ب' in c.text`, not `==`.

## Mixed line

Give the pieces in reading order, with every number and Latin word as its own piece. The first one lands on the right.

```python
import lettering as lt

def rtl_row(font, parts, size, right, baseline, gap=None):
    """Arabic line with numbers or Latin words. Returns one placed piece per part."""
    gap = size * .28 if gap is None else gap
    placed = []
    for text in parts:
        if any('٠' <= ch <= '٩' for ch in text) and not any(ch.isalpha() for ch in text):
            text = text[::-1]               # Arabic digits only, drawn right to left
        run = lt.shape(font, text)          # tracking stays 0
        placed.append(run.place(size, right, baseline, align=1))
        right -= run.width(size) + gap
    return placed

# rtl_row(FONT, ('الساعة', '3:00', 'الفجر'), 96, 960, 900)
```

To center the line, subtract half of its total width from the frame center. For a number that changes, reserve the width of its widest value.

## Machine setup

Python packages: `numpy scipy skia-python uharfbuzz opencv-python-headless`, plus ffmpeg. On a bare Linux machine `import skia` may also need the system packages `libegl1` and `libgl1`.

## Before export

Look at a still of every line at full size. Check that the letters join, the words run right to left and the numbers read correctly.
