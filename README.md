# NAS VocalChanger V02

أداة Windows خفيفة لتنظيم ملفات Singing Voice Conversion وتجهيزها للعمل مع Seed-VC.

## الوظيفة

- تحديد ملف الغناء الأصلي `Source Vocal`.
- تحديد ملف الصوت المرجعي `Reference Voice`.
- تسمية الملفات بحسب المشروع والقسم والطبقة ورقم التسجيل والصوت المستهدف.
- نسخ الملفات إلى بنية مشروع ثابتة.
- حفظ سجل كل عمليات المشروع داخل `Config/project.json` من دون استبدال العمليات السابقة.
- حفظ Workspace المستخدم تلقائياً.

## المسار الافتراضي

```text
Documents/NAS VocalChanger/Projects
```

يمكن تغييره من الواجهة، ويتم حفظ الاختيار في:

```text
%APPDATA%/NAS VocalChanger/settings.json
```

## البنية الناتجة

```text
Projects/PROJECT_NAME/
├── Input/
├── Reference/
├── Output/
├── Approved/
├── Rejected/
├── Logs/
├── Config/project.json
└── README.txt
```

## التسمية

```text
SRC_CHOIR_TENOR_T01.wav
REF_VOICE_B.wav
SVC_CHOIR_TENOR_T01_VOICE_B.wav
```

عند وجود ملف بالاسم نفسه يضاف رقم مراجعة تلقائياً مثل `_V02`.

## الاستخدام

1. اكتب اسم المشروع؛ الأسماء العربية مدعومة.
2. اختر Source Vocal وReference Voice مختلفين.
3. حدد Section وRole وTake وTarget Voice.
4. اضغط `Create project and copy files`.
5. استخدم ملفات `Input` و`Reference` داخل Seed-VC.
6. احفظ الناتج في `Output` ثم انقل المقبول إلى `Approved`.

## مواصفات الملفات المفضلة

```text
Mono WAV
44.1 kHz
24-bit
Dry
بدون Reverb أو Delay أو Limiter
```

الأداة تقبل أيضاً FLAC وMP3 وM4A وAIFF وAIF، لكنها لا تقوم بتحويل الصيغة أو Sample Rate في V02.

## البناء

كل إصدار جديد يحمل رقماً مستقلاً:

```text
V01 → V02 → V03
```

GitHub Actions يبني ملف Windows تنفيذي باسم:

```text
NAS VocalChanger V02.exe
```

## الخصوصية والاستخدام

استخدم فقط أصواتاً تملكها أو لديك موافقة واضحة على استخدامها كأصوات مرجعية.
