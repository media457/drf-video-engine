# Zad Al-Bait «زاد البيت» food parcels (D.R.F, Dec 2026) — APPROVED master EN v1

Layout (76.3 s): **intro 5 s** on a slow-mo child plate (heart → ball wipe → Zad Al-Bait logo, "Home Provisions",
counters 100 Food Parcels • 100 Families) → zoom-blur into black → **film** (Khalid template, EN captions, counters on numbers)
→ 0.3 s dissolve → **outro 5 s** on the final plate (Khalid outro, rings masked off the child's face).

| step | command |
|---|---|
| shots | `[PREVIEW=1] python3 eng/prepall.py` (RIFE v4.6 for every slow/ramp shot, binary path in eng/rife.py) |
| film | `[PREVIEW=1] python3 eng/render.py T0 T1 out.mp4` in 4 chunks (0 19 / 19 38.5 / 38.5 57.5 / 57.5 76.6) |
| template + captions | `[OUT_VF=null] python3 tpl/apply.py film.mp4 T0 T1 m_T0.mp4` (5 22 / 22 39 / 39 55 / 55 71.6) |
| intro | `INTRO_LANG=en INTRO_PLATE=plate.mp4 python3 tpl/intro.py out.mp4 [scale]` (logo: mo/zad_logo_dark.png) |
| outro | `FACE_X=472 FACE_Y=600 OUTRO_PLATE=plate.mp4 python3 tpl/outro.py out.mp4 [scale]` |
| audio | `audio/mix3.py` (Epidemic SFX + VO + hums), `tpl/intro_sfx.py`, `tpl/outro_sfx.py`, `tpl/ticks.py` (counter ticks) |
| final | `python3 tpl/assemble_lite.py out.mp4` / `python3 tpl/assemble_full.py out.mp4` |

Timing: full 1080 RIFE prep ≈ 4 h on 4 CPU cores (≈0.2 fps); lite ≈ 50 min. Film chunks 10 min, template 23 min, final encode 4 min.
Hebrew packaging labels: `eng/hebblur.py`, enabled per shot with `heb=True` only (a global red mask hits banners, the D.R.F seal and vests).
