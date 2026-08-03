# NAS VocalChanger

واجهة Windows بسيطة لتنظيم ملفات Singing Voice Conversion وتجهيزها للعمل مع Seed-VC.

## الوظيفة

- تحديد ملف الغناء الأصلي Source Vocal.
- تحديد ملف الصوت المرجعي Reference Voice.
- تسمية الملفات بحسب المشروع، القسم، الطبقة، رقم التسجيل والصوت المستهدف.
- نسخ الملفات تلقائياً إلى مجلد مشروع منظم.
- إنشاء `project.json` يحتوي إعدادات المشروع واسم ملف الإخراج المقترح.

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

مثال:

```text
SRC_CHOIR_TENOR_T01.wav
REF_VOICE_B.wav
SVC_SRC_CHOIR_TENOR_T01_VOICE_B.wav
```

عند وجود ملف بالاسم نفسه، يضاف رقم إصدار تلقائياً مثل `V02`.

## المتطلبات

- Windows 10 أو Windows 11.
- Python 3.10 x64.
- Python Launcher `py`.
- لا توجد مكتبات Python خارجية؛ الواجهة مبنية بـTkinter.

## التثبيت

افتح PowerShell داخل مجلد المستودع وشغّل:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\setup_project.ps1
```

السكربت ينشئ:

- Workspace افتراضي في `H:\AI-Audio\VocalChanger\Projects`.
- قالب المجلدات.
- ملف تشغيل محلي `run_vocal_changer.cmd`.
- اختصار `NAS VocalChanger` على سطح المكتب.
- ملف إعداد `vocalchanger.config.json`.

## التشغيل المباشر

```powershell
py -3.10 .\app.py
```

## آلية الاستخدام

1. اكتب اسم المشروع.
2. حدد Source Vocal.
3. حدد Reference Voice مصرحاً باستخدامه.
4. اختر Section وRole وTake وTarget Voice.
5. اضغط `Create project and copy files`.
6. استخدم ملف `Input` كمصدر وملف `Reference` كمرجع في Seed-VC.
7. احفظ النتائج في `Output` ثم انقل المقبول إلى `Approved`.

## ملاحظات صوتية

- يفضل Source بصيغة Mono WAV، 44.1 kHz، 24-bit وبدون Reverb أو Delay.
- لا تحول نسخاً مكررة من التسجيل نفسه؛ استخدم Takes حقيقية مختلفة.
- استخدم أصواتاً تملكها أو لديك إذن واضح باستخدامها.
