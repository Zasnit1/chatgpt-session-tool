\# ChatGPT Promo \& Session Tool



\*\*Author:\*\* `zasnit`  

\*\*Telegram:\*\* \[t.me/zasnit](https://t.me/zasnit)



\[English Guide](#english-guide) | \[الدليل بالعربية](#الدليل-بالعربية)



\---



\## English Guide



A desktop GUI tool built with Python (`tkinter`) for verifying ChatGPT sessions/tokens, injecting cookies into Chrome via CDP, switching to the \*\*Business\*\* pricing tab, capturing a verification screenshot, and running the Business promo checkout script automatically.



\### Features

\- \*\*Bilingual UI:\*\* Defaults to English with instant switching to Arabic (`العربية` / `English`).

\- \*\*Local JWT Decoder:\*\* Inspects `accessToken` payload offline (email, user ID, plan type, expiry, scopes).

\- \*\*Session \& Account Verification:\*\* Tests cookies and tokens directly against `/api/auth/session`, `/backend-api/me`, and `/backend-api/conversations` using Chrome TLS impersonation (`curl\_cffi`).

\- \*\*Automated Chrome Flow:\*\* Launches `undetected-chromedriver`, injects Cookie-Editor JSON cookies via CDP before page load, opens the promo URL, clicks the \*\*Business\*\* tab automatically, and saves a full screenshot.

\- \*\*Upgraded Promo Script:\*\* Runs inside the live browser context with real browser headers (`oai-device-id`, `oai-language`), strict HTTP error checking, automatic query-param detection, and clean workspace naming.

\- \*\*Customizable Options:\*\* Configure \*\*Seats\*\*, \*\*Currency (`AUTO` or manual)\*\*, \*\*Interval (`month`/`year`)\*\*, \*\*Promo URL\*\*, and \*\*Wait Time\*\* directly from the GUI.

\- \*\*Auto-Save Outputs:\*\* Automatically saves screenshots in `screenshots/` and successful checkout links in `saved\_links.txt`.



\### Requirements

\- \*\*Windows\*\* (10 / 11) with \*\*Python 3.10 – 3.14\*\* (`tkinter` is included with standard Python on Windows).

\- \*\*Google Chrome\*\* installed and up to date.

\- \*\*Cookie-Editor\*\* browser extension (Chrome / Edge) to export cookies as JSON.



\### Installation

1\. Open PowerShell / Terminal inside the tool folder.

2\. Install all required packages:

&#x20;  ```bash

&#x20;  py -m pip install -U -r requirements.txt

&#x20;  ```

&#x20;  \*(If `py` is not recognized, use `python -m pip install -U -r requirements.txt`.)\*



\### How to Run

```bash

py access.py

```



\### Step-by-Step Usage



> \*\*How access works:\*\* The person must export the cookies from \*\*their own\*\* ChatGPT account and paste them into the tool. Those cookies are what grant the tool full access to that account — it authenticates as that account using them, so no password is needed.

1\. \*\*Export Cookies:\*\*

&#x20;  - Log in to `https://chatgpt.com` in your browser.

&#x20;  - Open the \*\*Cookie-Editor\*\* extension → click \*\*Export\*\* → choose \*\*JSON\*\*.

2\. \*\*Paste Cookies:\*\*

&#x20;  - Paste the copied JSON into field \*\*2. Cookies\*\* inside the tool.

&#x20;  - \*(You do not need to paste the `accessToken` manually — the tool fetches it automatically from `/api/auth/session`.)\*

3\. \*\*Adjust Settings (Optional):\*\*

&#x20;  - \*\*Promo URL:\*\* Default is `https://chatgpt.com/?promo\_campaign=team-1-month-free#pricing`.

&#x20;  - \*\*Wait (s):\*\* Seconds to wait after clicking the \*\*Business\*\* tab before taking the screenshot (default `4`).

&#x20;  - \*\*Seats:\*\* Minimum `2` (default `5`).

&#x20;  - \*\*Currency:\*\* Keep `AUTO` to match the account's country automatically, or pick a specific currency (e.g., `USD`, `EUR`, `TRY`).

&#x20;  - \*\*Interval:\*\* `month` or `year`.

4\. \*\*Run Full Flow:\*\*

&#x20;  - Click \*\*Run Full Flow: Verify + Business Tab + Screenshot + Promo Script\*\*.

&#x20;  - The tool will:

&#x20;    1. Verify `/api/auth/session` and auto-fill the `accessToken`.

&#x20;    2. Verify `/backend-api/me` and log account email \& country.

&#x20;    3. Open Chrome, inject all cookies, and load the pricing page.

&#x20;    4. Click the \*\*Business\*\* tab and save a screenshot in `screenshots/`.

&#x20;    5. Run the promo script and return the checkout link directly inside the UI.

5\. \*\*Use the Output:\*\*

&#x20;  - Click \*\*Open Checkout Link\*\* to open the link directly in your default browser, or \*\*Copy Link\*\* to copy it.

&#x20;  - Click \*\*Open Last Screenshot\*\* to verify the Business pricing page visually.



\### Manual Buttons Reference

| Button | Function |

|---|---|

| \*\*Decode JWT\*\* | Decodes the pasted `accessToken` locally without internet. |

| \*\*Check Cookies (`/session`)\*\* | Tests cookies and auto-fills the refreshed `accessToken`. |

| \*\*Account Info (`/me`)\*\* | Fetches email, user ID, and region from `/backend-api/me`. |

| \*\*Last 10 Chats\*\* | Fetches the latest 10 conversations from `/backend-api/conversations`. |

| \*\*Screenshots Folder\*\* | Opens the `screenshots/` directory. |

| \*\*Saved Links File\*\* | Opens `saved\_links.txt` containing all extracted links with timestamps. |



\### Troubleshooting

| Issue / Message | Cause \& Fix |

|---|---|

| \*\*Offer not available (`not\_eligible`)\*\* | The account or region is not eligible for the `team-1-month-free` campaign. |

| \*\*Billing country mismatch\*\* | Change \*\*Currency\*\* from `AUTO` to the currency matching the account's country. |

| \*\*HTTP 401 / No accessToken\*\* | Cookies are expired or logged out. Re-export fresh cookies from `chatgpt.com`. |

| \*\*HTTP 403\*\* | Cloudflare blocked the request. Make sure `curl\_cffi` is installed (`py -m pip install -U curl\_cffi`). |

| \*\*HTTP 429\*\* | Rate limited. Wait a few minutes or change IP before retrying. |

| \*\*Manual Approval Required\*\* | Session was created, but OpenAI flagged `requires\_manual\_approval: true`. |



\### Important Notes

\- Running the promo script again on the same account \*\*immediately invalidates the previous checkout link\*\*. Always use the most recent link.

\- Keep your exported cookies (`\_\_Secure-next-auth.session-token`) and `accessToken` strictly private — they grant full access to the account.



\---



\## الدليل بالعربية



أداة سطح مكتب بواجهة رسومية مبنية بـ Python (`tkinter`) لفحص جلسات وتوكنات ChatGPT، حقن الكوكيز في متصفح Chrome عبر CDP، التبديل تلقائياً إلى تبويب \*\*Business\*\*، التقاط لقطة شاشة للتحقق، وتنفيذ سكربت استخراج رابط العرض تلقائياً.



\### المميزات

\- \*\*واجهة ثنائية اللغة:\*\* تعمل بالإنجليزية افتراضياً مع زر تبديل فوري إلى العربية (`العربية` / `English`).

\- \*\*فك تشفير JWT محلياً:\*\* عرض بيانات الـ `accessToken` (الإيميل، المعرّف، الخطة، تاريخ الانتهاء، الصلاحيات) بدون إنترنت.

\- \*\*فحص الجلسة والحساب:\*\* التحقق المباشر من `/api/auth/session` و `/backend-api/me` و `/backend-api/conversations` باستخدام `curl\_cffi` لتجاوز حظر Cloudflare.

\- \*\*أتمتة كاملة عبر Chrome:\*\* فتح `undetected-chromedriver`، حقن كوكيز Cookie-Editor قبل التحميل، فتح رابط العرض، الضغط تلقائياً على تبويب \*\*Business\*\*، وحفظ لقطة شاشة في مجلد `screenshots/`.

\- \*\*سكربت كونسول محسّن:\*\* يضيف ترويسات المتصفح الحقيقية (`oai-device-id` و `oai-language`)، يفحص أخطاء السيرفر بدقة (يميز بين عدم الأهلية وبين أخطاء `429` و `403`)، ويحفظ الروابط الناجحة تلقائياً في `saved\_links.txt`.

\- \*\*تحكم كامل من الواجهة:\*\* تعديل \*\*عدد المقاعد (Seats)\*\*، \*\*العملة (`AUTO` أو يدوي)\*\*، \*\*الفترة (`month`/`year`)\*\*، \*\*رابط العرض\*\*، و\*\*مدة الانتظار\*\*.



\### المتطلبات

\- نظام \*\*Windows\*\* (10 / 11) مع \*\*Python 3.10 – 3.14\*\*.

\- متصفح \*\*Google Chrome\*\* مثبّت ومحدّث.

\- إضافة \*\*Cookie-Editor\*\* على المتصفح لتصدير الكوكيز بصيغة JSON.



\### التثبيت والتشغيل

1\. افتح PowerShell أو CMD داخل مجلد الأداة ونفّذ أمر تثبيت المكتبات:

&#x20;  ```bash

&#x20;  py -m pip install -U -r requirements.txt

&#x20;  ```

2\. شغّل الأداة:

&#x20;  ```bash

&#x20;  py access.py

&#x20;  ```



\### خطوات الاستخدام بالتفصيل



> \*\*كيف يحصل الوصول:\*\* يجب على الشخص تصدير الكوكيز من حساب ChatGPT \*\*الخاص به\*\* ولصقها في الأداة. هذه الكوكيز هي التي تمنح الأداة وصولاً كاملاً إلى ذلك الحساب — فتُسجّل الدخول بالحساب عبرها بدون الحاجة إلى كلمة المرور.

1\. \*\*تصدير الكوكيز:\*\*

&#x20;  - افتح `https://chatgpt.com` وتأكد أنك مسجل الدخول.

&#x20;  - اضغط على إضافة \*\*Cookie-Editor\*\* ← اختر \*\*Export\*\* ← اختر \*\*JSON\*\*.

2\. \*\*لصق الكوكيز في الأداة:\*\*

&#x20;  - الصق النص في المربع رقم \*\*2 (Cookies)\*\*.

&#x20;  - \*(لا حاجة للصق الـ `accessToken` يدوياً؛ الأداة تجلبه وتعبّئه تلقائياً من `/api/auth/session`.)\*

3\. \*\*ضبط الإعدادات (اختياري):\*\*

&#x20;  - \*\*رابط العرض (Promo URL):\*\* الافتراضي هو `https://chatgpt.com/?promo\_campaign=team-1-month-free#pricing`.

&#x20;  - \*\*الانتظار (Wait):\*\* عدد الثواني بعد الضغط على زر Business قبل التصوير (الافتراضي `4`).

&#x20;  - \*\*المقاعد (Seats):\*\* الحد الأدنى `2` (الافتراضي `5`).

&#x20;  - \*\*العملة (Currency):\*\* اتركها `AUTO` لتحديد العملة تلقائياً حسب دولة الحساب، أو اختر عملة محددة يدوياً.

&#x20;  - \*\*الفترة (Interval):\*\* شهري (`month`) أو سنوي (`year`).

4\. \*\*التشغيل التلقائي:\*\*

&#x20;  - اضغط على الزر الأخضر \*\*تشغيل الكل (Run Full Flow)\*\*.

&#x20;  - ستقوم الأداة بالتحقق من الجلسة والحساب، ثم فتح Chrome وحقن الكوكيز، والضغط على \*\*Business\*\*، والتقاط لقطة شاشة، وتنفيذ السكربت في الكونسول.

5\. \*\*النتيجة:\*\*

&#x20;  - إذا نجح العرض: يظهر الرابط مباشرة داخل الأداة مع زر \*\*دخول للرابط مباشرة\*\* وزر \*\*نسخ الرابط\*\* ويُحفظ تلقائياً في `saved\_links.txt`.

&#x20;  - إذا لم يكن الحساب مؤهلاً: تظهر رسالة واضحة \*\*هذا العرض غير متاح للحساب\*\*.

&#x20;  - إذا حدث خطأ من السيرفر أو الشبكة: تظهر رسالة \*\*ERROR\*\* مع السبب والتفاصيل في السجل.



\### ملاحظات مهمة

\- تنفيذ السكربت مرة أخرى على نفس الحساب \*\*يلغي رابط الدفع السابق فوراً\*\*؛ استخدم دائماً آخر رابط يتم استخراجه.

\- لا تشارك ملف الكوكيز أو الـ `accessToken` في أي مكان عام لأنها تمنح وصولاً مباشراً للحساب.



\---



\*\*Author:\*\* `zasnit` | \*\*Telegram:\*\* \[t.me/zasnit](https://t.me/zasnit)

