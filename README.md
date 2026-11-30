# LowLevel Labs daily Shorts — runbook

Every day: write 10 new 60-second embedded-systems Shorts, render them, and publish them
**publicly** on the **LowLevelLabs** YouTube channel (`@lowlevellabsdev`, channel id
`UCEB7BoLU5Wx8J6wqorA0z7g`). Same format every time: dark navy + orange brand, animated
text, code, and **block diagrams**, narrated by the Kokoro voice **am_michael** (US male, speed 1.1),
soft generated music ducked under the voice, 1080×1920, 52–62 s each.

## 0. Setup (fresh workspace)
```bash
git clone --depth 1 https://github.com/Hardik7503/lowlevellabs-shorts ~/shorts
# This repo is only for the Shorts pipeline. Never touch Hardik7503/lowlevellabs-site (the live website).
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow
export KOKORO_DIR=~/tts        # make_short.py downloads the model here on first run (~350 MB, from GitHub)
fc-list | grep -q Inter-Bold || echo "Inter font missing: pip/npm install it or apt-get install fonts-inter"
which ffmpeg
```

## 0.5 Upload pending Shorts first
`pending.json` lists Shorts that were rendered on an earlier day but not uploaded (usually because of YouTube's
daily upload limit). Upload those first (they're already on their `branch`), log them to `posted.json`, remove them
from `pending.json`, and count them toward today's 10. Then make only as many new ones as are still needed.

## 1. Pick 10 topics
Take the first 10 entries in `topics.md` whose slug is **not** in `posted.json`. If fewer than 10 remain,
add new topics to `topics.md` first (embedded C, MCU internals, protocols, RTOS, embedded Linux,
hardware basics, interview questions). Never repeat a posted slug.

## 2. Write one spec per topic → `specs/<YYYY-MM-DD>/<slug>.json`
Copy the structure of `specs/example-dma.json`. Rules:
- **6–7 beats**; the "Follow LowLevel Labs" outro is appended automatically.
- **Narration (`say`) totals 140–160 words** across the beats (excluding the outro). At the default voice speed 1.0 that lands at 55–64 s. If a render comes out over 64 s, re-render it with `VOICE_SPEED=1.12` (up to 1.25); under 50 s, add a sentence of explanation.
  Write it to be spoken: short sentences, spell out acronyms that a TTS would mangle
  (`I S R`, `Free R T O S`, `P L L`, `B S S`), numbers as words when it reads better.
- Beat 1 is a **hook** (big `h`, under 5 s). Then explain, then a practical rule / fix / gotcha.
- **At least 2 beats use a `blocks` diagram** (and `"packets": true` on one of them so data visibly flows).
- **Accuracy first.** Only state things you are sure are true; if a detail varies by chip, say "on Cortex-M" /
  "on STM32" etc. Never invent statistics. Keep it generic: only public chips/vendors as examples, nothing about
  any employer, customer or confidential project.
- `title` ≤ 100 chars, ends with `#embedded #shorts`-style tags. `description`: 2–3 plain sentences,
  then `Full deep-dive: https://lowlevellabs.in`, then 6–8 hashtags.

### Elements (each beat: `{"say": "...", "els": [ ... ]}`)
| t | fields | notes |
|---|---|---|
| `kicker` | text | small orange label at the top of the beat |
| `h` | text, size (default 84; 70–100) | big headline. `*word*` = orange highlight |
| `p` | text, size (default 50) | paragraph |
| `code` | lines[], size, title, per, bad[], good[] | max line length: size 36 → 39 chars, 34 → 41, 32 → 44, 30 → 47. `bad`/`good` = line indexes to tint red/green |
| `bullets` | items[], mark (`•` `✓` `✗`), size | 2–4 items |
| `blocks` | rows[[...]], edges[[from,to,label]], hot[], packets, bh, hgap, vgap | box name `"DMA|controller"` = label + small subtitle; edges reference the full name. 1–3 boxes per row, 1–4 rows |
| `flow` | items[] (`"label|sub"`), hot[], bh, per | vertical step list with arrows (good for sequences, 3–6 steps) |
| `pair` | left[label,sub], right[label,sub], arrow, broken | two boxes and an arrow (`broken:1` = red) |
| `at` | any element | seconds after beat start when it appears (default 0.25 + 0.55·index) |

Each beat must fit between y≈290 and 1500 px — the renderer raises an error if a beat is too tall or a code line too wide.
Usually: kicker + one big element + one short paragraph.

## 3. Preview, then render
```bash
cd ~/shorts
python3 make_short.py specs/DATE/SLUG.json /tmp/out --preview   # contact sheet; LOOK at it (Read the png)
python3 make_short.py specs/DATE/SLUG.json /tmp/out             # ~100 s each; prints {"seconds":..,"ok":..}
```
Fix and re-render anything over 62 s or under 50 s (trim/extend narration). Look at every preview sheet:
no overlapping text, diagrams readable, nothing cut off.

## 4. Host the videos for the browser
The upload runs in the owner's Claude desktop **built-in browser**, which fetches the files from GitHub raw.
Push an orphan branch named `shorts-YYYY-MM-DD` containing only today's MP4s (plain push, never force):
```bash
D=$(date +%F); cd /tmp && rm -rf up && mkdir up && cd up && git init -q && cp /tmp/out/*.mp4 . && git add . \
 && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Shorts for upload $D" \
 && git push https://github.com/Hardik7503/lowlevellabs-shorts HEAD:refs/heads/shorts-$D
```

## 5. Upload (built-in browser on the owner's computer)
1. Open `https://studio.youtube.com/channel/UCEB7BoLU5Wx8J6wqorA0z7g/videos/upload?d=ud`.
   Confirm the page is the **LowLevelLabs** channel (not "hardik"). If it is the wrong channel, switch via
   `https://www.youtube.com/channel_switcher` → LowLevelLabs first. If signed out, stop and report.
2. Set the tab viewport to 1400×900 (resize_window) so dialogs fit; reset to `desktop` at the end.
3. For each video (one navigation per video). **Typing must be real keystrokes**: setting the title from JavaScript
   does not stick when the browser pane isn't focused.
   a. `browser_batch`: navigate to the upload URL → `javascript_tool` that fetches the MP4 from
      `https://raw.githubusercontent.com/Hardik7503/lowlevellabs-shorts/<branch>/<file>`, puts it into
      `ytcp-uploads-file-picker input[type=file]` with a DataTransfer and dispatches `change`, then waits for
      `ytcp-video-description #textbox` (+3 s) → a small `screenshot` → `find` "Add a title that describes your video"
      → `find` "Tell viewers about your video".
   b. `browser_batch`: left_click the title ref → key ctrl+a → type the title → left_click the description ref → key
      ctrl+a → type the description **plus a trailing space** (closes the hashtag popup) → `javascript_tool` that checks
      the title text matches exactly and the description is >50 chars, and only then clicks
      `tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]`, `ytcp-uploads-dialog #next-button` ×3 (1.6 s apart),
      `tp-yt-paper-radio-button[name="PUBLIC"]`, `ytcp-uploads-dialog #done-button`.
   c. If the dialog footer shows **"Daily upload limit reached"**, close the dialog (`ytcp-uploads-dialog #close-button`),
      stop uploading, and add every remaining Short to `pending.json`.
   (`upload.js` is the older all-JavaScript version, kept for reference.)
4. After all uploads open `https://studio.youtube.com/channel/UCEB7BoLU5Wx8J6wqorA0z7g/videos/short` and
   check every new Short shows **Public**. A row showing **Draft** → click "Edit draft", choose
   "No, it's not made for kids", Next ×3, Public, Publish.
5. Unverified channels get roughly 10 uploads per rolling 24 h. Until the owner verifies the channel by phone, expect that cap.

## 6. Record and report
Append `{"date","slug","url"}` for each **published** Short to `posted.json` (the URL is in the Studio Shorts list: the row's `a#thumbnail-anchor` href contains the video id), commit the specs + posted.json and
push to `main` of lowlevellabs-shorts (`git push origin HEAD:main`), and send the owner a short message: the 10 titles with links, anything
skipped and why.
