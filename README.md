# منصة تعلّم | Educational Platform

نسخة أولية عملية (MVP) لمنصة تعليمية بواجهتين: الأدمن والطالب.

## المتطلبات
- Python 3.10 أو أحدث
- اتصال إنترنت اختياري لتحميل خط Cairo من Google Fonts

## التشغيل على Windows
1. فك ضغط الملف وافتح المجلد في VS Code.
2. افتح Terminal داخل المجلد.
3. أنشئ بيئة افتراضية:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```
4. ثبت المكتبات:
   ```powershell
   pip install -r requirements.txt
   ```
5. أنشئ جداول قاعدة البيانات:
   ```powershell
   py manage.py makemigrations learning
   py manage.py migrate
   ```
6. أنشئ حساب الأدمن:
   ```powershell
   py manage.py createsuperuser
   ```
7. شغّل الموقع:
   ```powershell
   py manage.py runserver
   ```
8. افتح: http://127.0.0.1:8000/

## التشغيل على Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations learning
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## الصفحات
- `/` الصفحة الرئيسية والكورسات المنشورة.
- `/register/` إنشاء حساب طالب.
- `/login/` تسجيل الدخول.
- `/dashboard/` لوحة الطالب.
- `/admin-panel/` لوحة الأدمن (تحتاج حساب staff/superuser).
- `/admin-panel/courses/new/` إضافة كورس.
- `/admin-panel/students/` إدارة الطلاب وإضافة رصيد.
- `/django-admin/` لوحة Django الإدارية.

## ما الذي يعمل؟
- تسجيل الطلاب وتسجيل الدخول والخروج.
- إنشاء كورسات وإضافة محاضرات وروابط فيديو وملفات.
- اشتراك الطالب في كورس باستخدام رصيد المحفظة.
- منع مشاهدة المحاضرات لغير المشتركين.
- إضافة رصيد للطالب من لوحة الأدمن مع سجل للمعاملات.
- عرض آخر حركات المحفظة وإحصائيات أساسية للأدمن.

## ملاحظات مهمة قبل النشر الحقيقي
هذه نسخة MVP للتجربة والتطوير وليست جاهزة لاستقبال مدفوعات حقيقية أو نشر تجاري مباشر.
- قاعدة البيانات الافتراضية SQLite للتشغيل السريع محلياً؛ يمكن نقلها إلى PostgreSQL قبل النشر.
- لا يوجد تكامل دفع إلكتروني حتى الآن؛ إضافة الرصيد تتم يدوياً من الأدمن.
- استخدم استضافة فيديو خاصة/محمية وروابط موقعة عند النشر. رابط YouTube غير المدرج ليس حماية قوية.
- غيّر `SECRET_KEY`، عطّل `DEBUG`، واضبط `ALLOWED_HOSTS` وHTTPS قبل النشر.
- يفضل إضافة اختبارات آلية، نسخ احتياطي، سجل تدقيق مالي، وإدارة صلاحيات أكثر تفصيلاً قبل الاستخدام التجاري.
