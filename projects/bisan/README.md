# مخيم بيسان / Bisan — توزيع الكسوة (انتظارٌ… ينتهي بفرحة)

فيديو عمودي **1080×1920**، 30fps، ‎-14 LUFS. 86.6s مونتاج + 8s الخاتمة = 94.6s.

## الجديد مقارنة بالنسيم (طلب العميل: جودة وتلوين أنظف)
- كل شيء بدقة 1080×1920 (النسيم كان 720p). القالب والخاتمة مبنيان بدقة 1080 أصلًا (ليسا مكبّرين).
- تنظيف نويز زمني (`hqdn3d`) قبل أي معالجة؛ جرين ناعم جدًا بالدقة الكاملة في المناطق المتوسطة فقط.
- تلوين: توازن أبيض وتعريض محسوبان **مرة واحدة لكل لقطة** (بلا وميض)، لا يُعتَّم المشهد المضيء، كونتراست ناعم، حماية البشرة، فينييت 14%.
- الوسطيات شبه بلا فقد (crf 11-12) وضغط نهائي واحد x264 slow.
- التايم لابس: تمويه حركة من إطارين متتاليين فقط ثم انتقاء (بلا أشباح)، والعرض بدون مزج إطارات.

## البناء
```bash
export BISAN_WORK=/home/user/bisan BISAN_FOOTAGE=".../مخيم بيسان" THMANYAH_BOLD=.../thmanyahserifdisplay-Bold.otf
python3 eng/prep.py                              # intermediates
python3 eng/render.py T0 T1 out.mp4              # graded edit (run 4 chunks in parallel), concat -> video.mp4
python3 tpl/apply.py video.mp4 T0 T1 m.mp4       # captions + heart/Vipps + progress frame (4 chunks)
# end card: layers via tpl/split_logo_layers_1080.py -> $BISAN_WORK/mo/; end_bg.raw = templated last frame x30
python3 tpl/endcard.py && python3 tpl/endpost.py
python3 audio/mix_ar.py
# concat main + end card, ONE final encode (libx264 slow crf 16, film) + aac 256k
```
Media is never committed.

## v2 (2026-12-11): smooth motion
- Every speed change is done in `prep.py` with motion-compensated interpolation (`minterpolate` mci/aobmc):
  constant-speed shots are retimed to exactly one frame per output frame; speed ramps get a 120 fps optical-flow master.
- `render.py` maps output frames 1:1 to prep frames (no fractional frame blending, which caused judder and duplicate frames).
- Preps are tail-padded by 0.5 s so a shot never runs short of frames.
