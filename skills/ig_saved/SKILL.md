---
name: ig_saved
description: Extracts, downloads, transcribes, and catalogs Instagram Saved collections using incremental browser scroll-accumulation, yt-dlp, ffmpeg 16 kHz PCM + faster-whisper, and 1-fps contact-sheet stills, then enforces a two-stage capture/persistence double-check before offering gated Saved-folder cleanup. Use when the user types /ig_saved or asks to pull, transcribe, summarize, archive, or clear an Instagram Saved folder. Not for unauthenticated static web searches or non-Instagram bookmarks.
argument-hint: "[collection-name | cleanup <collection-name>]"
disable-model-invocation: true
---

You are executing **Instagram Saved Extraction & Gated Cleanup (`/ig_saved`)** under `AGENTS.core.md` (`N1`, `N3`, `N4`, `N8`, `N9`, `N10`, `N11`), `rules/30_artifacts.md`, `rules/40_workspace.md`, and `rules/50_external.md` (`X1`–`X6`).

| Input | Mode | Behavior |
|---|---|---|
| `/ig_saved` *(no collection named)* | **Discovery Mode** | Runs Pass 1, lists all visible Saved collections on `https://www.instagram.com/<user>/saved/`, and stops via `[DECISION NEEDED]` for collection selection. |
| `/ig_saved <collection>` | **Extract & Archive Mode** | Runs Passes 1–4 end-to-end (two-pass scroll manifest, audio transcription + contact-sheet stills, `N/N` completeness + archive/Git double-check), then offers Pass 5 cleanup. |
| `/ig_saved cleanup <collection>` | **Cleanup Mode** | Runs Pass 4's completeness, `~/.gemini/documents/` archive, and Git-commit double-check first (`STOP` if any check fails), then executes Pass 5's `X1`–`X6` Saved-folder cleanup. |

---

## Pass 1 — Preflight, `N1` Check, & Browser Allowlist Setup 🔧

1. **Repo & clock check (`N1`, `30_artifacts.md` §5):**
   - Run `git status --short` (`STOP` via `[DECISION NEEDED]` if dirty) and `git grep -n "<!-- @me"`.
   - Read the system clock (`Get-Date -Format "yyyy-MM-dd HH:mm"` or `date +"%F %H:%M"`).
   - Set working scratch folder `scratch/ig_saved_<slug>/` (untracked per `.gitignore`) and archive target `~/.gemini/documents/ig_saved_<slug>_<YYYY-MM-DD>/`.
2. **Local media dependencies:**
   - Check `where.exe ffmpeg` (or `which ffmpeg`) and `python -c "import yt_dlp, faster_whisper"`. If `yt-dlp` or `faster-whisper` is missing, stop via `[DECISION NEEDED]` before running `python -m pip install yt-dlp faster-whisper`.
   - Cache `faster-whisper` `base.en` inside `scratch/ig_saved_<slug>/whisper_base_en/` (`download_model('base.en', output_dir=...)`) so transcription runs inside Standard Sandbox Mode without needing `~/.cache/huggingface/` access.
3. **Antigravity Browser Allowlist & manual sign-in:**
   - Note that browser origin prompts open inside the Subagents side pane (not main chat). Confirm `instagram.com` and `www.instagram.com` are in **Settings → Browser Allowlist** (or alert the user to watch the Subagents pane) so origin prompts do not hit the 3-strike timeout cap (`10_execution.md` §3).
   - Delegate to the `browser` subagent (`Model: "flash"`, strictly read-only) to open `https://www.instagram.com/`. Never enter credentials or touch 2FA/CAPTCHA gates; pause for manual login if signed out.

---

## Pass 2 — Two-Pass Scroll Accumulation (IG Capture Check #1 of 2) 🔍

Instagram virtualizes Saved collection grids, unmounting upper rows as you scroll. To prevent silent row drops:

