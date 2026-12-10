# مخيم النسيم / Al-Naseem — توزيع الكسوة داخل الخيمة

فيديو عمودي 9:16 (720×1280، 30fps، ‎-14 LUFS) بثلاث لغات: عربي، إنجليزي، نرويجي.
المخرجات المعتمدة (ليست في المستودع): `Naseem_AR_v1.mp4`, `Naseem_EN_v1.mp4`, `Naseem_NO_v1.mp4` — 72.6s
(64.6s مونتاج + 8s الخاتمة المعتمدة).

This project uses a newer cinematic pipeline than `projects/warm-winter-2` (kept separate on purpose).

## القرارات المعتمدة / Approved decisions
- السرد: معاناة الأطفال ← «وصلت الكسوة» متابعة الفريق وقياس الملابس ← «عادت إلى مكانها» الفرح بالملابس الجديدة. إيقاع هادئ ومعبّر. لا أرقام، ولا فكرة «من البركس إلى المخيم»، و«طقمه الكامل» لا «كيسه».
- المونتاج: الأولوية لاختيار اللقطات ونقاط الدخول والخروج؛ ماتش كت وتايم لابس كأسلوب رئيسي، كاميرا ثلاثية الأبعاد، زوم، سبيد رامب خفيف.
- صوت الفتاة الحي «شكرًا» = `IMG_9759` 1.5–5.5s عند 42.4s، والفويس متوقف؛ صوت باقي اللقطات مكتوم.
- الفويس: Gideon على ElevenLabs (Higgsfield `text2speech_v2`, variant `elevenlabs`, voice `1ad38ba4-9cc4-4f2f-9fde-b0fefdf67ae5`).
  الإنجليزي والنرويجي: كل جملة توضع عند بداية الجملة العربية المقابلة (`SEG` في `tpl/capen.py`, `tpl/capno.py`).
- الكابشن «من البرد إلى الدفء»: خط Thmanyah Serif Display **Bold** لكل اللغات؛ الإنجليزي والنرويجي Title Case.
  كل كلمة تُكتب بمسحة ضوء مع صعود وضبابية→حدة، تولد بلون بارد وتدفأ إلى العاجي، والكلمة المفتاحية تشتعل كهرماني→أحمر
  مع توهج وشعاع أفقي وخط ضوء تحتها. تعتيم خفيف أسفل الكادر للقراءة.
- القالب: القلب أعلى اليسار ونبضه متزامن مع دخول شريط Vipps (دورة 7.2s)؛ خط تقدّم 4px (كحلي→أزرق، رأس شرارة دافئة)
  يلتف حول الكادر من الزاوية العليا اليسرى ويلتئم كمستطيل عند بداية الخاتمة تمامًا (64.6s). الخاتمة تأتي بعد آخر لقطة ولا يُقص شيء من المونتاج.
- الصوت: بلا موسيقى؛ آهات + مؤثرات سينمائية بطبقات من مجلد `SFXI-` (رياح، درون، رعد بعيد، ضربات، نبض، ساعة وتروس للتايم لابس، ضحكات أطفال للفرح) تحت مستوى الفويس.

## الملفات / Files
```
eng/look.py       grade (cold/mid/warm looks, skin protect, filmic shoulder, grain)
eng/prep.py       per-shot intermediates 792x1408: trim, time-lapse (setpts+tmix), vidstab
eng/render.py     shots: speed ramps, 3D camera (homography yaw/pitch/roll + zoom/pan), transitions
eng/timeline.py   the edit: 27 shots, VO parts, girl's live line
eng/run_video.py  render a time range:  python3 eng/run_video.py T0 T1 out.mp4
eng/mix_ar.py     AR mix (VO parts + girl + hums + layered SFX + end-card SFX) -> $NASEEM_WORK/out/mix_ar.wav
eng/mix_en.py, eng/mix_no.py   same mix with EN / NO VO segments
tpl/capar.py      Arabic phrase timings (24 VO phrases) + base caption helpers
tpl/capar3.py     caption v3 + template corner + progress line   (VLANG=en|no switches language)
tpl/capen.py, tpl/capno.py     EN / NO segments, Title-Case lines, keywords
tpl/apply3.py     overlay pass:  python3 tpl/apply3.py video.mp4 T0 T1 out.mp4 64.6
tpl/endpost.py    progress-line fade + closing pulse on the end card
```

## البناء / Build
```bash
export NASEEM_WORK=/home/user/naseem          # vo/, prep/, out/
export NASEEM_FOOTAGE=/path/to/بركس-folder     # field footage + SFXI- sound folder
export THMANYAH_BOLD=/path/thmanyahserifdisplay-Bold.otf
# 1) graded edit (4 chunks in parallel), then concat -> $NASEEM_WORK/out/video.mp4
python3 eng/run_video.py 0 16.2 part_a.mp4   # ... 16.2-32.4, 32.4-48.6, 48.6-64.6
# 2) captions + template per language (4 chunks in parallel each), concat -> main.mp4
VLANG=en python3 tpl/apply3.py $NASEEM_WORK/out/video.mp4 0 16.2 e0.mp4 64.6   # omit VLANG for Arabic
# 3) end card: last frame of main.mp4 x30 -> $DRF_BUILD/mo/end_bg.raw, copy brand/layers/N_*.png to $DRF_BUILD/mo/,
#    python3 ../../engine/endcard.py ; python3 tpl/endpost.py   -> /tmp/end_final.mp4
# 4) audio: python3 eng/mix_ar.py | mix_en.py | mix_no.py
# 5) concat main + end card, mux with the mix (aac 256k, +faststart)
```
Media is never committed.
