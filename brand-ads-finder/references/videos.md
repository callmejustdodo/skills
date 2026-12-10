# Winning ad videos

Read in Step 5 of [SKILL.md](../SKILL.md), only when the user asked for the winning ads' videos or
their analysis. Paths use the `SKILL_DIR` and `<RUN>` resolved in SKILL.md's Preflight.

1. Pick the winners and show them:

   ```bash
   python3 "$SKILL_DIR/scripts/ad_video.py" pick "<RUN>/ads.csv" --out "<RUN>" --top 5
   ```

   Winners are the ads running longest (90 days+, then 30–90), then the highest impression rank. If none has
   run 30 days, the pick rests on impression rank alone: say the "winning" label is 추정. Before downloading,
   tell the user the number of videos, where they come from (the ad library or YouTube) and the destination
   folder, and get a go-ahead (one question; the user may drop or add ads).
2. Download:

   ```bash
   python3 "$SKILL_DIR/scripts/ad_video.py" download "<RUN>/winners.tsv" --dest "<folder>"
   ```

   `yt-dlp` handles YouTube and TikTok; for Meta ads it often fails ("Unable to extract ad data" in testing).
   For each failure, use the chosen browser: open the ad's page in the library, play the video, and save it
   with the browser's own download (Aside and ego lite can save files; in Chrome open the video by itself and
   save it, then move it from Downloads). Name it `<library>-<ad id>.mp4` in the destination. If no browser can
   save it, list the ad links and ask the user to save them into that folder, then carry on with what is there.
3. Analyze (only if asked):

   ```bash
   python3 "$SKILL_DIR/scripts/ad_video.py" frames "<folder>" --out "<RUN>/video-analysis"
   ```

   Look at each video's `hook-*.jpg`, `scene-*.jpg` and `sheet.jpg` with the Read tool, and read `meta.json`
   for the length and scene-change times. Transcribe `audio.wav` with a speech-to-text skill or tool the session
   has (for example `speech-to-text` or `transcribe`); without one, say the voice-over was not transcribed and
   rely on on-screen captions.
4. Write `<RUN>/<브랜드>-위닝광고-영상분석.md` in Korean:
   - Per ad: link, account, run length, impression rank, length and aspect ratio; **0–3초 훅** (what the frame
     shows, the on-screen text word for word, the first spoken line); **장면 구성** as a timestamped table
     (scene, what is on screen, caption, voice); caption and audio style; when the offer and the CTA appear and
     their wording; why it likely works (`가설`), tied to what the frames show.
   - Across ads: a table of shared patterns (hook type, length, pacing in cuts per 10 seconds, who is on
     screen, caption style, CTA timing) and which differ between the longest-running and the newest ads.
   - What to take: mechanics to adapt, never the copy, footage, voice or people.
   Link frames relatively (`video-analysis/<name>/hook-0.0s.jpg`) so the file reads with its images.
