---
name: upwise-ig-reels-studio
description: >-
  End-to-end Bank Upwise Instagram Reels production studio combining live Indonesian
  economic/fiscal/banking research (last 3-6 months), Bank Upwise SEO keyword
  alignment, apissaj/humanizer-id Indonesian editorial standards in casual social-media
  voice, kinetic Remotion Full Motion Explainer design, Google Flow 9:16 2K B-Roll
  generation, verbatim .srt creation, and 5-phase confirmation-gated .zip packaging.
  Use whenever starting a new chat to produce Bank Upwise IG Reels content without
  repeating previously completed topics.
---

# Upwise IG Reels Studio (5-Phase Gated Production + Google Flow + Humanizer ID)

Master workflow for producing casual, viral-ready, data-backed Indonesian Instagram Reels (`9:16`) aligned with **Bank Upwise's SEO Content Strategy**, **`apissaj/humanizer-id`** Indonesian editorial quality, **Remotion 50-Asset Catalog**, and **Google Flow (Nano Banana 3, 2K)** B-Roll automation.

## Mandatory Startup Checklist (New Conversation & Every New Idea Request)

Before proposing any ideas, checking the latest generated topic, or writing any script (both in a **new conversation** and whenever a **new idea request** arrives later in an ongoing chat), ALWAYS do the following:
0. **Multi-Device Anti-Duplication Sync (Pull Latest Log from GitHub):**
   - Run `.\sync-log.ps1 -Mode pull` (Windows) or `./sync-log.sh pull` (macOS/Linux) — or `git pull --rebase origin main` — and **verify it exits with code 0 without network errors** (retry outside sandbox if network is blocked) so `completed-topics.md` includes every topic/title generated on **any other device** before proposing ideas or answering topic-history checks.
1. **Humanizer ID (Induk & Jurnalistik):**
   - `.agents/skills/humanizer-id/PROMPT.md`
   - `.agents/skills/humanizer-id/skills/humanizer-id-jurnalistik-media/SKILL.md`
2. **Remotion 50-Asset Catalog & Base Pacing Rules:**
   - `.agents/skills/ig-literasi-ekonomi-fiskal-vo/SKILL.md`
3. **Anti-Duplication Log & Bank Upwise SEO Board:**
   - `.agents/skills/upwise-ig-reels-studio/references/completed-topics.md`
   - `.agents/skills/upwise-ig-reels-studio/references/bank-upwise-seo-keywords.md`

## Core Editorial & Voice Standards

- **Humanizer ID × Casual Social Media:** Apply `apissaj/humanizer-id` (`PROMPT.md` + `humanizer-id-jurnalistik-media`) strictly—zero AI clichés, zero light-verb bloat (*melakukan peningkatan* -> *meningkatkan*), active voice, short rhythmic sentences (8–18 words), EYD V / KBBI spelling (`bermeterai`, `reksa dana`, `di bawah` terpisah, `bukan ... melainkan ...`, never open a standalone sentence with `sedangkan`), zero data fabrication—delivered in a **warm, conversational, scroll-stopping Indonesian social-media tone**.
- **Explicit Source Attribution:** Whenever stating a macro assumption, policy rule, or rate (e.g., *asumsi kurs APBN*, *BI-Rate*, *TBP LPS*, *PP/PMK/Perpres*), explicitly name **whose assumption/policy and official source** right in the VO and on-screen text (e.g., *"Pemerintah dan DPR di APBN 2027"*, *"Data BPS November 2026"*, *"PP Nomor 20 Tahun 2026"*).
- **Strict POV Discipline:** Match the exact POV requested by the user:
  - **Dinamika Perbankan (Review & Outlook):** Pure banking industry dynamics & real-economy impact (do NOT drift into personal deposit/wealth-allocation tips unless asked).
  - **Kebijakan Fiskal:** Latest APBN/tax/subsidy/incentive policies tied to Bank Upwise SEO keywords.
  - **Tips Finansial Rumah Tangga:** Concrete household budgeting, inflation defense, & family cashflow steps.
  - **Alokasi Kekayaan & Dana Darurat:** Tiered liquidity & wealth protection frameworks.
  - **Ruang Diskusi Alokasi Kekayaan:** Balanced two-sided debate (e.g., *Tim A vs Tim B*) designed to spark high comment velocity without lecturing.
  - **Bedah Berita Ekonomi (Anak Muda / Pengusaha Muda):** Translate macro numbers directly into career/business actions.

## 5-Phase Gated Production Workflow

Never skip a confirmation gate!

### Pra-Phase: Riset 3–6 Bulan Terakhir & Proposal 5 Ide Baru
1. Check `references/completed-topics.md` so you **never repeat** any already-produced or previously-covered topic.
2. Run live web research covering official Indonesian sources from the **last 3–6 months** (BI, OJK, LPS, Kemenkeu, DJP, BPS, Kemnaker, BGN, Kementerian PKP).
3. Map each proposed angle to exact target keywords from `references/bank-upwise-seo-keywords.md` (prioritizing **First 30** and **P0** keywords when relevant).
4. Present a 1–2 sentence research summary + a 5-row comparison table (Angle, Keyword SEO Bank Upwise, Hook Kasual, Format Rekomendasi, Data Kunci) and wait for the user to choose.

