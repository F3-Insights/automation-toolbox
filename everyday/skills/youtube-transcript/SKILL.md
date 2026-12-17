---
name: youtube-transcript
description: "Reference for the youtube-transcript command, not for a user request on its own: a YouTube video's transcript and details through yt-dlp, as timestamped text under its chapters or as JSON. Not for listing a channel's videos."
---

# YouTube transcript

`youtube-transcript VIDEO [--language en] [--format text|json] [--paragraph-seconds 30] [--out FILE]` writes a video's title, channel, publish date, URL and caption kind, then timestamped paragraphs under the video's chapters (or the same as JSON).

- yt-dlp is an open-source program you install (`pipx install yt-dlp`); the command runs it and never imports it. The environment variable `YT_DLP` names another command to run it.
- Exit 1: the video has no captions in that language (try `--language`). Exit 3: YouTube's rate limit (HTTP 429); the video is fine, so leave it pending and retry later, one video at a time with a pause. Exit 2: yt-dlp is missing or failed otherwise, or a refused caption address.
- It refuses any caption download that is not https or is redirected.
- Standard library only. `--help` prints the full contract.
