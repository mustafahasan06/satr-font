<div dir="rtl">

# خط ساتر (Sater)

للقراءة بالإنجليزية: [English](README.en.md)

خط يخفي الكلمات البذيئة بالعربية والإنجليزية والعربية المكتوبة بحروف لاتينية. تظهر ستارة كحلية بحاشية حمراء وذهبية في التطبيقات التي تعرض الألوان، وشريط بلون النص في التطبيقات الأخرى.

![نص مكتوب بخط ساتر كما يرسمه أندرويد 16](docs/preview.png)

يحدث الإخفاء داخل ملف الخط نفسه، فلا يحتاج أي تطبيق إلى قراءة رسائلك. وهو مبني على مشروع [Childsafe](https://github.com/therealharpaljadeja/childsafe) الذي يدعم الإنجليزية فقط.

لتغطية الكلمات البذيئة في معظم التطبيقات على أي هاتف بنظام أندرويد 13 أو أحدث، استخدم [تطبيق ساتر](https://github.com/mustafahasan06/satr). يعتمد التطبيق على هذا الخط كقائمة للكلمات.

تنبيه: تحتوي قوائم الكلمات في هذا المشروع على ألفاظ بذيئة مكتوبة بوضوح.

## التنزيل

[ملف الخط TTF](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/Sater.ttf) · [سمة شاومي MTZ](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/Sater.mtz) · [صفحة لتجربة الخط](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/try.html) · [رخصة الخط](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/OFL.txt)

## تجربته دون تثبيت

أرسل الملف `try.html` إلى الهاتف وافتحه في كروم. الخط موجود داخل الصفحة، فهي تعمل دون إنترنت.

## التثبيت على الهاتف

لا يوجد في أندرويد إعداد موحّد لتثبيت الخطوط، فالطريقة تختلف حسب الشركة. ولم تُجرَّب أي طريقة منها بعد مع هذا الخط على هاتف حقيقي.

| الهاتف | الطريقة | روت |
|---|---|---|
| شاومي وريدمي وبوكو (HyperOS وMIUI) | السكربت `install_poco.py` عبر USB، والشرح في الأسفل. | لا |
| سامسونج (One UI 8 أو أحدث) | تطبيق zFont 3 أو SamFonts مع استعادة الإعدادات من Samsung Cloud ([الشرح بالإنجليزية](https://www.androidsage.com/2026/09/22/how-to-install-custom-fonts-on-samsung-one-ui-9/)). تغلق سامسونج هذه الطرق باستمرار، وقد يزول الخط بعد إعادة التشغيل أو التحديث. | لا |
| بيكسل وغيره | وحدة Magisk أو KernelSU تستبدل الملف `Roboto-Regular.ttf`. | نعم |
| داخل تطبيقك أنت | انسخ `Sater.ttf` باسم `sater.ttf` إلى المجلد <code dir="ltr">res/font/</code> واستخدمه في `fontFamily`. يعمل على كل الهواتف. | لا |

### بوكو وريدمي وشاومي

لم تعد النسخ العالمية الجديدة من تطبيق السمات (HyperOS 3 وما بعده) تستورد ملفات <code dir="ltr">.mtz</code>. تتجاوز هذه الطريقة المشكلة من الكمبيوتر، دون تطبيقات إضافية على الهاتف:

1. على الكمبيوتر: نفّذ الأمر `winget install Google.PlatformTools` ثم افتح نافذة أوامر جديدة.
2. على الهاتف: اضغط سبع مرات على إصدار النظام في «الإعدادات» ثم «حول الهاتف»، ثم شغّل «تصحيح أخطاء USB» من «الإعدادات» ثم «إعدادات إضافية» ثم «خيارات المطور».
3. ضع `Sater.ttf` في مجلد اسمه `dist` بجانب السكربت. وصّل الهاتف عبر USB واسمح للكمبيوتر بالاتصال، ثم نفّذ الأمر <code dir="ltr">python install_poco.py</code> واتبع التعليمات.

يضع السكربت خط ساتر مكان خط مجاني من المتجر داخل مجلد تطبيق السمات، ويحفظ نسخة من الخط الأصلي في المجلد `backup`. قد يعيد HyperOS الخط القديم بعد ساعات أو أيام. وللتراجع بنفسك، طبّق الخط الافتراضي من تطبيق السمات. بعد الانتهاء، أوقف «تصحيح أخطاء USB».

إذا كان زر الاستيراد لا يزال موجودًا في تطبيق السمات (ملفي ثم السمات)، فاستورد `Sater.mtz` بدلًا من ذلك، ثم طبّقه من ملفي ثم الخطوط ثم المحلية.

## ما لا يستطيع فعله

- يخفي الكلمات على الشاشة فقط. تبقى الكلمة ظاهرة عند نسخ النص، وتقرؤها قارئات الشاشة والإشعارات المنطوقة.
- لا يخفي شيئًا في التطبيقات التي تستخدم خطًا خاصًا بها.
- لا يخفي الكلمات المكتوبة بمسافات بين حروفها (مثل `f u c k`)، لأن أندرويد يرسم كل كلمة وحدها. أما تطبيق ساتر فيغطّيها.
- لا يخفي الشتائم التي هي أيضًا كلمات عادية (كلب وحمار)، ولا الشتائم المؤلفة من كلمات عادية (ابن كلب)، لأن الخط يرى كل كلمة وحدها. يغطّي تطبيق ساتر العبارات دائمًا، والكلمات العادية إن أردت.
- يخفي بعض الكلمات التي لها معنى عادي أيضًا، مثل نيك، وهو اسم شخص كذلك.
- لا توجد قائمة تحوي كل الشتائم. إذا رأيت كلمة ناقصة، أو كلمة عادية أُخفيت بالخطأ، فأخبرنا في [صفحة المشاكل](https://github.com/mustafahasan06/satr-font/issues).

## تعديل الكلمات

اكتب كل كلمة في سطر، في الملف المناسب:

- `words-ar.txt` للعربية.
- `words-arabizi.txt` للعربيزي.
- `words.txt` للإنجليزية.
- `phrases.txt` للعبارات والشتائم الخفيفة. يستخدمه تطبيق ساتر وحده.

في أول كل ملف شرح لإشاراته بالإنجليزية. وفي الملف العربي تحدّد الإشارة بعد الكلمة ما يُخفى:

| الكتابة | المعنى |
|---|---|
| `كلمة` | تُخفى مع أي نهاية بعدها |
| `كلمة~` | تُخفى وحدها أو مع ضمير متصل (ك، ها، هم...) |
| `كلمة=` | تُخفى وحدها فقط |

يتعرّف الخط تلقائيًا على السوابق (و، ف، ب، ال، يا...)، والتشكيل، والتطويل، والحروف المكررة، والحروف المفصولة برموز.

إذا أُخفيت كلمة عربية عادية بالخطأ، فأضفها إلى `real-ar.txt` (ومع الإشارة `=` إذا كانت الكلمة تعود بذيئة مع الضمائر). وفي الملفين الآخرين غيّر الإشارة بعد الكلمة التي أخفتها. ثم أعد بناء الخط واختبره:

</div>

```sh
pip install -r requirements.txt
python build.py
python test.py
python test.py some-word-list.txt
```

<div dir="rtl">

يعرض الأمر الأخير أيضًا الكلمات التي تُخفى من أي قائمة كلمات تعطيه إياها.

## المصادر والرخص

- الطريقة والقواعد الإنجليزية وقوائم الكلمات: [Childsafe](https://github.com/therealharpaljadeja/childsafe) من Harpal Jadeja، برخصة MIT. والسكربتات هنا بالرخصة [نفسها](LICENSE).
- الحروف: خط [وزيرمتن Vazirmatn](https://github.com/rastikerdar/vazirmatn)، برخصة [SIL Open Font License](OFL.txt). وخط ساتر منشور بالرخصة نفسها.
- طريقة تبديل الخط على بوكو: [ios-emoji-font-hyperos](https://github.com/chigarow/ios-emoji-font-hyperos).
- بنية ملف السمة لبوكو: [hyperos-font-mtz](https://github.com/zhangswings/hyperos-font-mtz)، برخصة MIT.
- قوائم الكلمات: جزء منها من [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words) من Shutterstock والمساهمين، برخصة [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)، مع تعديلات.
- وأُخذت كلمات مفردة أيضًا من قوائم وبيانات منشورة أخرى، منها: [profanity-filter](https://github.com/IEvangelist/profanity-filter)، [arabic-profanity](https://github.com/Salem-qahtani/arabic-profanity)، [iraqi-dialect-bad-words](https://github.com/karam-fikre/iraqi-dialect-bad-words)، [bad-words-AR](https://github.com/ASammour/bad-words-AR)، [ArabicSlangProfanity](https://github.com/AhmedRedaAmin/ArabicSlangProfanity) (برخصة MIT)، و[MAGHREB-HOF](https://doi.org/10.5281/zenodo.19048126) (CC BY 4.0)، [SudaHate](https://github.com/ismailateam/-SudaHate-Sudanese-Hate-Speech-and-Abusive-Dataset) (CC0)، [L-HSAB](https://github.com/Hala-Mulki/L-HSAB-First-Arabic-Levantine-HateSpeech-Dataset)، [T-HSAB](https://github.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset)، و[ويكاموس الإنجليزي](https://en.wiktionary.org/wiki/Category:Arabic_vulgarities).

</div>
