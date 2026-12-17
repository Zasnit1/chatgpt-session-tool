import base64
import json
import os
import re
import sys
import threading
import time
import tkinter as tk
import types
import webbrowser
from datetime import datetime, timezone
from tkinter import scrolledtext, ttk

try:
    from curl_cffi import requests as http_client
    USE_CFFI = True
    CLIENT_TYPE = "curl_cffi (Chrome)"
except ImportError:
    import requests as http_client
    USE_CFFI = False
    CLIENT_TYPE = "requests"

# Fix missing distutils.version.LooseVersion on Python 3.12+ / 3.14
try:
    import distutils.version  # noqa: F401
except Exception:
    class LooseVersion:
        def __init__(self, vstring=None):
            self.vstring = str(vstring) if vstring is not None else ""
            self.version = [
                int(x) if x.isdigit() else x
                for x in re.findall(r"\d+|[a-zA-Z]+", self.vstring)
            ]

        def __str__(self):
            return self.vstring

        def _key(self):
            return [(0, x) if isinstance(x, int) else (1, x) for x in self.version]

        def __eq__(self, o):
            o = o if isinstance(o, LooseVersion) else LooseVersion(o)
            return self._key() == o._key()

        def __lt__(self, o):
            o = o if isinstance(o, LooseVersion) else LooseVersion(o)
            return self._key() < o._key()

        def __le__(self, o):
            return self == o or self < o

        def __gt__(self, o):
            return not self <= o

        def __ge__(self, o):
            return not self < o

    _distutils = types.ModuleType("distutils")
    _distutils_version = types.ModuleType("distutils.version")
    _distutils_version.LooseVersion = LooseVersion
    _distutils.version = _distutils_version
    sys.modules["distutils"] = _distutils
    sys.modules["distutils.version"] = _distutils_version

UC_IMPORT_ERROR = ""
try:
    import undetected_chromedriver as uc
    from selenium.webdriver.common.by import By
    HAS_UC = True
except Exception as e:
    HAS_UC = False
    UC_IMPORT_ERROR = f"{type(e).__name__}: {e}"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PROMO_URL = "https://chatgpt.com/?promo_campaign=team-1-month-free#pricing"
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
LINKS_FILE = os.path.join(BASE_DIR, "saved_links.txt")
TELEGRAM_URL = "https://t.me/zasnit"

CURRENCIES = [
    "AUTO", "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "TRY", "AED", "SAR",
    "ILS", "INR", "BRL", "MXN", "KRW", "SGD", "CHF", "PLN", "SEK", "NOK",
]

TRANSLATIONS = {
    "en": {
        "window_title": "ChatGPT Promo & Session Tool | Author: zasnit",
        "lang_btn": "العربية",
        "token_label": "1. Access Token (auto-filled from /session or paste manually):",
        "cookie_label": "2. Cookies (paste Cookie-Editor JSON or Header String):",
        "url_label": "Promo URL:",
        "wait_label": "Wait (s):",
        "seats_label": "Seats:",
        "currency_label": "Currency:",
        "interval_label": "Interval:",
        "btn_run_all": "Run Full Flow: Verify + Business Tab + Screenshot + Promo Script",
        "btn_open_img": "Open Last Screenshot",
        "btn_open_folder": "Screenshots Folder",
        "btn_open_links": "Saved Links File",
        "btn_decode": "Decode JWT",
        "btn_session": "Check Cookies (/session)",
        "btn_me": "Account Info (/me)",
        "btn_conv": "Last 10 Chats",
        "btn_clear": "Clear Log",
        "result_frame": " Promo Script Result & Direct Checkout Link ",
        "banner_idle": "Waiting to run...",
        "banner_running": "Running verification, Business tab, screenshot & promo script...",
        "btn_open_link": "Open Checkout Link",
        "btn_copy_link": "Copy Link",
        "status_ready": "Ready - Paste Cookies JSON and click Run Full Flow.",
        "status_cleared": "Log cleared.",
        "status_copied": "Checkout link copied to clipboard.",
        "err_no_token": "Please paste an accessToken first.",
        "err_no_cookies": "Please paste Cookies JSON first.",
        "err_bad_cookies": "Invalid cookies format:",
        "err_already_running": "A task is already running. Please wait...",
        "err_no_uc": "Failed to import undetected_chromedriver:",
        "err_uc_status": "Browser import error - check log.",
        "running_api": "Requesting {ep}...",
        "api_done": "Request finished - HTTP {code}",
        "api_fail": "Connection failed.",
        "jwt_ok": "JWT decoded successfully.",
        "step1_status": "Step 1/5: Checking session & account...",
        "step3_status": "Step 3/5: Launching Chrome & injecting cookies...",
        "step3_load": "Loading pricing page in Chrome...",
        "step4_status": "Step 4/5: Clicking Business tab & capturing screenshot...",
        "step5_status": "Step 5/5: Running promo script in browser console...",
        "link_ready_banner": "SUCCESS ({email}) - Checkout link ready (click button to open):",
        "link_ready_manual": "SUCCESS ({email}) [Warning: Manual Approval Required] - Link ready:",
        "link_ready_status": "Done! Checkout link extracted and saved.",
        "not_eligible_banner": "This offer is not available for this account ({email})",
        "not_eligible_status": "Offer not available for this account.",
        "error_status": "ERROR - check log for details.",
    },
    "ar": {
        "window_title": "أداة فحص ChatGPT واستخراج رابط العرض | Author: zasnit",
        "lang_btn": "English",
        "token_label": "1. الـ accessToken (يُعبّأ تلقائياً عند فحص الكوكيز أو الصقه يدوياً):",
        "cookie_label": "2. الصق الكوكيز هنا (ملف JSON من Cookie-Editor كما هو أو Header String):",
        "url_label": "رابط العرض:",
        "wait_label": "الانتظار (ث):",
        "seats_label": "المقاعد:",
        "currency_label": "العملة:",
        "interval_label": "الفترة:",
        "btn_run_all": "تشغيل الكل: فحص + ضغط Business + تصوير + تنفيذ الكونسول",
        "btn_open_img": "فتح آخر سكرين شوت",
        "btn_open_folder": "مجلد الصور",
        "btn_open_links": "ملف الروابط المحفوظة",
        "btn_decode": "فك التوكن (JWT)",
        "btn_session": "فحص الكوكيز (/session)",
        "btn_me": "بيانات الحساب (/me)",
        "btn_conv": "آخر 10 محادثات",
        "btn_clear": "مسح السجل",
        "result_frame": " نتيجة سكربت العرض ورابط الدفع المباشر ",
        "banner_idle": "بانتظار التشغيل...",
        "banner_running": "جاري التحقق + الضغط على Business + التصوير وتنفيذ سكربت الكونسول...",
        "btn_open_link": "دخول للرابط مباشرة",
        "btn_copy_link": "نسخ الرابط",
        "status_ready": "جاهز - الصق كوكيز الـ JSON واضغط التشغيل الكامل.",
        "status_cleared": "تم مسح السجل.",
        "status_copied": "تم نسخ رابط الدفع إلى الحافظة.",
        "err_no_token": "الرجاء لصق الـ accessToken أولاً.",
        "err_no_cookies": "الرجاء لصق كوكيز الـ JSON أولاً.",
        "err_bad_cookies": "خطأ في صيغة الكوكيز:",
        "err_already_running": "هناك عملية قيد التشغيل حالياً، انتظر انتهاءها...",
        "err_no_uc": "فشل استيراد undetected_chromedriver:",
        "err_uc_status": "فشل استيراد المتصفح - راجع التفاصيل في السجل.",
        "running_api": "جاري الاتصال بـ {ep}...",
        "api_done": "انتهى الطلب - HTTP {code}",
        "api_fail": "فشل الاتصال.",
        "jwt_ok": "تم فك التوكن بنجاح.",
        "step1_status": "الخطوة 1/5: جاري فحص الجلسة والحساب...",
        "step3_status": "الخطوة 3/5: جاري فتح Chrome وحقن الكوكيز...",
        "step3_load": "جاري تحميل صفحة الأسعار في Chrome...",
        "step4_status": "الخطوة 4/5: جاري الضغط على زر Business والتقاط السكرين شوت...",
        "step5_status": "الخطوة 5/5: جاري تنفيذ سكربت العرض في كونسول المتصفح...",
        "link_ready_banner": "تم استخراج الرابط بنجاح ({email}) - اضغط الزر للدخول المباشر:",
        "link_ready_manual": "تم استخراج الرابط ({email}) [تنبيه: يتطلب مراجعة يدوية]:",
        "link_ready_status": "تم بنجاح! رابط الدفع جاهز ومُحفظ.",
        "not_eligible_banner": "هذا العرض غير متاح للحساب ({email})",
        "not_eligible_status": "هذا العرض غير متاح للحساب.",
        "error_status": "ERROR - راجع السجل للتفاصيل.",
    },
}

