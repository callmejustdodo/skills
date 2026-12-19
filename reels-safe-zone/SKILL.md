---
name: reels-safe-zone
description: 인스타 릴스(9:16 세로 영상)의 안전지대·위험지대를 적용하고 검사한다. 자막·제목·이미지가 좋아요·댓글 버튼이나 캡션에 가리는지 영상에서 찾아내고, 눈높이를 확인하고, 자막을 안전한 자리에 넣고, 캡컷·프리미어용 가이드 PNG를 만든다. Use whenever the user says 안전지대, 위험지대, 세이프존, safe zone, 자막 위치, 자막 가려져, 버튼에 가려, 릴스 올리기 전에 확인해줘, 릴스 자막 넣어줘, or when you are about to place captions, titles or images on any vertical reel (CapCut, Remotion, HyperFrames, ffmpeg), even if they do not mention the safe zone. Not for writing reel scripts or captions text (use korean-instagram).
---

# 릴스 안전지대

Instagram draws its own buttons, account name and caption over a reel, and editors do not show them. This skill
holds the coordinates of what gets covered and a script that applies them.

Script: `scripts/safezone.py` in this folder. Run it with `uv run`; it needs `ffmpeg`.

## Zones (1080×1920, origin top-left)

| What | x | y |
|---|---|---|
| Eye line | centre | aim 640, fine within 590–760 |
| Title | 249–832 | 270–425 |
| Spoken captions | 200–880 | 1017–1132 |
| Image, table, screenshot | 249–832 | 1174–1450 |

Keep text, logos, arrows and images out of these:

| Covered | x | y |
|---|---|---|
| Top bar | all | 0–138 |
| Top corners | 0–185 and 898–1080 | 0–260 |
| Side edges | 0–36 and 1040–1080 | all |
| Button column | 880–1080 | 790–1920 |
| Account name and caption | all | 1500–1920 |

1248–1500 is a caution band: one source puts the covered bottom at 35% rather than 22%. Keep anything that must be
read above 1248, such as the title or call to action. The image slot runs into this band, so put its key part on top.

For another size, run `zones --size 1440x2560` instead of scaling by hand.

## Pick the job

**Check a video or image** ("가려지는지 봐줘", before upload)

```bash
uv run scripts/safezone.py check INPUT OUT_DIR
```

It samples a frame every 0.5 s, reads on-screen text and eye height (macOS only), and writes `report.json` and
`sheet.jpg`. Open `sheet.jpg` every time. Detection misses low-contrast text (dark red on grey, for example) and ignores
anything that is not text, so faint captions, logos, arrows and pictures in a red area are
yours to spot, and it also reads signs and clothing in the footage, which are not mistakes. Exit 0 is no failure,
1 is text in a covered zone, 2 is no detection on this machine, in which case the sheet is the only evidence, and 3 is an error, so nothing was checked.

**Put captions on a video** ("자막 넣어줘")

```bash
uv run scripts/safezone.py caption VIDEO captions.srt OUT.mp4
```

It needs an SRT with short cues, one phrase each, about 12 Korean characters. Long cues shrink, then wrap to two
lines, then stop with an error; split the cue rather than widening the slot. If there is no SRT, transcribe first.
It cannot move captions already burned into the picture: those need the original project.

**Make a guide layer for CapCut or Premiere** ("템플릿 만들어줘")

```bash
uv run scripts/safezone.py guide OUT_DIR
```

Ready-made 1080×1920 copies are in `assets/`. Put `both.png` on the top track for the whole length, edit under it,
then hide that track before export (on CapCut mobile, delete the overlay). Exporting with the guide on is the usual
mistake, so say this when you hand it over.

**Place things in code or a CapCut draft.** Take the numbers from the tables, then render and run `check`.

## Fixing what the check finds

- Text in the button column or bottom: move it to the caption slot, do not just shrink it.
- Title in the top bar: move it down to 270–425.
- Eyes too high: zoom out or shift the picture down if there is spare picture above; otherwise it needs a reshoot.
- Images: fit inside the image slot with a margin, keeping proportions.

Rerun `check` on the new file before calling it done.

## What to tell the user

Give the time, the text, what covers it and where it should go. Coordinates were measured from a creator's
template (@reels_mon01, December 2026), not from Instagram, and phones and app versions differ, so suggest one look
at the in-app preview before posting. Do not promise more views: no data behind this layout shows a gain.
