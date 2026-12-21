---
name: ai-keyframe-stills
description: "Make AI keyframe stills of a recurring character (hook frames, start/end frames, step states) with Gemini (Nano Banana) before spending video credits. Use for hook still options, keeping a mascot on-model and the right size, editing one detail of a still, or start/end frames for Kling and similar image-to-video models."
---

# AI keyframe stills

Stills are cheap; video clips are not. Make and approve the still first, then animate it. Every rule here comes from a rejected draft.

## 1. Which tool, in order

1. **Gemini API** (`gemini-3.1-flash-image`, Nano Banana 2): `python3 -I scripts/gemini-edit.py <model> <out.png> "<prompt>" <in1.png> [in2.jpg ...]` after loading `GEMINI_API_KEY` from the project's env file (never paste the key in chat, memory or a repo). About 6 s, 768x1376 at 9:16 (1K). It prints the saved path, the interaction id and an estimated cost. Run with `--dry-run` first when changing the prompt shape: it prints the request with the key and image bytes redacted and sends nothing.
2. **Gemini in a browser** (gemini.google.com, signed in) when the script exits 3 (`Spend cap breached`, arrives as HTTP 403 `PERMISSION_DENIED` and blocks even free `models.get` calls) or quota. Do not skip this step to save time. See section 6 for moving images in and out.
3. **A paid generator** (for example Higgsfield `nano_banana_3`) only when 1 and 2 both fail. Say which tool made each still.

Video clips stay on the video tool. Upload the chosen still there as media and pass it as the start (or end) frame.

### The script (`scripts/gemini-edit.py`)

It calls the Interactions API (`POST /v1beta/interactions`), the current Gemini API surface; the old `models/<model>:generateContent` call is the legacy path. Standard library only.

| Model | Use | ~USD per still (1K / 2K / 4K) |
|---|---|---|
| `gemini-3.1-flash-image` (Nano Banana 2) | Default. Proven on our mascot. Google now lists it as previous generation (no shutdown date) | 0.067 / 0.101 / 0.151 |
| `gemini-nano-banana-2.1` | Trial candidate: half the price, docs claim better multi-turn character consistency. A/B it against the default on one real edit before switching | 0.034 / 0.050 / 0.113 |
| `gemini-nano-banana-3` | Google's recommended replacement (paid tier only). Adds hard-mask edits, a better fit than the red box for one-detail fixes; not yet tried here | 0.034 / 0.050 / 0.113 (8K 0.34) |
| `gemini-3-pro-image` (Nano Banana Pro) | Text-heavy or complex scenes only; twice the default's price | 0.134 / 0.134 / 0.24 |

Never use `gemini-2.5-flash-image` (shuts down 15 March 2027) or any `-preview` image model (shut down).

- Options: `--aspect-ratio` (default `9:16`), `--image-size 2K|4K` (default 1K; 4K costs about 2.3x), `--png` (lossless; otherwise the extension is fixed to whatever type comes back), `--thinking-level minimal|medium|high` (Nano Banana 2.1 / 3 only).
- Input images may be PNG, JPEG or WebP (type is detected from the bytes), at most 14 and about 14 MB in total.
- Follow-up edit of the still you just made: `--previous <interaction id>` continues the same conversation, so the server keeps the model's reasoning (thought signatures) and you do not re-upload its output. Still pass the character sheet as an input on that turn. Interactions are stored by default (55 days on the paid tier); `--no-store` turns that off and disables `--previous`.
- Errors: it retries only 429 rate limits, 500 and 503 (twice, with backoff). It never retries a timeout, because the server may still finish and bill it. Exit 2 with the model's text means a refusal, safety block or no image: rephrase instead of looping. Exit 3 is the spend cap: go to step 2.
- Offline tests: `python3 -I -m unittest discover -s scripts -p 'test_*.py'`.

## 2. Keep the character on-model

