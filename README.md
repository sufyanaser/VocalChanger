# NAS VocalChanger V03

أداة Windows لتنظيم مشاريع Singing Voice Conversion وتشغيل HQ-SVC محلياً عبر WSL من دون كتابة أوامر بعد الإعداد الأول.

## الوظائف

- اختيار `Source Vocal` و`Reference Voice`.
- تسمية الملفات حسب المشروع والقسم والطبقة ورقم التسجيل والصوت المستهدف.
- إنشاء بنية مشروع ثابتة وحفظ سجل العمليات في `Config/project.json`.
- تشغيل HQ-SVC وإيقافه من واجهة سطح المكتب.
- فتح واجهة HQ-SVC على رابط ثابت:

```text
http://127.0.0.1:7861
```

- فحص حالة WSL وHQ-SVC وNVIDIA GPU.
- فتح Workspace وملف Log مباشرة.

## الاستخدام لأول مرة

1. افتح تبويب `HQ-SVC Engine`.
2. اضغط `Install / Repair HQ-SVC`.
3. إن لم يكن WSL Ubuntu مثبتاً، ستفتح الأداة PowerShell كمسؤول لتشغيل:

```text
wsl --install -d Ubuntu
```

4. بعد تثبيت Ubuntu وإعادة التشغيل عند الحاجة، اضغط زر التثبيت مرة أخرى.
5. أكمل العملية داخل نافذة Terminal الظاهرة. قد يطلب Ubuntu كلمة مرور المستخدم عند تثبيت الحزم.
6. بعد ظهور `HQ-SVC setup completed`، أغلق Terminal.

## التشغيل اليومي

```text
Start and Open
```

يقوم التطبيق بـ:

```text
تشغيل WSL
→ تشغيل HQ-SVC
→ انتظار تحميل النماذج
→ فحص الرابط
→ فتح المتصفح تلقائياً
```

للإيقاف استخدم:

```text
Stop Engine
```

## البيئة

يُثبت HQ-SVC داخل Ubuntu في:

```text
~/HQ-SVC
```

ويستخدم البيئة الرسمية المنشورة من المشروع. تبقى بيئة HQ-SVC منفصلة عن Seed-VC ولا تعدّلها.

## Workspace الصوتي

```text
H:\AI-Audio\HQ-SVC\Workspace
├── Input
├── Reference
├── Output
├── Approved
├── Rejected
└── Logs
```

يتم إنشاء المجلدات عند الضغط على `Open HQ-SVC Workspace`.

## بنية مشاريع VocalChanger

```text
Documents/NAS VocalChanger/Projects/PROJECT_NAME
├── Input
├── Reference
├── Output
├── Approved
├── Rejected
├── Logs
└── Config/project.json
```

## مواصفات الملفات المفضلة

```text
Mono WAV
44.1 kHz
24-bit
Dry
بدون Reverb أو Delay أو Limiter
```

## متطلبات HQ-SVC

- Windows 10 أو Windows 11.
- WSL 2 مع Ubuntu.
- NVIDIA GPU متاح داخل WSL.
- اتصال بالإنترنت أثناء التثبيت الأول.
- مساحة تخزين كافية للبيئة والنماذج.

## نظام الإصدارات

كل تطوير يصدر برقم مستقل ولا يستبدل النسخة السابقة:

```text
V01 → V02 → V03 → V04
```

GitHub Actions يبني:

```text
NAS VocalChanger V03.exe
SHA256SUMS-V03.txt
```

## الاستخدام المسؤول

استخدم فقط تسجيلات وأصواتاً تملكها أو لديك موافقة واضحة على استخدامها في التحويل أو التدريب.