# Upgraded & fixed Console Promo Injector JS (all 5 improvements applied)
PROMO_INJECTOR_JS = r"""
const INPUT_CFG = arguments[0] || {};
const done = arguments[arguments.length - 1];

(async () => {
  const CONFIG = {
    seats: Math.max(2, Number(INPUT_CFG.seats) || 5),
    interval: INPUT_CFG.interval === 'year' ? 'year' : 'month',
    promo: INPUT_CFG.promo || 'team-1-month-free',
    currency: (INPUT_CFG.currency && INPUT_CFG.currency !== 'AUTO')
      ? String(INPUT_CFG.currency).toUpperCase().trim()
      : null,
    uiMode: 'hosted'
  };

  const FX = {
    US: 'USD', JP: 'JPY', GB: 'GBP', CA: 'CAD', AU: 'AUD', NZ: 'NZD', CH: 'CHF',
    SE: 'SEK', NO: 'NOK', DK: 'DKK', PL: 'PLN', CZ: 'CZK', HU: 'HUF', TR: 'TRY',
    IL: 'ILS', AE: 'AED', SA: 'SAR', ZA: 'ZAR', IN: 'INR', KR: 'KRW', SG: 'SGD',
    HK: 'HKD', TW: 'TWD', TH: 'THB', MY: 'MYR', ID: 'IDR', PH: 'PHP', VN: 'VND',
    BR: 'BRL', MX: 'MXN', AR: 'ARS', CL: 'CLP', CO: 'COP', CN: 'CNY',
    DE: 'EUR', FR: 'EUR', ES: 'EUR', IT: 'EUR', NL: 'EUR', IE: 'EUR', PT: 'EUR',
    AT: 'EUR', BE: 'EUR', FI: 'EUR', GR: 'EUR', LU: 'EUR', SK: 'EUR', SI: 'EUR',
    EE: 'EUR', LV: 'EUR', LT: 'EUR', MT: 'EUR', CY: 'EUR', HR: 'EUR'
  };

  const logs = [];
  const log = function () {
    const msg = '[biz-promo] ' + [].slice.call(arguments).map(x =>
      typeof x === 'object' ? JSON.stringify(x) : String(x)
    ).join(' ');
    logs.push(msg);
    console.log(msg);
  };
  const bad = function (m, x) {
    const msg = '[biz-promo] ERROR: ' + m + (x ? ' ' + (typeof x === 'object' ? JSON.stringify(x) : String(x)) : '');
    logs.push(msg);
    console.error(msg);
  };

  const safeJson = async function (resp) {
    const txt = await resp.text();
    try { return JSON.parse(txt); }
    catch (e) { return { _nonJson: txt.slice(0, 300), _status: resp.status }; }
  };

  const getCookie = function (name) {
    const m = document.cookie.match(new RegExp('(?:^|;\\s*)' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '=([^;]+)'));
    return m ? decodeURIComponent(m[1]) : '';
  };

  const sanitizeWorkspaceName = function (rawName) {
    const cleaned = String(rawName || '')
      .replace(/[^\p{L}\p{N}\s._-]/gu, '')
      .replace(/\s+/g, ' ')
      .trim()
      .slice(0, 24)
      .trim();
    return (cleaned || 'My') + ' workspace';
  };

  const pickLink = function (d) {
    const raw = d.url || d.stripe_hosted_url || d.checkout_url || d.hosted_checkout_url || '';
    let link = String(raw || '');
    if (!link && d.checkout_session_id) {
      const id = String(d.checkout_session_id);
      link = /^cs_/.test(id)
        ? 'https://pay.openai.com/c/pay/' + id
        : location.origin + '/checkout/openai_llc/' + id;
    }
    if (link && link.charAt(0) === '/') link = location.origin + link;
    return link;
  };

  try {
    // 1) Auth check (strict HTTP check)
    const sessRes = await fetch('/api/auth/session', { credentials: 'include' });
    const sess = await safeJson(sessRes);
    if (!sessRes.ok || !sess || !sess.accessToken) {
      const errMsg = 'ERROR: Session failed (HTTP ' + sessRes.status + ') - Not logged in.';
      bad(errMsg, sess);
      done({
        ok: false,
        status: 'error',
        httpStatus: sessRes.status,
        message: errMsg,
        raw: sess,
        logs: logs
      });
      return;
    }

    // Add real browser headers: oai-device-id + oai-language
    const deviceId = getCookie('oai-did');
    const H = {
      Authorization: 'Bearer ' + sess.accessToken,
      'ChatGPT-Account-Id': (sess.account && sess.account.id) || '',
      'oai-language': navigator.language || 'en-US'
    };
    if (deviceId) H['oai-device-id'] = deviceId;

    const api = function (p, opt) {
      opt = opt || {};
      return fetch(p, {
        credentials: 'include',
        method: opt.method || 'GET',
        headers: Object.assign({}, H, opt.headers || {}),
        body: opt.body
      });
    };

    // 2) Account info (strict HTTP check - do NOT silently fallback on failure)
    const meRes = await api('/backend-api/me');
    const me = await safeJson(meRes);
    if (!meRes.ok) {
      const errMsg = 'ERROR: Failed to fetch /backend-api/me (HTTP ' + meRes.status + ')';
      bad(errMsg, me);
      done({
        ok: false,
        status: 'error',
        httpStatus: meRes.status,
        message: errMsg,
        raw: me,
        logs: logs
      });
      return;
    }

    const whoRaw = String(me.name || (me.email || '').split('@')[0] || 'My').trim();
    const workspaceName = sanitizeWorkspaceName(whoRaw);
    const country = String(me.country || 'US').toUpperCase();
    const currency = CONFIG.currency || FX[country] || 'USD';

    // 3) Preflight coupon check (auto-detect query param + strict HTTP check + fallback)
    const initialFromQuery = new URLSearchParams(location.search).get('promo_campaign') === CONFIG.promo;
    let usedFromQuery = initialFromQuery;

    const checkCoupon = async (flag) => {
      const url = '/backend-api/promo_campaign/check_coupon?coupon=' +
        encodeURIComponent(CONFIG.promo) + '&is_coupon_from_query_param=' + String(flag);
      const r = await api(url);
      const j = await safeJson(r);
      return { res: r, data: j };
    };

    let ccAttempt = await checkCoupon(initialFromQuery);
    if (!ccAttempt.res.ok) {
      const errMsg = 'ERROR: Coupon check failed (HTTP ' + ccAttempt.res.status + ')';
      bad(errMsg, ccAttempt.data);
      done({
        ok: false,
        status: 'error',
        httpStatus: ccAttempt.res.status,
        message: errMsg,
        raw: ccAttempt.data,
        logs: logs
      });
      return;
    }

    if (ccAttempt.data.state !== 'eligible') {
      log('check_coupon(fromQuery=' + initialFromQuery + ') returned state=' + ccAttempt.data.state + ', retrying with ' + (!initialFromQuery));
      const retryAttempt = await checkCoupon(!initialFromQuery);
      if (retryAttempt.res.ok && retryAttempt.data.state === 'eligible') {
        ccAttempt = retryAttempt;
        usedFromQuery = !initialFromQuery;
      }
    }

    const cc = ccAttempt.data;
    if (cc.state !== 'eligible') {
      bad('Account is not eligible for promo. State: ' + cc.state, cc);
      done({
        ok: false,
        status: 'not_eligible',
        couponState: cc.state || 'ineligible',
        message: 'Account not eligible (state: ' + (cc.state || 'unknown') + ')',
        raw: cc,
        logs: logs
      });
      return;
    }

    log(
      'account=' + workspaceName +
      ' country=' + country + '/' + currency +
      ' deviceId=' + (deviceId ? 'ok' : 'none') +
      ' fromQuery=' + usedFromQuery +
      ' coupon=eligible'
    );

    // 4) Create checkout session
    const body = {
      entry_point: 'pricing_page',
      plan_name: 'chatgptteamplan',
      team_plan_data: {
        workspace_name: workspaceName,
        price_interval: CONFIG.interval,
        seat_quantity: CONFIG.seats
      },
      promo_campaign: {
        promo_campaign_id: CONFIG.promo,
        is_coupon_from_query_param: usedFromQuery
      },
      billing_details: { country: country, currency: currency },
      checkout_ui_mode: CONFIG.uiMode === 'hosted' ? 'hosted' : 'custom',
      checkout_source: 'chatgpt_web_merged',
      cancel_url: location.origin + '/?cta_tab=business&highlight_plan=team#pricing',
      purchase_attempt_id: crypto.randomUUID()
    };

    const res = await api('/backend-api/payments/checkout', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(body)
    });
    const d = await safeJson(res);

    if (!res.ok) {
      const msg = JSON.stringify(d.detail || d.error || d || '');
      let errText = 'ERROR: Checkout failed (HTTP ' + res.status + ') - ' + msg.slice(0, 300);
      if (msg.indexOf('Billing country') >= 0) {
        errText = 'ERROR: Billing country mismatch (country=' + country + ', currency=' + currency + ') - Change Currency in UI.';
      } else if (msg.indexOf('minimum of 2 seats') >= 0) {
        errText = 'ERROR: At least 2 seats required.';
      }
      bad(errText);
      done({
        ok: false,
        status: 'error',
        httpStatus: res.status,
        message: errText,
        raw: d,
        logs: logs
      });
      return;
    }

    const link = pickLink(d);
    const promoOk = !!d.promo_campaign;
    const manualApproval = !!d.requires_manual_approval;
    const summary = {
      session: d.checkout_session_id,
      mode: d.checkout_ui_mode || body.checkout_ui_mode,
      promo: promoOk ? (d.promo_campaign.promo_campaign_id || 'applied') : 'NOT APPLIED',
      seats: CONFIG.seats,
      interval: CONFIG.interval,
      billing: country + '/' + currency,
      workspace: workspaceName,
      manual_approval: manualApproval,
      link_chars: link.length
    };
    console.table([summary]);
    log('LINK: ' + link);

    if (!promoOk) {
      bad('Server dropped the promo (promo_campaign is null). Account/region not eligible.');
      done({
        ok: false,
        status: 'not_eligible',
        message: 'Server dropped promo (promo_campaign is null)',
        summary: summary,
        raw: d,
        logs: logs
      });
      return;
    }

    if (!link) {
      bad('No checkout link returned from server.', d);
      done({
        ok: false,
        status: 'error',
        message: 'ERROR: Session created but server returned no checkout link.',
        summary: summary,
        raw: d,
        logs: logs
      });
      return;
    }

    if (manualApproval) {
      log('WARNING: requires_manual_approval = true');
    }
    log('OK. Total due today should be 0. First month free.');

    done({
      ok: true,
      status: 'ok',
      message: 'Checkout session created successfully (Total due today = $0)',
      link: link,
      manualApproval: manualApproval,
      summary: summary,
      logs: logs
    });
  } catch (e) {
    const errMsg = 'ERROR: Script exception: ' + ((e && e.message) || String(e));
    bad(errMsg);
    done({
      ok: false,
      status: 'error',
      message: errMsg,
      logs: logs
    });
  }
})();
"""


