# DRF Video Engine

محرك إنتاج فيديوهات الحملات العمودية (9:16) لمؤسسة دعوة الإغاثية (DAWAH RELIEF D.R.F):
من اللقطات الميدانية الحقيقية والفويس أوفر إلى نسخة نهائية جاهزة للنشر، بعدة لغات.

A data-driven renderer for vertical documentary / aid-campaign videos: shots, speed ramps, grade,
word-synced captions, animated numbers, brand watermark, end card and the audio mix, all driven by YAML.

## البناء بأمر واحد / One-command build

```bash
python3 build.py                      # كل اللغات: en, no, ar
python3 build.py --lang ar            # لغة واحدة
python3 build.py --only-audio         # إعادة مزج الصوت فقط بدون رندر الصورة
python3 build.py --project projects/<name> --name <FileName>
```

ينفّذ تلقائيًا: تجهيز الفويس للغات الأخرى، رندر 3 أجزاء بالتوازي، الخاتمة، مزج الصوت، الدمج،
ثم فحص الجودة. الناتج في `$DRF_WORK/builds/<التاريخ>/`: ملف لكل لغة + `qa-<lang>.txt` + `build-report.md`.

## أدوات الإخراج الاحترافي / Pro toolkit

النماذج في `models/` (لا تُرفع): `depth_anything_v2_vits.onnx` من
github.com/fabio-sim/Depth-Anything-ONNX (release v2.0.0) و `blaze_face_short_range.tflite` من MediaPipe.

| الأداة | ماذا تفعل |
|---|---|
| `tools/analyze_footage.py` | يقيس الحدة والثبات والحركة والتعريض والوجوه لكل مقطع، ويكتشف لحظات الفعل (وضع/توقف)، ويرتب أفضل نوافذ 3 ثوانٍ → `analysis/ranking.md` + صورة لكل مقطع |
| `engine/ramps.py` | 10 قوالب سبيد رامب بمنحنيات bezier، تضع لحظة الفعل على الكلمة بالضبط (`ramp:` في project.yaml) |
| `tools/ramp_graph.py` | رسم جراف السرعة للقوالب أو لكل لقطات المشروع |
| `engine/camera.py` | `interp: flow` (استيفاء بالـoptical flow)، `mblur`، `handheld`، `follow` (تتبع الهدف)، `parallax` (عمق ثلاثي الأبعاد) |
| `tools/shot_preview.py` | معاينة لقطة واحدة بسرعة لتجربة الرامب والكاميرا |
| `engine/motion_lib.py` | حركات نصوص: rise, blur_in, mask_wipe, slam, tracking, typewriter + counter بنابض؛ عربي RTL |
| `tools/motion_gallery.py` | فيديو يعرض كل الحركات للاختيار |
| `tools/sfx_catalog.py` | يصنف كل ملفات المؤثرات (whoosh/impact/riser/tick/ambience…) ويقيس قمة كل صوت → `brand/sfx-catalog.yaml` |
| `tools/auto_sfx.py` | يقرأ المونتاج ويضع المؤثرات على كل حدث (whip, impact, slam, صمت, بطاقات) + stem للمعاينة |

مثال لقطة في project.yaml:
```yaml
- clip: '38'
  t0: 29.3
  t1: 31.5
  ramp: {preset: speed_slam, action: 5.3, hit: 1.0}   # الحذاء يلمس الأرض على الكلمة
  interp: flow
  mblur: 0.6
  handheld: 5
  z: [1.10, 1.16]
  pre: warm
```

## المخرج الآلي والألوان / Auto-director & colour

```bash
python3 tools/analyze_footage.py                 # 1. حلّل اللقطات
python3 tools/director.py [--seed 2] [--use-style]   # 2. المخرج يكتب المونتاج من النص والفويس
python3 build.py --project-file projects/<p>/project.director.yaml --name X_director
python3 tools/color_match.py [--ref 38 | --style] [--apply]   # توحيد ألوان اللقطات
python3 tools/style_from_ref.py ref.mp4 --name look           # ستايل + LUT من فيديو مرجعي
```

