---
name: ai-keyframe-stills
description: "Make AI keyframe stills of a recurring character (hook frames, start/end frames, step states) with Gemini (Nano Banana) before spending video credits. Use for hook still options, keeping a mascot on-model and the right size, editing one detail of a still, or start/end frames for Kling and similar image-to-video models."
---

# AI keyframe stills

Stills are cheap; video clips are not. Make and approve the still first, then animate it. Every rule here comes from a rejected draft.

## 1. Which tool, in order

1. **Gemini API** (`gemini-3.1-flash-image`, Nano Banana 2): `scripts/gemini-edit.py <model> <out.png> "<prompt>" <in1.png> [in2.png ...]` after loading `GEMINI_API_KEY` from the project's env file (never paste the key in chat, memory or a repo). About 6 s, 768x1376 at 9:16.
2. **Gemini in a browser** (gemini.google.com, signed in) when the API errors with `Spend cap breached` or quota. Do not skip this step to save time. See section 6 for moving images in and out.
3. **A paid generator** (for example Higgsfield `nano_banana_3`) only when 1 and 2 both fail. Say which tool made each still.

Video clips stay on the video tool. Upload the chosen still there as media and pass it as the start (or end) frame.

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
