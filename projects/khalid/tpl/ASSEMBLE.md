# Final assembly with intro + outro (Khalid_AR_v3, 72.9s)
1. intro v10 -> v10_tr.mp4: last 0.55s zoom-blur push (8 stacked scales around 540,1280) + fade to black (inline python, see thread 2026-12-15).
2. ffmpeg: concat [v10_tr 5s][film m_0..m_48 63.3s], xfade=fade 0.4 @67.9 into outro v1 (5s).
   Audio: a4.wav (fade out 4.5-5), mix_full.wav trimmed 0-63.3 (fade 62.9) delayed 5.0s, outro a.wav delayed 67.9s; amix normalize=0.
   x264 slow crf16 tune film maxrate 20M, aac 256k. Result -15.1 LUFS.