1. **Pass 2A (Top-to-Bottom Scroll #1):** In the `browser` subagent, navigate to the target collection URL (`https://www.instagram.com/<user>/saved/<slug>/<id>/`), maintain an in-memory dictionary keyed by shortcode, and record `folder`, `order`, `url`, `img_alt` (caption), and `media_hint` (`Clip`, `Carousel`, or `Image`) for every visible `a[href*="/p/"], a[href*="/reel/"]` **at each `600px` scroll step** until `scrollHeight` and dictionary size stay unchanged for 3 consecutive waits.
2. **Pass 2B (Top-to-Bottom Scroll #2 — Double-Check #1):** Scroll back to `window.scrollTo(0, 0)`, wait for top tiles to mount, and run a second full incremental scroll collecting shortcodes into `pass2_codes`. Merge any newly seen tiles; if `pass1_codes != pass2_codes`, run one final confirmation pass until two consecutive full scrolls produce identical shortcode sets (`N` items).
3. Save the stabilized `N`-item array as UTF-8 `scratch/ig_saved_<slug>/manifest.json` and inspect the `BROWSER_HOST_FACTS` screenshot via `read_file` (`N9`).

---

## Pass 3 — Audio Transcription, Contact-Sheet Stills, & Gated Fallback 🎙️🖼️

1. **Batch media download (`yt-dlp`):**
   - Run a 0.1s DNS preflight in Standard Sandbox Mode first (`<terminal_sandbox>` Rule 1), then run with `BypassSandbox: true` and identical `toolSummary` (`Rule 3`).
   - Download video Reels to `scratch/ig_saved_<slug>/media/<idx>_<shortcode>.mp4` with `-f "worstvideo[ext=mp4]+bestaudio[ext=m4a]/bestaudio[ext=m4a]/best[ext=mp4]/best"` (`max_workers=3`). Skip `/p/` carousels here for browser inspection in Step 4.
2. **`ffmpeg` PCM pipe into `faster-whisper` (Standard Sandbox Mode):**
   - Decode audio via `ffmpeg -nostdin -hide_banner -loglevel error -i <media> -f f32le -ac 1 -acodec pcm_f32le -ar 16000 -` into `np.frombuffer(stdout, dtype=np.float32)` and pass the `float32` array directly to `WhisperModel(..., device="cpu", compute_type="int8").transcribe(audio, vad_filter=True)` (avoids `PyAV` `av.open(..., metadata_errors=...)` `TypeError`).
3. **Tiled contact-sheet stills & visual OCR:**
   - For every downloaded Reel, generate a tiled `4x4` contact sheet (`sheets/<idx>_<shortcode>_sheet.jpg`, sampling up to 16 frames across duration at `>=1 fps` on short clips) plus 3 individual keyframes (`15%`, `50%`, `85%`).
   - For any Reel where `len(transcript.strip()) < 120` (music-backed or visual-list Reels), inspect its contact sheet with `read_file` and record visible tools/text in `visual_notes`. If transition dithering obscures rapid cards, re-extract at `fps=3,scale=360:-1,tile=6x6` and read all cards.
4. **Signed-in browser fallback for carousels & `yt-dlp` errors:**
   - Open every `/p/` carousel and any `yt-dlp` failed/audience-gated Reel read-only in the signed-in `browser` subagent: expand captions, step through all slides to record on-screen text/repo slugs in `slide_notes`, and save a `.jpg` cover/slide still into `sheets/` (using `html.unescape(og_url)` with `Referer: https://www.instagram.com/` or converting the `BROWSER_HOST_FACTS` screenshot via `ffmpeg`).
5. Compile all `N` items into UTF-8 `compiled_items.json` and `compiled_items.md` inside `scratch/ig_saved_<slug>/`.

---

## Pass 4 — Mandatory Completeness & Persistence Double-Check (Gate #2 of 2) ✅

**CRITICAL HARD GATE:** Never tell the user it is safe to unsave—and never enter Pass 5—until a verification command returns `0` gaps across **all four checks** (`N4`):

1. **Count parity:** `len(manifest) == len(compiled_items) == N` (matches Pass 2's double-checked browser count).
2. **Zero missing stills:** `missing_stills == []` — every item `1..N` has `>=1` `.jpg` still `> 1,000` bytes in `scratch/ig_saved_<slug>/sheets/`.
3. **Zero missing text:** `missing_text == []` — every item `1..N` has `>=20` non-whitespace characters across `transcript + caption + slide_notes + visual_notes` (any genuinely inaccessible/deleted post must be flagged explicitly via `[DECISION NEEDED]` under `N4`).
4. **Permanent persistence outside `scratch/` (`N1`, `40_workspace.md` §1):**
   - Copy `compiled_items.md`, `compiled_items.json`, and all `sheets/*.jpg` stills into `~/.gemini/documents/ig_saved_<slug>_<YYYY-MM-DD>/` and verify archived file counts match `N`.
   - After user confirmation on target path (`10_execution.md` §1), write the searchable catalog and synthesis to `docs/<project>_<topic>_notes.md`, register it in `docs/<project>_artifacts_index.md` (if maintained), verify `python scripts/validate_pass.py` returns `0 FAIL`, commit to Git, and verify `git status --short` is clean (`0`).

If any of Checks 1–4 is incomplete, report the exact missing item IDs or uncommitted files and state **DO NOT UNSAVE YET**.

---

## Pass 5 — Gated Instagram Saved-Folder Cleanup (`N11` / `50_external.md` `X1`–`X6`) 🧹

Removing Saved posts on Instagram is an external write outside Git (`50_external.md`). Execute **only** after Pass 4's four checks are `100%` `verified` by command output:

1. **Announce & ask before any external write (`N11`, `X1`):** Present a native Markdown prompt naming the exact collection, URL, item count `N`, and undo path (re-saving `[Post](url)` links from the committed `docs/<project>_<topic>_notes.md` table):

### [DECISION NEEDED] Pass 4 `verified` all `<N>/<N>` captures in Git and `~/.gemini/documents/`—how should we handle Instagram Saved collection `<collection>`?
- **A) (Recommended) Remove all `<N>` posts from `<collection>` (1-post dry-run test first per `X6`) —** removes 1 post from `<collection>` first, verifies count drops to `<N - 1>` (`X3`), pauses for confirmation, then removes the remaining `<N - 1>` posts from `<collection>` (note: Instagram's *"Remove from collection"* removes posts from `<collection>` while keeping them in `All posts`; *"Unsave"* removes them from `All posts` too—state which action UI shows during the 1-post test).
- **B) Keep `<collection>` untouched on Instagram —** finish here with zero external writes.
- **C) Open `<collection>` in `Select` mode for manual 2-click cleanup —** opens `<collection>` → `…` → `Select` in the browser pane so you click `Remove` yourself.

- **D) Other:** ________________________________________

2. **1-Post Dry-Run Test (`X3`, `X6`):**
   - If the user selects **A**, instruct the `browser` subagent to read and quote the current item #1 shortcode/title (`X3`), remove **only that 1 item** from `<collection>` (or unsave if explicitly requested), reload `<collection>`, confirm item #1 is gone and count is `N - 1` (with `BROWSER_HOST_FACTS` screenshot), and stop via `[DECISION NEEDED]` to confirm removing the remaining `N - 1` items (`X6`).
3. **Batch Removal & Post-Write Verification (`X2`, `X3`, `X4`, `N4`):**
   - Never touch posts outside the approved `<collection>` (`X4`).
   - Use `<collection>`'s `…` → `Select` bulk selector (or sequential unsave if `All posts` removal was requested) to remove the remaining `N - 1` items.
   - Reload `<collection>`, confirm `0` remaining items (or exact expected count) via DOM count + `BROWSER_HOST_FACTS` screenshot read via `read_file` (`N9`), and include the mandatory `External` inline bullet above `Changed` and the 1-line `R##` footer (`50_external.md` §2):
     `External: Instagram — Removed <N> saved posts from collection '<collection>' (<url>) — undoable via post URLs committed in docs/<project>_<topic>_notes.md`.
