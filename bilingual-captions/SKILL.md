---
name: bilingual-captions
description: 한국어 영상 자막에 영어를 병기한다. 한국어 자막을 말맛에 맞게 영어로 옮기고, 한국어 아래에 영어를 붙여 영상에 넣거나, 이미 한국어 자막이 박힌 영상에 영어만 추가하거나, 캡컷·유튜브용 SRT로 내보낸다. Use whenever the user says 영어 자막 병기, 한영 자막, 이중 자막, 자막 영어로도 넣어줘, 영어 자막 추가해줘, 외국인도 보게 자막 달아줘, bilingual captions, dual subtitles, or wants English captions on a Korean reel, short or YouTube video. Not for Korean-only captions on a reel (use reels-safe-zone) or dubbing.
---

# 한영 병기 자막

Puts English under Korean captions. You translate; `scripts/bilingual.py` checks, sizes, places and burns. Run it
with `uv run`; it needs `ffmpeg`.

Everything goes through one SRT, Korean on the first line and English on the second, so the two cannot drift apart:

```
1
00:00:00,000 --> 00:00:00,600
얼굴의 위치는
Your face goes
```

## 1. Get the Korean and its timing

Look at a few frames first: is Korean already burned into the picture?

- **The user has an SRT or a CapCut/Premiere export:** use its text and times.
- **Korean is burned in:** read it off the frames. Sample about 5 frames a second, because short cues change fast,
  and start each cue on the frame where the text changes.
- **Neither:** transcribe with whatever speech-to-text is available, then fix names and numbers against the video.

Keep one phrase per cue, about 12 Korean characters. Korean gets a single line.

## 2. Translate

Read the whole script before writing any English. Korean puts the verb last, so a sentence spread over three cues
often has no word-for-word English split. Translate the sentence, then share it across its cues so that the English
reads in order on its own and each part still matches what is on screen. If it will not split, merge the cues.

- Write what an English-speaking creator would say, not the dictionary version: "저장해두세요" is "Save this".
- Keep it short: 20 characters a second or less, at most two lines. Cut filler before meaning.
- Keep what viewers must type or find exactly as it is. For "댓글에 '템플릿' 남겨주세요", write
  `Comment "템플릿"`: a romanised keyword would not trigger the creator's auto-reply. The check warns about the
  Korean; here that is fine.
- Convert 만 and 억 (20만 is 200K) and keep ₩ amounts in won.
- Do not strengthen or soften claims.
- Use the spelling a person or brand uses for itself. If you cannot find it, ask instead of guessing.

## 3. Check

```bash
uv run scripts/bilingual.py check cues.srt
```

Fix every FAIL. For a speed WARN, shorten the English first; Korean timing follows the voice, so leave it.

## 4. Deliver

**Burn both languages into a clean video**

```bash
uv run scripts/bilingual.py burn VIDEO cues.srt OUT.mp4
```

On 9:16 the pair sits at y 1017–1168 (of 1920), clear of Instagram's buttons and caption. On other shapes it sits at
the bottom.

**Add English under Korean that is already burned in**

```bash
uv run scripts/bilingual.py burn VIDEO cues.srt OUT.mp4 --english-only --top Y
```

`Y` is in the video's own pixels: the bottom of the Korean text plus a small gap. Check frames where the Korean or a
graphic sits elsewhere. If the Korean moves around, one `Y` will not suit every cue, so say so, or ask for the
version without captions.

**Files for an editor or YouTube:** `cues.srt` imports as a two-line caption. `split cues.srt OUT_DIR` writes `ko.srt`
and `en.srt` for separate tracks.

Burning also writes `OUT.sheet.jpg` with one frame per cue, up to 20. Open it every time and look for English covering the
Korean, a face, hands or graphics. If the reels-safe-zone skill is installed, run its `check` on a reel too.

## 5. Report

Show the Korean and English side by side in a table, and point out lines where you changed the wording freely, kept
Korean on purpose, or were unsure. The user may not be able to judge the English alone, so say which lines need
their eye. Burned captions cannot be edited, so hand over `cues.srt` as well.