### Phase 1 (Gate 1): Konfirmasi Durasi, Avatar & Judul Viral
Use `ask_question` to lock **3 settings** before generating the `.md` brief:
1. **Target Durasi VO:** Default recommendation `60 detik` (`112–125 kata`, `8–10 scene`); options: `30s`, `50s`, `60s`, `75s`, `90s`.
2. **Jumlah & Alokasi Scene Avatar (maks. 15s total):**
   - `2 Scene Avatar × maks. 5s` (`Total 10s`: `5s Hook` + `5s Closing`) — preferred compact setup.
   - `3 Scene Avatar × 5s` (`Total 15s`: `5s Hook` + `5s Mid-Explainer` + `5s Closing`).
   - `2 Scene Avatar standar` (`Total 15s`: `7s Hook` + `8s Closing`).
3. **Pilihan Judul Viral:** Propose 3 curiosity-gap, scroll-stopping, factually accurate Indonesian titles.

### Phase 2 (Gate 2): Generate Brief (`.md`) & Kinetic Motion Explainer
Write `<clean-lowercase-topic>.md` in the workspace root containing all required sections from `ig-literasi-ekonomi-fiskal-vo/SKILL.md`:
- Pre-prepared synced filenames (`avatar-clip-01.mp4`, `broll-scene-02.png`, ..., `Skip Image B-Roll (Full Remotion)`).
- Exact Remotion ID & Component (`Asset01BigStatCard`–`Asset50EndScreenDualPanel`).
- Unique, non-repeating B-Roll camera movement per scene (`Slow Pan Left -> Right`, `Tilt Down`, `Slow Pan Right -> Left`, `Diagonal Drift`, `Subtle Zoom Out`, `Slow Zoom In` max 1x).
- **Kinetic & Attractive Full Motion Explainer (Wajib 1 Scene Khusus):**
  - Never design a flat/static explainer! Always specify dynamic `#1F3552` Navy background + `#2c3c80` / `#6B7A5A` ambient radial glow + parallax dot/blueprint grid.
  - Include **Virtual Follow-Cam** (*zoom-in*, *whip-pan*, *smooth pull-back*), tactile micro-animations (`strokeDashoffset` glowing coin/flow paths, live sliders/counters, morphing bridges/tanks/prisms, vault locks), and multi-beat choreography synced to exact VO seconds (`12–21s`).
  - Whenever an explanation leads directly into a conclusion/3-point takeaway, merge them into one seamless multi-chapter Full Motion Explainer.
- **Pause at Gate 2** and wait for explicit user approval (or revisions) before Phase 3.

### Phase 3 (Gate 3): Generate Verbatim `.srt` + Google Flow `9:16` 2K B-Roll
Only after Gate 2 approval:
1. Write `<clean-lowercase-topic>.srt`:
   - 100% verbatim match with approved **Narasi (Skrip VO)** (strip `[jeda singkat]` and markdown asterisks).
   - Broadcast-style 1–2 short lines per cue (max ~40 chars/line), sequential indices, commas `,` for milliseconds, zero overlaps.
2. Generate vertical `9:16` B-Roll images **via Google Flow**:
   - Delegate to the `browser` subagent targeting `https://flow.google.com/project/fce65451-565d-498a-aa96-94650f1871ef` (fallback `https://labs.google/fx/tools/flow`), **Image mode**, **9:16 Portrait**, **2K original resolution**, **Nano Banana 3**.
   - Download sequentially in exact scene order, waiting for `"Gambar Anda telah didownload"` between each download.
   - Copy the newly downloaded `.jpg` files from `C:\Users\afdhali\Downloads` (minimal `BypassSandbox: true` copy only) into a temporary staging folder, then convert inside the sandbox using `.NET System.Drawing.Image` into real `1530×2720` (`9:16`) PNG files inside a clean topic subfolder (`<topic-folder>/broll-scene-XX.png`) so loose files never overwrite earlier projects. Delete the staging folder.

### Phase 4 (Gate 4): Verifikasi Penyocokan `.srt` vs Brief (`.md`) & Aset
Present a complete verification table mapping every `.srt` cue & timestamp to every brief scene, confirming 100% verbatim match, exact total duration, avatar budget, and 1-to-1 B-Roll PNG sync. **Pause at Gate 4** before zipping!

### Phase 5: Manifest `broll-prompts.txt` + Final `.zip` Archive + Log Update
Only after Gate 4 confirmation:
1. Write `<topic-folder>/broll-prompts.txt` manifest (exact synced filenames, camera movements, Remotion components, and prompts).
2. Bundle all finalized files **at the root level** of `<clean-lowercase-topic>-assets.zip` using `.NET System.IO.Compression.ZipFile` inside the sandbox (`.md`, `.srt`, `broll-prompts.txt`, and all `broll-scene-XX.png` files). Verify all entries and size in MB.
3. Append the newly completed episode to `.agents/skills/upwise-ig-reels-studio/references/completed-topics.md` so future conversations never duplicate it!
4. **Multi-Device Log Push (Mandatory):** Immediately sync ONLY the updated log file to GitHub so all other devices immediately see the newly generated title/topic:
   - Windows: `.\sync-log.ps1 -Mode push -Topic "<clean-lowercase-topic>"`
   - macOS/Linux: `./sync-log.sh push "<clean-lowercase-topic>"`
   - (Equivalent manual Git: `git pull --rebase origin main && git add .agents/skills/upwise-ig-reels-studio/references/completed-topics.md && git commit -m "log: add <clean-lowercase-topic>" && git push origin main` — NEVER push `.zip`, `.mp4`, or B-Roll `.png` files.)
