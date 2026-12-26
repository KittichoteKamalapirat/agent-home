---
name: media-download
description: Downloads, replaces, and converts authorized media files with verification, including YouTube videos and Shorts and public Instagram reels. Use when the user asks to download a video/audio file, pastes a YouTube or Instagram link to save, reports a corrupted or zero-byte media file, or needs a file converted for iPhone/iOS playback.
---

# Media Download

## Safety Gate

Before copying media from a third-party platform, confirm the user owns it or has permission unless they already stated that. Completion criterion: the authorization state is explicit, or the workflow stops with a rights-aware alternative.

## Download

1. Prefer a maintained platform downloader such as `yt-dlp` over brittle package wrappers when direct stream extraction is involved.
2. Write into the requested folder, or the repo's existing downloads folder when the user implies one.
3. Use an output template that preserves the title and avoids overwriting unrelated files:

```bash
yt-dlp --no-playlist -f "bv*+ba/b" --merge-output-format mp4 \
  -o "downloads/%(title).150B [%(id)s].%(ext)s" "<url>" ["<url>" ...]
```

- Keep `[%(id)s]` in the name. Titles repeat, and Instagram reels often have none, so without the ID files collide.
- Pass several links in one command. Add `-i` so one failure does not stop the rest, then report any that failed.
- Strip tracking parameters (`si`, `pp`, `igsh`) from the link. A `t=` parameter only sets where playback starts; the whole video is downloaded, so say so and offer a clip.
- If a file with the same ID already exists, point to it instead of downloading again.
- `bv*+ba` takes the best quality offered. Report the real resolution from `ffprobe`; old videos may top out at 480p.

### Instagram

Public reels work without a login. Use an `instagram/` subfolder and add `--sleep-requests 1` for batches. Private or restricted reels need the user's login: stop and ask, never read browser cookies unasked.

### When yt-dlp fails or warns that it is old

Update it with whatever installed it. Its own warning may name pip when Homebrew installed it, so check first:

```bash
brew list yt-dlp >/dev/null 2>&1 && brew upgrade yt-dlp
```

Completion criterion: the command exits successfully and the expected output path is known.

## Empty Or Corrupted Files

A zero-byte media file is a failed artifact, not a repairable media file. Replace it from the source or another valid copy, then remove the empty placeholder only after the replacement exists.

Completion criterion: `find <dir> -type f -size 0` no longer reports the target file, or any remaining zero-byte files are unrelated and named in the final response.

## Verify

Run both filesystem and media checks before declaring success:

```bash
ls -lh "<file>"
ffprobe -v error -show_entries format=duration,size,format_name -show_streams "<file>"
```

Completion criterion: file size is greater than zero, duration is present, and expected audio/video streams exist.

## iPhone Output

iPhone-friendly local video should use H.264 video, AAC audio, and `yuv420p`. Treat the container extension as a label and the `ffprobe` codecs as the source of truth.

The best quality is often AV1 or VP9 with Opus audio, even inside an `.mp4`. QuickTime and some editors may not open it. Tell the user and offer to convert.

Convert incompatible sources like AV1/Opus to a phone-safe `.mov`:

```bash
ffmpeg -y -i "<input>" \
  -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -crf 20 -preset medium \
  -c:a aac -b:a 128k -movflags +faststart \
  "<output>-iphone.mov"
```

Completion criterion: `ffprobe` reports `codec_name=h264` for video, `codec_name=aac` for audio, dimensions are preserved unless the user asked otherwise, and the output opens as a nonzero file.

## Final Response

Report the final path, codecs or duration when relevant, and any remaining unrelated zero-byte files. Claim success only after the verification criteria above pass.
