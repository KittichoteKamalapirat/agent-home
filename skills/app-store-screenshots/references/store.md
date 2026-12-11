# The store, the owner and the upload

What we learned shipping a real set: how the App Store shows screenshots, the choices owners pick between, and how to upload without losing anything.

## How the App Store shows a set

- **An app preview video plays before the screenshots** on the product page, and autoplays in search results in place of the first screenshot. A new set behind an old video is mostly unseen. When the screenshots change, ask the owner whether the video still fits, or should come down until a new one exists. Never remove it without their go-ahead.
- **Search shows the first three frames** (portrait). Most people decide there, so frames 1–3 carry the hook, the core action and the proof.
- **Ads and some layouts show frame 1 alone.** It has to name the app and its promise by itself.
- **Apple's guidelines discourage showing other platforms' names and logos** (Instagram, TikTok, YouTube, Android). Using them to explain an import feature is the owner's call. Say so before you build around them.
- Always check the set in a store mockup (`scripts/mockup.py`), never only as a strip. A frame that looks bold in the strip can disappear next to the frames beside it in search.

## One standout frame

- Make only frame 1 loud: the bold colour, the hero character, the orbit of icons. Frames 2 onward stay in one calm system, so the swipe reads as one brand. Two loud frames compete, and the set looks like two templates.
- Build the standout frame in both light and dark grounds and compare them in the mockup next to the calm frames. Let the owner choose. (A dark first frame stands out in search; a light one reads as cleaner and closer to the app. Owners have chosen either.)
- When the owner likes a style but not its colour, render the same frame in four to six grounds side by side before rebuilding anything.

## Brand characters and mascots

- One character only in frame 1: the app's main mascot, alone. A crowd of characters reads as a different app or a kids' game.
- Mascots perch: on the phone's top edge, peeking from behind it, or sitting on a card, with a soft contact shadow and a slight tilt. They never cover the app screen; a mascot big enough to hide the UI breaks bar 5.
- Keep the character as the app ships it. Don't add arms or legs it doesn't have.
- Don't introduce side characters with a line like "Meet X and friends". Let them appear, one per later frame, as decoration.

## A clean option that owners liked

Two-tone headlines on calm grounds: the first phrase in near-black and the rest in the same face at about 56% black (`rgb(0 0 0 / 56%)`), on frames that alternate white and `#f5f5f5`. One phone per frame, with a mascot perched on it. It reads as Apple-like and keeps the UI the hero.

## Icons around the app

An orbit of small icons around the app's character or phone (the sources it imports from, the ingredients or objects it handles) explains a feature without words. Use the app's own icon assets first. Check their pixel size: an icon smaller than its rendered size at 3x looks soft. Upscale only as a last resort, and tell the owner.

## Working with the owner on variations

- **One letter per set, never reused.** Name sets `a-<name>`, `b-<name>` and onward; a colour or copy variant of a set gets a suffix (`x2-sage`, `w-copy-1-plain`). Reusing a letter confuses the owner fast.
- Every round, send one comparison image (the first frames side by side, or the store mockup), not a pile of strips.
- Keep one zip of every set's `frames/` and `preview.jpg` up to date, so the owner can browse all versions at once.
- Write each round's choice into the project's notes or memory: the set picked, and what the owner liked or rejected and why.
- Copy: render each headline set (from the copywriting skill) as its own variant of the chosen set, so the owner compares them in place. Owners often mix lines from different sets; build the final set from their mix.

## Upload to App Store Connect

Use `scripts/asc_upload.py`, which calls the official App Store Connect API. Only upload when the owner asks, and never submit for review as part of it.

- **Credentials:** the key ID, the issuer ID and the `.p8` key file, from the environment (`ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_PATH`), or from `~/.config/asc/credentials.env` on the owner's machine, which the script reads for anything the environment doesn't set. When the owner gives you a missing value, save it there. Never put them in a repo. The issuer ID is not stored in the key file; it is shown above the key list in App Store Connect → Users and Access → Integrations → App Store Connect API. If it is missing, ask the owner once. Don't dig through the Keychain.
- **Dependencies:** `pip install "pyjwt[crypto]" requests pillow`.
- **Display types:** 1320 × 2868 (6.9") goes in `APP_IPHONE_67`; iPad 13" (2064 × 2752) in `APP_IPAD_PRO_3GEN_129`. Images are RGB with no alpha, 1 to 10 per set, named in upload order.
- **Dry run first.** It checks the images and prints the app, the editable version, each localization and what it would replace. Then run it again with `--apply`.
- With `--apply` it backs up the screenshots already there (default `~/Desktop/asc-screenshot-backup-<date>/<locale>/`), uploads the new ones, waits for `COMPLETE`, then deletes the old ones and sets the order. A failed upload leaves the old screenshots in place. The upload-part PUTs go to Apple's storage URLs without the API token, which they reject. It leaves app previews, other display types, the build and all metadata alone.
- **Frames from another branch:** never check the branch out (the owner may have uncommitted work). Pull them into a temp folder: `git show <commit>:<path>/01.png > /tmp/frames/01.png`, one per frame.
- If the API can't do it, use a signed-in App Store Connect browser session, then check the result there.