- `director.yaml`: وصف كل مقطع ووسومه، الكلمات ← الوسوم، الفصول (الإيقاع، الرامب، الحركات، الدرجة اللونية)، والمقاطع المقفلة (اللحظات المعتمدة لا تتغير).
- مخرجات المخرج: `project.director.yaml` + `director-plan.md` (لماذا اختار كل لقطة) + `director-board.jpg`.
- كل قطع يقع على بداية كلمة، والمخرج يفضّل الوقفات وحدود الفصول، ويتجنب القطع على أدوات الربط.
- `--seed` يعطي نسخة إخراج مختلفة بنفس القواعد.
- `<name>.cube` يعمل في Premiere و After Effects (Lumetri) و Resolve.

## البنية / Layout

```
brand/      brand.yaml (ألوان، خطوط، علامة مائية، شارة Vipps، الخاتمة) + ملفات الشعار
engine/     محرك الرندر (paths, engine, full, overlays, motion, endcard, audio_*, *_patch)
projects/   مشروع لكل فيديو: project.yaml + lang/<xx>.yaml + lang/<xx>-words.json
tools/      qa_check (فحص الجودة)، align_en (مزامنة الكلمات)، tighten_vo، split_logo_layers
```

## الإعداد / Setup

```bash
sudo apt install ffmpeg fonts-inter        # ffmpeg is required
pip install -r requirements.txt
```

Paths are set with environment variables (defaults in `engine/paths.py`):

| Variable | Meaning |
|---|---|
| `DRF_PROJECT` | project folder (default `projects/warm-winter-2`) |
| `DRF_WORK` | VO, audio and final outputs |
| `DRF_FOOTAGE` | raw field footage folder |
| `DRF_BUILD` | scratch renders (default `/tmp/drf-build/`) |
| `DRF_BRAND` | brand folder (default `brand/`) |
| `DRF_FONT_INTER`, `DRF_FONT_CAIRO` | font folders (Inter Display, Cairo) |

Media (mp4/wav/mp3) is never committed; keep it in `DRF_WORK` / `DRF_FOOTAGE`.

## خطوات فيديو جديد / New video workflow

1. انسخ `projects/warm-winter-2` إلى `projects/<اسم-الحملة>`.
2. عدّل `project.yaml`: اللقطات (clip, t0, t1, remap للسرعة, z/dx/dy للحركة)، البطاقات، الشبكة، المتحدث.
3. عدّل `lang/en.yaml` (الهوك، العناوين، توقيت الأرقام، اسم المتحدث وترجمته).
4. ولّد الفويس أوفر، ثم استخرج توقيت الكلمات:
   حوّل الصوت إلى 16kHz mono raw في `$DRF_BUILD/vo16.raw` ثم شغّل `python3 tools/align_en.py`
   (الناتج `$DRF_BUILD/vo_words.json`؛ انسخه إلى `projects/<name>/lang/en-words.json`).
5. ارندر (3 أجزاء بالتوازي ثم الخاتمة):

```bash
export DRF_PROJECT=projects/<name>
python3 engine/full.py 0 21    $DRF_BUILD/c1.mp4 &
python3 engine/full.py 21 43.2 $DRF_BUILD/c2.mp4 &
python3 engine/full.py 43.2 60.9 $DRF_BUILD/c3.mp4 &   # writes tail frame for the end card
wait
python3 engine/endcard.py
python3 engine/audio_full.py
# concat c1..c3 + end card, mux full_mix.wav
```

6. نسخ اللغات: `VLANG=no` أو `VLANG=ar` قبل `full.py`، مع `audio_no.py` / `audio_ar.py`
   (العربية تستخدم خط Cairo مع RAQM واتجاه RTL).

## فحص الجودة / QA

```bash
python3 tools/qa_check.py final.mp4 --duration 68.9 --silence 11.03 12.10 --speaker 53.0 60.9
```

Checks resolution/fps, audio, duration, loudness (-14 LUFS) and true peak, unexpected black frames,
planned and unplanned silences, and speaker level. Prints PASS/FAIL per check.

## قواعد ثابتة / House rules

- لقطات ميدانية حقيقية فقط؛ لا يُقدَّم أي مرئي مولّد بالذكاء الاصطناعي على أنه توثيق حقيقي.
- تأكيد التكلفة قبل استخدام رصيد Higgsfield.
- الصوت: -14 LUFS، ذروة ≤ -1 dBTP، بلا موسيقى (مؤثرات + همهمات تحت الفويس).
- المخرجات: 720x1280، 30fps.
