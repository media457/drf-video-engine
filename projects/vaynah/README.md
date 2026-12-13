# Vaynah Norway: «Fra hjerter i Norge» (NO, ~4:48)

Vertical 1080x1920, 30 fps, -14 LUFS. Norwegian only: ElevenLabs VO (voice Alistair) + Norwegian lip-synced staff interview.
Quality pipeline (denoise, per-shot WB, soft contrast, fine grain, vignette, optical-flow retiming) comes from Bisan;
editing language is Vaynah's own: whip-pans with motion blur, zoom-through, defocus cross, 10 fps stop-motion of the kits,
stabilised time-lapses/hyperlapses, light 3D camera moves.

## Build
```bash
export VAY_WORK=/home/user/vaynah VAY_FOOTAGE=".../فاينا نورواي" VAY_INTERVIEW=$VAY_WORK/interview.mp4
python3 eng/prep.py                          # per-shot intermediates (J=4)
python3 eng/render.py T0 T1 out/rN.mp4       # run 5 chunks in parallel, ~30 min
python3 audio/mix.py                         # VO + interview + kids' live thanks + clip ambience + hums + SFXI (stopmo_hits.json)
# concat chunks + end card, ONE final encode (x264 slow) + AAC
```
Media is never committed. Template / captions / textless logo end card: still to be agreed with the client.