def clean_token(raw: str) -> str:
    token = raw.strip().strip('"').strip("'")
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    return token


def parse_cookies_list(raw: str) -> list[dict]:
    """Parse cookies from Cookie-Editor JSON array, dict, or Header String."""
    raw = raw.strip()
    if not raw:
        return []

    if raw.startswith("["):
        data = json.loads(raw)
        return [
            item
            for item in data
            if isinstance(item, dict) and "name" in item and "value" in item
        ]

    if raw.startswith("{"):
        data = json.loads(raw)
        return [
            {
                "name": str(k),
                "value": str(v),
                "domain": ".chatgpt.com",
                "path": "/",
                "secure": True,
            }
            for k, v in data.items()
        ]

    result = []
    for part in raw.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            result.append(
                {
                    "name": k.strip(),
                    "value": v.strip(),
                    "domain": ".chatgpt.com",
                    "path": "/",
                    "secure": True,
                }
            )
    return result


def cookies_list_to_dict(cookies_list: list[dict]) -> dict:
    return {c["name"]: c["value"] for c in cookies_list}


def decode_jwt_payload(token: str) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format (expected 3 dot-separated parts).")
    payload_b64 = parts[1] + "=" * (-len(parts[1]) % 4)
    return json.loads(base64.urlsafe_b64decode(payload_b64).decode("utf-8"))


