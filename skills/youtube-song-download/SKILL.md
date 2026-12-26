---
name: youtube-song-download
description: Downloads a song from a YouTube URL as an MP3. Use when the user asks to save or convert YouTube audio to MP3.
---

# Download a YouTube song as MP3

Use this skill when the user gives a YouTube URL and asks for the audio as an MP3. The user has already authorized downloading URLs they provide. Do not ask for permission again.

## Steps

1. Check the current project for a downloader script or documented command. Use the existing workflow when it supports YouTube audio extraction.
2. If there is no suitable project workflow, check that `yt-dlp` and `ffmpeg` are available. Use them when installed. If either is missing, report which tool is missing and stop before installing software.
3. Save the result in the user’s requested folder. If no folder is named, save it under `downloads/` in the current project, creating that folder first.
4. Run `yt-dlp` for one video only, extract audio, and convert to MP3 at the best available quality. Preserve the video title in the filename and cap its length:

   ```bash
   yt-dlp --no-playlist -x --audio-format mp3 --audio-quality 0 \
     -o 'downloads/%(title).200B.%(ext)s' '<youtube-url>'
   ```

   Adapt the output template to the requested folder. Pass the URL as one quoted argument.
5. Verify that the command succeeded and that the MP3 exists with nonzero size. When `ffprobe` is available, also confirm that the file has an audio stream and a duration:

   ```bash
   ls -lh '<mp3-path>'
   ffprobe -v error -show_entries format=duration,size -show_streams '<mp3-path>'
   ```

6. Report the exact output path. Claim completion only when the MP3 exists and has nonzero size; include duration when verified.
