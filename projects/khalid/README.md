# Khalid bin Al-Waleed school orphans (D.R.F, Dec 2026) — APPROVED masters AR v3 / EN v1 / NO v1

Layout of every version (72.9 s): **intro 5 s** (campaign title in the version's language, org name always English)
→ zoom-blur push into black → **film 63.3 s** (captions in the version's language) → 0.4 s dissolve → **outro 5 s** (English for all).

| step | command |
|---|---|
| shots | `PREVIEW=1 python3 eng/prep.py` (lite) / `python3 eng/prep.py` (full), `eng/render.py T0 T1 out.mp4` in 4 chunks |
| template + captions | `VLANG=ar|en|no python3 tpl/apply.py video.mp4 T0 T1 m_T0.mp4` (4 chunks; Thmanyah, EN/NO Title Case) |
| VO placement | `audio/vo_place.json` (AR), `vo_place_en.json`, `vo_place_no.json`: each phrase at the AR phrase start |
| mix | `ENDCARD=8 VO=<raw.mp3> VPLACE=/vo_place_xx.json python3 audio/mix.py out.wav` |
| intro | `INTRO_LANG=ar|en|no [INTRO_TITLE=..] [INTRO_SUB='l1|l2'] [INTRO_BG=photo.jpg] python3 tpl/intro.py out.mp4` + `audio/intro_sfx.py` |
| outro | `OUTRO_BG=<film last frame.png> FACE_X=.. FACE_Y=.. python3 tpl/outro.py out.mp4` + `audio/outro_sfx.py` (needs mo/ layers from `tpl/split_logo_layers_1080.py`) |
| final | `VER=v4 python3 build_final.py ar en no` |

Test single frames of intro/outro with `ONLY=1.2,3.5 ... outro.py out.mp4` (writes jpgs).
Removed (superseded): intro v1-v5 scripts, 8 s end card (endcard/endpost), timeline_v1.