def to_cdp_cookie(item: dict) -> dict:
    """Convert cookie dict into Chrome DevTools Protocol Network.setCookie payload."""
    name = str(item["name"])
    value = str(item["value"])
    path = item.get("path") or "/"
    secure = bool(item.get("secure", True))
    http_only = bool(item.get("httpOnly", False))
    host_only = bool(item.get("hostOnly", False))
    domain = item.get("domain") or "chatgpt.com"

    cdp = {
        "name": name,
        "value": value,
        "path": path,
        "secure": secure,
        "httpOnly": http_only,
    }

    if name.startswith("__Host-") or host_only:
        clean_domain = domain.lstrip(".")
        cdp["url"] = f"https://{clean_domain}/"
    else:
        cdp["domain"] = domain

    exp = item.get("expirationDate")
    if exp and not item.get("session", False):
        cdp["expires"] = float(exp)

    same_site_map = {
        "strict": "Strict",
        "lax": "Lax",
        "no_restriction": "None",
        "none": "None",
    }
    raw_ss = str(item.get("sameSite") or "").lower()
    if raw_ss in same_site_map:
        ss_val = same_site_map[raw_ss]
        if not (ss_val == "None" and not secure):
            cdp["sameSite"] = ss_val

    return cdp


def safe_filename(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", text).strip("_") or "account"


def save_checkout_link(email: str, link: str, summary: dict | None = None):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    billing = (summary or {}).get("billing", "")
    seats = (summary or {}).get("seats", "")
    interval = (summary or {}).get("interval", "")
    manual = (summary or {}).get("manual_approval", False)
    line = (
        f"[{ts}] {email} | {billing} | seats={seats} | interval={interval} | manual_approval={manual}\n"
        f"{link}\n"
        + ("-" * 85)
        + "\n"
    )
    with open(LINKS_FILE, "a", encoding="utf-8") as f:
        f.write(line)


def click_business_tab(driver, timeout: int = 20) -> tuple[bool, str]:
    """Locate the Business radio button inside Plan type radiogroup and click it."""
    xpaths = [
        "//div[@role='radiogroup' and @aria-label='Plan type']//button[@role='radio' and normalize-space(.)='Business']",
        "//button[@role='radio' and normalize-space(.)='Business']",
        "//div[@role='radiogroup']//button[contains(translate(normalize-space(.), 'BUSINESS', 'business'), 'business')]",
        "//button[@role='radio' and contains(normalize-space(.), 'الأعمال')]",
    ]

    end_time = time.time() + timeout
    btn = None
    while time.time() < end_time:
        for xp in xpaths:
            try:
                elements = driver.find_elements(By.XPATH, xp)
                for el in elements:
                    if el.is_displayed():
                        btn = el
                        break
                if btn is not None:
                    break
            except Exception:
                pass
        if btn is not None:
            break
        time.sleep(0.4)

    if btn is None:
        return False, "Business tab button not found within timeout."

    if btn.get_attribute("aria-checked") == "true" or btn.get_attribute("data-state") == "on":
        return True, "Business tab is already selected."

    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        time.sleep(0.3)
        btn.click()
        time.sleep(0.8)
    except Exception:
        pass

    try:
        if btn.get_attribute("aria-checked") != "true" and btn.get_attribute("data-state") != "on":
            driver.execute_script(
                """
                const el = arguments[0];
                el.focus();
                el.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}));
                el.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                el.click();
                el.dispatchEvent(new MouseEvent('mouseup', {bubbles: true}));
                el.dispatchEvent(new PointerEvent('pointerup', {bubbles: true}));
                """,
                btn,
            )
            time.sleep(0.8)
    except Exception:
        pass

    checked = btn.get_attribute("aria-checked")
    state = btn.get_attribute("data-state")
    return True, f"Clicked Business tab (aria-checked={checked}, data-state={state})."


class TokenTesterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.lang = "en"  # Default language: English
        self.is_running = False
        self.last_screenshot_path = None
        self.last_checkout_link = None
        self.last_banner_state = ("idle", "")

        self.root.geometry("980x860")
        self.root.configure(bg="#1e1e2e")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=6)
        style.configure(
            "Accent.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=7,
            background="#a6e3a1",
            foreground="#11111b",
        )
        style.configure(
            "Link.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=6,
            background="#89b4fa",
            foreground="#11111b",
        )
        style.configure(
            "Lang.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 4),
            background="#313244",
            foreground="#cdd6f4",
        )

        # ================= Top Branding Header =================
        header_bar = tk.Frame(root, bg="#181825", pady=8, padx=15)
        header_bar.pack(fill="x")

        brand_left = tk.Frame(header_bar, bg="#181825")
        brand_left.pack(side="left")

        tk.Label(
            brand_left,
            text="Author: zasnit",
            bg="#181825",
            fg="#cdd6f4",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        tk.Label(
            brand_left,
            text="   |   ",
            bg="#181825",
            fg="#585b70",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        tg_link = tk.Label(
            brand_left,
            text="t.me/zasnit",
            bg="#181825",
            fg="#89b4fa",
            font=("Segoe UI", 11, "bold underline"),
            cursor="hand2",
        )
        tg_link.pack(side="left")
        tg_link.bind("<Button-1>", lambda _e: webbrowser.open(TELEGRAM_URL))

        self.btn_lang = ttk.Button(
            header_bar,
            text="العربية",
            style="Lang.TButton",
            command=self.toggle_language,
        )
        self.btn_lang.pack(side="right")

        # ================= Input Fields =================
        self.lbl_token = tk.Label(
            root, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_token.pack(fill="x", padx=15, pady=(10, 0))

        self.token_input = scrolledtext.ScrolledText(
            root,
            height=3,
            bg="#181825",
            fg="#a6e3a1",
            insertbackground="white",
            font=("Consolas", 9),
            wrap="word",
        )
        self.token_input.pack(fill="x", padx=15, pady=(2, 6))

        self.lbl_cookie = tk.Label(
            root, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_cookie.pack(fill="x", padx=15)

        self.cookie_input = scrolledtext.ScrolledText(
            root,
            height=5,
            bg="#181825",
            fg="#89b4fa",
            insertbackground="white",
            font=("Consolas", 9),
            wrap="word",
        )
        self.cookie_input.pack(fill="x", padx=15, pady=(2, 8))

        # ================= URL & Config Row =================
        cfg_frame = tk.Frame(root, bg="#1e1e2e")
        cfg_frame.pack(fill="x", padx=15, pady=(0, 8))

        self.lbl_url = tk.Label(
            cfg_frame, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_url.pack(side="left", padx=(0, 5))

        self.url_var = tk.StringVar(value=DEFAULT_PROMO_URL)
        tk.Entry(
            cfg_frame,
            textvariable=self.url_var,
            bg="#181825",
            fg="#cdd6f4",
            insertbackground="white",
            font=("Consolas", 9),
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.lbl_wait = tk.Label(
            cfg_frame, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_wait.pack(side="left", padx=(0, 4))

        self.wait_var = tk.StringVar(value="4")
        tk.Entry(
            cfg_frame,
            textvariable=self.wait_var,
            width=4,
            bg="#181825",
            fg="#f9e2af",
            insertbackground="white",
            font=("Consolas", 9),
            justify="center",
        ).pack(side="left", padx=(0, 10))

        self.lbl_seats = tk.Label(
            cfg_frame, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_seats.pack(side="left", padx=(0, 4))

        self.seats_var = tk.StringVar(value="5")
        tk.Entry(
            cfg_frame,
            textvariable=self.seats_var,
            width=4,
            bg="#181825",
            fg="#a6e3a1",
            insertbackground="white",
            font=("Consolas", 9),
            justify="center",
        ).pack(side="left", padx=(0, 10))

        self.lbl_currency = tk.Label(
            cfg_frame, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_currency.pack(side="left", padx=(0, 4))

        self.currency_var = tk.StringVar(value="AUTO")
        ttk.Combobox(
            cfg_frame,
            textvariable=self.currency_var,
            values=CURRENCIES,
            width=6,
            font=("Consolas", 9),
        ).pack(side="left", padx=(0, 10))

        self.lbl_interval = tk.Label(
            cfg_frame, bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 9)
        )
        self.lbl_interval.pack(side="left", padx=(0, 4))

        self.interval_var = tk.StringVar(value="month")
        ttk.Combobox(
            cfg_frame,
            textvariable=self.interval_var,
            values=["month", "year"],
            width=6,
            state="readonly",
            font=("Consolas", 9),
        ).pack(side="left")

        # ================= Primary Action Buttons =================
        auto_frame = tk.Frame(root, bg="#1e1e2e")
        auto_frame.pack(fill="x", padx=15, pady=(2, 6))

        self.btn_run_all = ttk.Button(
            auto_frame,
            style="Accent.TButton",
            command=self.run_full_flow,
        )
        self.btn_run_all.pack(side="left", padx=(0, 6))

        self.btn_open_img = ttk.Button(
            auto_frame,
            command=self.open_last_screenshot,
            state="disabled",
        )
        self.btn_open_img.pack(side="left", padx=(0, 6))

        self.btn_open_links = ttk.Button(
            auto_frame,
            command=self.open_links_file,
        )
        self.btn_open_links.pack(side="right", padx=(6, 0))

        self.btn_open_folder = ttk.Button(
            auto_frame,
            command=self.open_screenshots_folder,
        )
        self.btn_open_folder.pack(side="right", padx=(6, 0))

        # ================= Manual Check Buttons =================
        btn_frame = tk.Frame(root, bg="#1e1e2e")
        btn_frame.pack(fill="x", padx=15, pady=4)

        self.btn_decode = ttk.Button(btn_frame, command=self.run_decode)
        self.btn_decode.pack(side="left", padx=(0, 6))

        self.btn_session = ttk.Button(
            btn_frame, command=lambda: self.run_api("session")
        )
        self.btn_session.pack(side="left", padx=(0, 6))

        self.btn_me = ttk.Button(btn_frame, command=lambda: self.run_api("me"))
        self.btn_me.pack(side="left", padx=(0, 6))

        self.btn_conv = ttk.Button(
            btn_frame, command=lambda: self.run_api("conversations")
        )
        self.btn_conv.pack(side="left", padx=(0, 6))

        self.btn_clear = ttk.Button(btn_frame, command=self.clear_output)
        self.btn_clear.pack(side="right")

        # ================= Promo Result & Direct Link Box =================
        self.link_box = tk.LabelFrame(
            root,
            bg="#181825",
            fg="#f9e2af",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=8,
        )
        self.link_box.pack(fill="x", padx=15, pady=(6, 6))

        self.promo_banner = tk.Label(
            self.link_box,
            bg="#181825",
            fg="#a6adc8",
            font=("Segoe UI", 10, "bold"),
        )
        self.promo_banner.pack(fill="x", pady=(0, 6))

        link_row = tk.Frame(self.link_box, bg="#181825")
        link_row.pack(fill="x")

        self.link_entry_var = tk.StringVar(value="")
        self.link_entry = tk.Entry(
            link_row,
            textvariable=self.link_entry_var,
            bg="#11111b",
            fg="#89dceb",
            readonlybackground="#11111b",
            font=("Consolas", 9),
            state="readonly",
            cursor="hand2",
        )
        self.link_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.link_entry.bind("<Button-1>", lambda _e: self.open_checkout_link())

        self.btn_copy_link = ttk.Button(
            link_row,
            command=self.copy_checkout_link,
            state="disabled",
        )
        self.btn_copy_link.pack(side="right", padx=(6, 0))

        self.btn_open_link = ttk.Button(
            link_row,
            style="Link.TButton",
            command=self.open_checkout_link,
            state="disabled",
        )
        self.btn_open_link.pack(side="right")

        # ================= Status Bar & Log =================
        self.status_var = tk.StringVar()
        self.lbl_status = tk.Label(
            root,
            textvariable=self.status_var,
            bg="#1e1e2e",
            fg="#f9e2af",
            font=("Segoe UI", 9, "bold"),
        )
        self.lbl_status.pack(fill="x", padx=15, pady=(4, 2))

        self.output = scrolledtext.ScrolledText(
            root,
            bg="#11111b",
            fg="#cdd6f4",
            font=("Consolas", 10),
            wrap="word",
        )
        self.output.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.apply_language()

    def t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def toggle_language(self):
        self.lang = "ar" if self.lang == "en" else "en"
        self.apply_language()

    def apply_language(self):
        is_ar = self.lang == "ar"
        anchor = "e" if is_ar else "w"
        justify = "right" if is_ar else "left"

        self.root.title(self.t("window_title"))
        self.btn_lang.config(text=self.t("lang_btn"))

        self.lbl_token.config(text=self.t("token_label"), anchor=anchor, justify=justify)
        self.lbl_cookie.config(text=self.t("cookie_label"), anchor=anchor, justify=justify)
        self.lbl_url.config(text=self.t("url_label"))
        self.lbl_wait.config(text=self.t("wait_label"))
        self.lbl_seats.config(text=self.t("seats_label"))
        self.lbl_currency.config(text=self.t("currency_label"))
        self.lbl_interval.config(text=self.t("interval_label"))

        self.btn_run_all.config(text=self.t("btn_run_all"))
        self.btn_open_img.config(text=self.t("btn_open_img"))
        self.btn_open_folder.config(text=self.t("btn_open_folder"))
        self.btn_open_links.config(text=self.t("btn_open_links"))
        self.btn_decode.config(text=self.t("btn_decode"))
        self.btn_session.config(text=self.t("btn_session"))
        self.btn_me.config(text=self.t("btn_me"))
        self.btn_conv.config(text=self.t("btn_conv"))
        self.btn_clear.config(text=self.t("btn_clear"))

        self.link_box.config(text=self.t("result_frame"))
        self.promo_banner.config(anchor=anchor, justify=justify)
        self.btn_open_link.config(text=self.t("btn_open_link"))
        self.btn_copy_link.config(text=self.t("btn_copy_link"))
        self.lbl_status.config(anchor=anchor, justify=justify)

        if self.last_banner_state[0] == "idle":
            self.promo_banner.config(text=self.t("banner_idle"), fg="#a6adc8")
        if not self.is_running:
            self.status_var.set(self.t("status_ready"))

    def set_output(self, text: str):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def append_output(self, text: str):
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def clear_output(self):
        self.output.delete("1.0", tk.END)
        self.status_var.set(self.t("status_cleared"))

    def _fill_token(self, new_token: str):
        self.token_input.delete("1.0", tk.END)
        self.token_input.insert(tk.END, new_token)

    def _set_running(self, running: bool):
        self.is_running = running
        self.btn_run_all.config(state="disabled" if running else "normal")

    def _set_promo_result_ui(self, status: str, banner_text: str, link: str = ""):
        colors = {
            "ok": "#a6e3a1",
            "warning": "#f9e2af",
            "not_eligible": "#f38ba8",
            "error": "#f38ba8",
            "pending": "#f9e2af",
            "idle": "#a6adc8",
        }
        self.last_banner_state = (status, banner_text)
        self.promo_banner.config(text=banner_text, fg=colors.get(status, "#cdd6f4"))
        self.last_checkout_link = link if link else None
        self.link_entry_var.set(link if link else "")

        if link:
            self.btn_open_link.config(state="normal")
            self.btn_copy_link.config(state="normal")
        else:
            self.btn_open_link.config(state="disabled")
            self.btn_copy_link.config(state="disabled")

    def _http_get(self, url: str, cookies_dict: dict, token: str = ""):
        headers = {
            "Accept": "*/*",
            "Referer": "https://chatgpt.com/",
            "Origin": "https://chatgpt.com",
            "oai-language": "en-US",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if cookies_dict:
            headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies_dict.items())
            if "oai-did" in cookies_dict:
                headers["oai-device-id"] = cookies_dict["oai-did"]

        if USE_CFFI:
            return http_client.get(
                url, headers=headers, impersonate="chrome", timeout=20
            )
        headers["User-Agent"] = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        return http_client.get(url, headers=headers, timeout=20)

    def run_decode(self):
        token = clean_token(self.token_input.get("1.0", tk.END))
        if not token:
            self.status_var.set(self.t("err_no_token"))
            return
        try:
            payload = decode_jwt_payload(token)
            exp = payload.get("exp")
            exp_dt = datetime.fromtimestamp(exp, tz=timezone.utc) if exp else None
            valid = exp_dt > datetime.now(timezone.utc) if exp_dt else False
            profile = payload.get("https://api.openai.com/profile", {})
            auth = payload.get("https://api.openai.com/auth", {})
            summary = (
                f"=== Local JWT Decode ===\n"
                f"Email   : {profile.get('email')}\n"
                f"User ID : {auth.get('chatgpt_user_id')}\n"
                f"Plan    : {auth.get('chatgpt_plan_type')}\n"
                f"Expires : {exp_dt}\n"
                f"Status  : {'VALID' if valid else 'EXPIRED'}\n\n"
                f"{json.dumps(payload, indent=2, ensure_ascii=False)}"
            )
            self.set_output(summary)
            self.status_var.set(self.t("jwt_ok"))
        except Exception as e:
            self.set_output(f"ERROR decoding JWT:\n{e}")

    def run_api(self, endpoint_type: str):
        token = clean_token(self.token_input.get("1.0", tk.END))
        raw_cookies = self.cookie_input.get("1.0", tk.END).strip()
        try:
            cookies_list = parse_cookies_list(raw_cookies)
            cookies_dict = cookies_list_to_dict(cookies_list)
        except Exception as e:
            self.set_output(f"{self.t('err_bad_cookies')}\n{e}")
            return

        if endpoint_type != "session" and not token:
            self.status_var.set(self.t("err_no_token"))
            return
        if endpoint_type == "session" and not cookies_dict:
            self.status_var.set(self.t("err_no_cookies"))
            return

        self.status_var.set(self.t("running_api", ep=endpoint_type))
        threading.Thread(
            target=self._api_worker,
            args=(token, cookies_dict, endpoint_type),
            daemon=True,
        ).start()

    def _api_worker(self, token: str, cookies_dict: dict, endpoint_type: str):
        endpoints = {
            "session": "https://chatgpt.com/api/auth/session",
            "me": "https://chatgpt.com/backend-api/me",
            "conversations": "https://chatgpt.com/backend-api/conversations?offset=0&limit=10",
        }
        url = endpoints[endpoint_type]
        try:
            resp = self._http_get(
                url, cookies_dict, "" if endpoint_type == "session" else token
            )
            status = resp.status_code
            try:
                data = resp.json()
                body_formatted = json.dumps(data, indent=2, ensure_ascii=False)
                if endpoint_type == "session" and status == 200 and data.get("accessToken"):
                    self.root.after(0, self._fill_token, data["accessToken"])
            except Exception:
                body_formatted = resp.text[:3000]

            result = (
                f"=== API Response ===\n"
                f"URL     : {url}\n"
                f"HTTP    : {status}\n"
                f"Engine  : {CLIENT_TYPE}\n"
                f"Cookies : {len(cookies_dict)}\n\n"
                f"{body_formatted}"
            )
            self.root.after(0, self.set_output, result)
            self.root.after(0, self.status_var.set, self.t("api_done", code=status))
        except Exception as e:
            self.root.after(0, self.set_output, f"ERROR:\n{e}")
            self.root.after(0, self.status_var.set, self.t("api_fail"))

    # ================= Full Flow: Verify -> Chrome -> Business Tab -> Screenshot -> Console Script =================
    def run_full_flow(self):
        if self.is_running:
            self.status_var.set(self.t("err_already_running"))
            return

        if not HAS_UC:
            self.set_output(
                f"{self.t('err_no_uc')}\n{UC_IMPORT_ERROR}\n\n"
                f"Python: {sys.executable}\n"
                f'Run: "{sys.executable}" -m pip install -U undetected-chromedriver setuptools curl_cffi'
            )
            self.status_var.set(self.t("err_uc_status"))
            return

        raw_cookies = self.cookie_input.get("1.0", tk.END).strip()
        target_url = self.url_var.get().strip() or DEFAULT_PROMO_URL

        try:
            wait_sec = max(2, int(self.wait_var.get().strip()))
        except ValueError:
            wait_sec = 4

        try:
            seats = max(2, int(self.seats_var.get().strip()))
        except ValueError:
            seats = 5

        currency = (self.currency_var.get() or "AUTO").strip().upper()
        interval = self.interval_var.get() or "month"

        try:
            cookies_list = parse_cookies_list(raw_cookies)
        except Exception as e:
            self.set_output(f"{self.t('err_bad_cookies')}\n{e}")
            return

        if not cookies_list:
            self.status_var.set(self.t("err_no_cookies"))
            return

        js_config = {
            "seats": seats,
            "currency": None if currency == "AUTO" else currency,
            "interval": interval,
            "promo": "team-1-month-free",
        }

        self._set_running(True)
        self._set_promo_result_ui("pending", self.t("banner_running"), "")
        self.set_output(
            f"=== Starting Full Flow ===\n"
            f"Config: seats={seats} | currency={currency} | interval={interval} | wait={wait_sec}s\n"
        )
        self.status_var.set(self.t("step1_status"))
        threading.Thread(
            target=self._full_flow_worker,
            args=(cookies_list, target_url, wait_sec, js_config),
            daemon=True,
        ).start()

    def _full_flow_worker(
        self, cookies_list: list[dict], target_url: str, wait_sec: int, js_config: dict
    ):
        cookies_dict = cookies_list_to_dict(cookies_list)
        driver = None

        try:
            # 1) Verify /api/auth/session
            self.root.after(0, self.append_output, "[1/5] Checking session (/api/auth/session)...")
            r_sess = self._http_get("https://chatgpt.com/api/auth/session", cookies_dict)
            if r_sess.status_code != 200:
                msg = f"ERROR: Session check failed (HTTP {r_sess.status_code})"
                self.root.after(0, self.append_output, f"{msg}\n{r_sess.text[:800]}")
                self.root.after(0, self._set_promo_result_ui, "error", msg, "")
                self.root.after(0, self.status_var.set, msg)
                return

            sess_data = r_sess.json()
            token = sess_data.get("accessToken")
            if not token:
                msg = "ERROR: No accessToken returned (cookies expired or logged out)."
                self.root.after(0, self.append_output, msg)
                self.root.after(0, self._set_promo_result_ui, "error", msg, "")
                self.root.after(0, self.status_var.set, msg)
                return

            self.root.after(0, self._fill_token, token)
            self.root.after(0, self.append_output, "  -> /session OK (HTTP 200). accessToken updated.")

            # 2) Verify /backend-api/me
            self.root.after(0, self.append_output, "[2/5] Checking account (/backend-api/me)...")
            r_me = self._http_get("https://chatgpt.com/backend-api/me", cookies_dict, token)
            if r_me.status_code != 200:
                msg = f"ERROR: /me check failed (HTTP {r_me.status_code})"
                self.root.after(0, self.append_output, msg)
                self.root.after(0, self._set_promo_result_ui, "error", msg, "")
                self.root.after(0, self.status_var.set, msg)
                return

            me_data = r_me.json()
            email = me_data.get("email", "unknown")
            user_id = me_data.get("id", "")
            country = me_data.get("country", "")
            self.root.after(
                0,
                self.append_output,
                f"  -> Account OK | Email: {email} | ID: {user_id} | Country: {country}",
            )

            # 3) Launch Chrome & inject cookies via CDP
            self.root.after(0, self.status_var.set, self.t("step3_status"))
            self.root.after(
                0, self.append_output, f"[3/5] Launching Chrome & injecting {len(cookies_list)} cookies..."
            )

            options = uc.ChromeOptions()
            options.add_argument("--window-size=1366,900")
            options.add_argument("--disable-notifications")

            driver = uc.Chrome(options=options, use_subprocess=True)
            driver.set_window_size(1366, 900)
            driver.set_script_timeout(60)

            driver.execute_cdp_cmd("Network.enable", {})
            injected = 0
            for item in cookies_list:
                try:
                    cdp_cookie = to_cdp_cookie(item)
                    res = driver.execute_cdp_cmd("Network.setCookie", cdp_cookie)
                    if res.get("success", False):
                        injected += 1
                except Exception:
                    pass

            self.root.after(0, self.append_output, f"  -> Injected {injected}/{len(cookies_list)} cookies.")
            self.root.after(0, self.append_output, f"  -> Opening URL: {target_url}")
            self.root.after(0, self.status_var.set, self.t("step3_load"))

            driver.get(target_url)

            end_time = time.time() + 25
            while time.time() < end_time:
                state = driver.execute_script("return document.readyState")
                if state == "complete":
                    break
                time.sleep(0.5)

            # 4) Click Business Tab & Capture Screenshot
            self.root.after(0, self.status_var.set, self.t("step4_status"))
            self.root.after(0, self.append_output, "[4/5] Searching & clicking Business tab...")

            _clicked_ok, click_msg = click_business_tab(driver, timeout=20)
            self.root.after(0, self.append_output, f"  -> {click_msg}")
            self.root.after(0, self.append_output, f"  -> Waiting {wait_sec}s before screenshot...")
            time.sleep(wait_sec)

            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{safe_filename(email)}_business_{ts}.png"
            filepath = os.path.join(SCREENSHOT_DIR, filename)

            driver.save_screenshot(filepath)
            current_url = driver.current_url
            page_title = driver.title

            self.last_screenshot_path = filepath
            self.root.after(0, lambda: self.btn_open_img.config(state="normal"))
            self.root.after(
                0,
                self.append_output,
                f"\n=== Screenshot Saved ===\n"
                f"URL   : {current_url}\n"
                f"Title : {page_title}\n"
                f"File  : {filepath}\n",
            )

            # 5) Run Upgraded Promo Script in Browser Console Context
            self.root.after(0, self.status_var.set, self.t("step5_status"))
            self.root.after(
                0, self.append_output, "[5/5] Executing upgraded promo script in browser console..."
            )

            script_res = driver.execute_async_script(PROMO_INJECTOR_JS, js_config)
            if not isinstance(script_res, dict):
                script_res = {
                    "ok": False,
                    "status": "error",
                    "message": f"ERROR: Unexpected script return value: {script_res}",
                }

            for log_line in script_res.get("logs") or []:
                self.root.after(0, self.append_output, f"  {log_line}")

            res_status = script_res.get("status", "error")
            res_msg = script_res.get("message", "")
            checkout_link = script_res.get("link", "")
            manual_approval = bool(script_res.get("manualApproval", False))
            summary = script_res.get("summary")

            if script_res.get("ok") and checkout_link:
                save_checkout_link(email, checkout_link, summary)
                banner_key = "link_ready_manual" if manual_approval else "link_ready_banner"
                ui_state = "warning" if manual_approval else "ok"
                self.root.after(
                    0,
                    self._set_promo_result_ui,
                    ui_state,
                    self.t(banner_key, email=email),
                    checkout_link,
                )
                self.root.after(
                    0,
                    self.append_output,
                    f"\n=== SUCCESS ===\n"
                    f"Result          : {res_msg}\n"
                    f"Manual Approval : {manual_approval}\n"
                    f"Summary         : {json.dumps(summary, ensure_ascii=False)}\n"
                    f"Checkout Link   : {checkout_link}\n"
                    f"Saved To        : {LINKS_FILE}",
                )
                self.root.after(0, self.status_var.set, self.t("link_ready_status"))

            elif res_status == "not_eligible":
                banner = f"{self.t('not_eligible_banner', email=email)} | {res_msg}"
                self.root.after(0, self._set_promo_result_ui, "not_eligible", banner, "")
                self.root.after(
                    0,
                    self.append_output,
                    f"\n=== NOT ELIGIBLE ===\n"
                    f"Message : {banner}\n"
                    f"Raw     : {json.dumps(script_res.get('raw'), ensure_ascii=False)}",
                )
                self.root.after(0, self.status_var.set, self.t("not_eligible_status"))

            else:
                banner = res_msg if res_msg.startswith("ERROR") else f"ERROR: {res_msg}"
                self.root.after(0, self._set_promo_result_ui, "error", banner, "")
                self.root.after(
                    0,
                    self.append_output,
                    f"\n=== ERROR ===\n"
                    f"Message : {banner}\n"
                    f"Raw     : {json.dumps(script_res.get('raw'), ensure_ascii=False)}",
                )
                self.root.after(0, self.status_var.set, self.t("error_status"))

        except Exception as e:
            err_msg = f"ERROR: {type(e).__name__}: {e}"
            self.root.after(0, self.append_output, f"\n=== ERROR ===\n{err_msg}")
            self.root.after(0, self._set_promo_result_ui, "error", err_msg, "")
            self.root.after(0, self.status_var.set, self.t("error_status"))
        finally:
            if driver is not None:
                try:
                    driver.quit()
                except Exception:
                    pass
            self.root.after(0, self._set_running, False)

    def open_checkout_link(self):
        if self.last_checkout_link:
            webbrowser.open(self.last_checkout_link)

    def copy_checkout_link(self):
        if self.last_checkout_link:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_checkout_link)
            self.root.update()
            self.status_var.set(self.t("status_copied"))

    def open_last_screenshot(self):
        if self.last_screenshot_path and os.path.exists(self.last_screenshot_path):
            os.startfile(self.last_screenshot_path)

    def open_screenshots_folder(self):
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        os.startfile(SCREENSHOT_DIR)

    def open_links_file(self):
        if not os.path.exists(LINKS_FILE):
            with open(LINKS_FILE, "w", encoding="utf-8") as f:
                f.write("")
        os.startfile(LINKS_FILE)


if __name__ == "__main__":
    root = tk.Tk()
    app = TokenTesterApp(root)
    root.mainloop()