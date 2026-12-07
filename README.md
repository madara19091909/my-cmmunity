# CPR Connect 0.1.0 — Damar

نسخة Flutter أولية مستقلة عن المود، لنظام Android. واجهة عربية RTL داكنة، تسجيل بالبريد، طلب عضوية، دردشة عامة خاصة بالأعضاء المعتمدين، إبلاغ وإخفاء الرسائل، إعلانات، تصنيفات Minecraft وملف شخصي، ولوحة إدارة. لا يوجد ربط مباشر باللعبة أو أوامر سيرفر حتى المرحلة التالية. Firestore غير مستخدم حالياً؛ البيانات التشغيلية في Realtime Database فقط.

## 1. Firebase
1. افتح المشروع `my-community-23a5b` في Firebase Console. من Project settings → General → Your apps → Add app → Android، سجل Package name: `com.damar.cprconnect` (لا تحتاج SHA لتسجيل البريد). نزّل `google-services.json`.
2. Authentication → Sign-in method: فعّل Email/Password. Google Sign-In غير مبرمج بهذه النسخة.
3. Realtime Database → Rules: احفظ نسخة من القواعد الموجودة. الملف `firebase/database.rules.json` نموذج كامل لمشروع CPR فقط؛ إذا توجد بيانات أو تطبيقات أخرى ادمج CPR مع قواعدك ولا تمسح القواعد الأخرى. انشر القواعد. اترك `REPLACE_WITH_BRIDGE_UID` كما هو إلى حين ربط المود؛ لا يسمح ذلك للجسر الحقيقي بالكتابة بعد. لا تفتح قاعدة البيانات للعامة.
4. بعد تثبيت APK سجل حسابك وأدخل اسم عرض. انسخ UID من Authentication → Users. من Realtime Database → Data أضف قيمة نصية `owner` تحت `CPR/roles/<UID>` باستخدام Firebase Console المصرح لك بإدارته. لا تعطي دور owner لغير المالك. بعدها تظهر لوحة الإدارة. الأعضاء الجدد ينتظرون موافقة الإدارة. لا تحفظ كلمات مرور أو Service Account في GitHub أو التطبيق.

## 2. GitHub Actions (لا تحتاج تثبيت Flutter محلياً)
1. فك ZIP وارفع الملفات والمجلدات بما فيها `.github/workflows/android.yml` إلى جذر مستودع GitHub خاص بك، فرع main. إذا لم ترفع المجلد المخفي أنشئ ملف workflow بالمسار نفسه يدوياً.
2. من المستودع Settings → Secrets and variables → Actions → New repository secret؛ الاسم `FIREBASE_ANDROID_JSON` والقيمة محتوى `google-services.json` كاملاً (ملف إعداد تطبيق Android، وليس مفتاح Service Account). لا تنشر الملف علناً بلا داعٍ. هذه الإعدادات تصبح ضمن التطبيق وليست آلية تفويض؛ الحماية تعتمد على Auth والقواعد.
3. Actions → Build CPR Connect Android → Run workflow. بعد نجاح البناء نزّل Artifact باسم `CPR-Connect-Android` وفك ضغطه لتجد `app-release.apk`. البناء بدون إعداد Firebase يعطي معاينة فقط. APK نسخة اختبار، تستخدم توقيع Flutter التجريبي؛ للنشر الرسمي أنشئ توقيع إصدار خاصاً.
4. إذا فشل البناء، افحص سجل Actions. لم يتوفر Flutter/Android SDK في بيئة إعداد هذا الملف؛ لم يتم تنفيذ البناء أو الاختبار على هاتف أو Firebase حقيقي.

## 3. بناء محلي اختياري
ضع `google-services.json` في جذر المشروع، ثم:
```
python3 tools/prepare_android.py
cd build_android
flutter pub get
flutter analyze lib
flutter build apk --release --dart-define-from-file=firebase_defines.json
```
يتطلب Flutter stable وAndroid SDK وJDK 17 وPython 3. يقوم السكربت بتوليد مشروع Android جديد في build_android ويزيل المجلد السابق عند إعادة تشغيله. لا تضع ملفاتك اليدوية هناك. لا يحتاج Google Services Gradle plugin لأن FirebaseOptions تُمرّر صراحة. Google Sign-In يحتاج إعداداً إضافياً لاحقاً.

## 4. بنية البيانات
- `CPR/server_status`: version, onlineCount, updatedAt (متوافق مع CPR Bridge 0.0.2).
- `CPR/player_statistics/<id>`: name, kills, deaths (متوافق مع CPR Bridge 0.0.2، أعلى 100 فقط).
- `CPR/profiles/<uid>`: name, createdAt، اسم عرض وليس هوية Minecraft موثقة.
- `CPR/roles/<uid>`: member/admin/owner؛ owner/admin يتم تعيينهما من Console حصراً. الإدارة تقبل العضوية أو تلغيها.
- `CPR/live_chat/<id>`: uid, name, text, source, createdAt، آخر 100 رسالة.
- `CPR/announcement`: آخر إعلان.
- `CPR/reports/<uid>/<messageId>`: البلاغات للإدارة؛ `CPR/blocks/<uid>/<target>`: إخفاء محلي لحساب المستخدم.

## 5. قبل النشر العام
اختبر القواعد عبر Firebase Emulator بحسابين عاديين، مالك، عضو غير معتمد وحساب الجسر. تحقق أن العضو لا يمنح نفسه صلاحيات، لا يغير إحصائيات اللعبة، لا يرسل بصفة عضو آخر، ولا يقرأ البلاغات؛ وأن الحساب غير المعتمد لا يقرأ الدردشة. اختبر حذف الرسائل، العضوية، الحظر المحلي، الانقطاع وعودة الاتصال. هذه النسخة لا تشمل تحديد معدل الرسائل من الخادم أو سجل تدقيق إداري أو حذف الحساب من التطبيق أو سياسة احتفاظ تلقائية؛ يجب إضافتها قبل التوسع. لا تنشر بيانات اللاعبين الشخصية؛ لا توجد دردشة خاصة أو مشاركة صور. تظهر حالة السيرفر غير مؤكدة عند غياب heartbeat حديث؛ لا يوجد اختبار اتصال فعلي إلى Aternos من التطبيق. 

مراجع:
- https://firebase.google.com/docs/flutter/setup
- https://firebase.google.com/docs/database/security
- https://firebase.google.com/docs/database/security/rules-conditions