- **Pass the character sheet as a reference on every generation and every edit**, even a one-detail fix. Without it the character drifts: stretched, rounder, a different size, extra limbs.
- Never describe the body shape in words ("tall slim" stretched the character). Write: "same shape and proportions as the character sheet in image 2, only smaller".
- State hard traits as negatives in every prompt: for a limbless mascot, "exactly ONE pair of mitts beside his own body, no arms, no legs, no feet".
- Name the image order in the prompt: "Edit image 1 (the kitchen photo) ... the character sheet in image 2".
- End with what must not appear: "No text, no people, no human hands, no character sheet in the image."
- The face matches the effort: easy actions get a calm face with a small smile, not straining.

## 3. Size: the red box

Percentages ("make him 30% smaller") and size-reference images do not work. What works:

1. Draw a red rectangle of the target size where the character should stand (PIL `ImageDraw.rectangle(..., outline=(255,0,0), width=6)`).
2. Prompt: "Change ONLY the character: make him smaller so his whole body, stem and both mitts fit entirely inside the red box, standing on the counter. Fill the space he left with matching background. The final image must contain NO red box and no red outline anywhere."
3. Gemini follows the box loosely. When it matters, run 3 tries and pick by eye.
4. Keep one size for the whole video: size the first approved still, then use the same box size on the rest.
5. If size must be exact (a cut sequence), cut the character out and rescale it in code, then run a harmonize pass (section 5).

## 4. Hook options and edits

- Batch hook options: 3 stills, one prompt each, shown once as a numbered strip (`hooks-1-3.jpg`, 378x672 per cell). Open on an action, not the finished dish: action-first openers beat payoff-first in trial reels.
- Make the props explain the action. If something gets thrown, put its source (a bowl of chiles) beside the character; otherwise the video makes things appear from nowhere.
- To fix one detail, edit the approved still: "Keep the exact camera, lighting, [props] and composition. Change ONLY ...". Passing an old still as a reference carries its flaws (arm-like hands, stray props), so say what to drop.
- State every ingredient's colour ("pale GREEN grapes, no red or purple").

## 5. Exact geometry (cuts, grids, step states)

- Generators cannot place lines from words ("cut at one third" lands in the middle).
- Build the **finished** state first, then derive earlier states by **removing** one thing at a time. Removing works; adding makes cross lines jog.
- Mark the thing to remove with a red line drawn in code (about 8 px, pure red), pass the marked image as the only base, and say the expected piece count: "The red line marks ONE cut. Remove only that cut ... Result: 6 pieces. Remove the red line completely."
- Keep tools (knives) out of state stills; the model loses count when it draws one.
- A rigid tool moves as one: handle, mitts and character move with the blade. Never redraw only the blade between poses.
- In an end frame the tool must be lifted clear of every line, or the video model closes the cut again.
- A composite (pasted character, code-drawn blade) looks pasted. Run a harmonize pass: "Re-render as one real photo, keep everything exactly in place", with the character sheet.
- Before showing, count pieces and lines in every still. A missing line is slop.

## 6. Browser Gemini from a cloud session

Gemini's CSP blocks outside fetches and the browser blocks the clipboard, so move images through `window.name`:

1. Upload the inputs somewhere you can open directly (for example a Higgsfield media upload, which gives a public CDN URL).
2. In a tab on that CDN origin, fetch each image, convert to data URLs, and store them all as JSON in `window.name`.
3. Navigate the same tab to gemini.google.com. `window.name` survives. Read it back.
4. Paste each image: build a `File`, put it in a `DataTransfer`, focus the prompt box (`rich-textarea .ql-editor`) and dispatch a synthetic `ClipboardEvent('paste', {clipboardData})`.
5. Insert the prompt with `document.execCommand('insertText', ...)` and click the button whose `aria-label` contains "Send". Start a new chat per still.
6. Wait about 40-60 s. The result is the last `model-response img` with `naturalWidth > 500`. Draw it to a canvas and keep `toDataURL('image/png')`.
7. To get results out: put the data URLs in `window.name` **right before** leaving (Gemini resets it on its own navigations), navigate to the CDN origin, then `fetch(PUT)` each to a presigned upload URL.

## 7. Check before showing

For every still: one pair of hands beside the character, no extra limbs, right size, right colours, no red guides left, no text, no sheet. Show the strip once with a recommendation, and do not spend video credits until the person picks.
