<div dir="rtl">

# دروازه امن API (Secure API Gateway)

این پروژه یک دروازه امن API است که با استفاده از Django و Django REST Framework پیاده‌سازی شده است. این دروازه درخواست‌های کاربران را دریافت می‌کند، احراز هویت و سطح دسترسی آن‌ها را بررسی می‌کند و سپس درخواست‌های مجاز را به سرویس‌های Backend ارسال می‌کند.

در این پروژه دو سرویس مستقل Catalog و Operations وجود دارند. همچنین از JWT برای احراز هویت، RBAC برای کنترل دسترسی و Redis برای محدودسازی تعداد درخواست‌ها استفاده شده است.

## ۱. معماری پروژه

پروژه از چهار سرویس اصلی تشکیل شده است:

- **Gateway:** دریافت درخواست‌ها، احراز هویت، بررسی مجوزها، اعمال محدودیت درخواست و هدایت درخواست‌ها به سرویس مقصد.
- **Catalog Service:** ارائه اطلاعات محصولات.
- **Operations Service:** مدیریت عملیات و درخواست‌های مربوط به Jobها.
- **Redis:** ذخیره اطلاعات مربوط به Rate Limiting.

تمام درخواست‌های خارجی فقط از طریق Gateway وارد سیستم می‌شوند و سرویس‌های Backend و Redis مستقیماً از میزبان قابل دسترسی نیستند.

## ۲. پیش‌نیازها

برای اجرای پروژه به موارد زیر نیاز دارید:

- Linux یا سیستم‌عاملی که Docker را پشتیبانی کند.
- Docker Engine
- Docker Compose V2

برای بررسی نصب بودن Docker و Docker Compose دستورات زیر را اجرا کنید:

<div dir="ltr">

```bash
docker --version
docker compose version
```

</div>

## ۳. راه‌اندازی پروژه

### مرحله اول: ایجاد فایل تنظیمات محیطی

ابتدا در مسیر اصلی پروژه قرار بگیرید. در سیستم‌عامل Linux فایل `setup.sh` را اجرا کنید. این اسکریپت فقط فایل `.env` را ایجاد می‌کند.

<div dir="ltr">

```bash
chmod +x setup.sh
./setup.sh
```

</div>

در سیستم‌عامل‌های غیر Linux، فایل `.env.example` را به `.env` کپی کنید.

<div dir="ltr">

```bash
cp .env.example .env
```

</div>

سپس فایل `.env` را باز کنید و مقدار `SECRET_KEY` را با یک کلید امن و تصادفی جایگزین کنید. در این مرحله تنها متغیری که لازم است مقدار آن را تنظیم کنید، `SECRET_KEY` است.

### مرحله دوم: ساخت و اجرای سرویس‌ها

در مسیر اصلی پروژه دستور زیر را اجرا کنید تا تصاویر Docker ساخته شوند و سرویس‌ها بالا بیایند:

<div dir="ltr">

```bash
docker compose up --build -d
```

</div>

برای مشاهده وضعیت سرویس‌ها از دستور زیر استفاده کنید:

<div dir="ltr">

```bash
docker compose ps
```

</div>

پس از اجرای موفق، Gateway از طریق پورت تنظیم‌شده در فایل Compose در دسترس خواهد بود (به‌صورت پیش‌فرض پورت 8000).

## ۴. مشاهده لاگ سرویس‌ها

برای مشاهده لاگ تمام سرویس‌ها:

<div dir="ltr">

```bash
docker compose logs -f
```

</div>

برای مشاهده لاگ یک سرویس مشخص:

<div dir="ltr">

```bash
docker compose logs -f gateway
docker compose logs -f catalog
docker compose logs -f operations
docker compose logs -f redis
```

</div>

## ۵. کاربران آزمایشی و احراز هویت

پروژه از JWT برای احراز هویت کاربران استفاده می‌کند. همچنین سطح دسترسی کاربران با استفاده از گروه‌های Django مشخص می‌شود.

دو گروه اصلی در پروژه تعریف شده‌اند:

- **viewer:** امکان مشاهده اطلاعات Catalog را دارد، اما اجازه دسترسی به Operations را ندارد.
- **operator:** امکان دسترسی به Catalog و عملیات مربوط به Jobs را دارد.

برای آزمایش API دو کاربر پیش‌فرض در پروژه ایجاد شده‌اند:

| نقش | نام کاربری | رمز عبور |
|---|---|---|
| viewer | `viewer_user` | `1234` |
| operator | `operator_user` | `1234` |

[//]: # (> **نکته امنیتی:** این اطلاعات صرفاً برای آزمایش پروژه در نظر گرفته شده‌اند و نباید در محیط عملیاتی استفاده شوند.)

### دریافت Access Token و Refresh Token

برای دریافت توکن‌ها، درخواست زیر را ارسال کنید. در این مثال از حساب `operator_user` استفاده شده است:

<div dir="ltr">

```bash
curl -X POST http://localhost:8000/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "operator_user",
    "password": "1234"
  }'
```

</div>

در صورت موفقیت، توکن‌های دسترسی و تمدید توکن در پاسخ دریافت می‌شوند. برای درخواست‌های محافظت‌شده باید Access Token را در هدر Authorization ارسال کنید.

## ۶. مسیرهای API

مسیرهای اصلی در Gateway به شرح زیر هستند:

| متد | مسیر | سطح دسترسی | توضیحات |
|---|---|---|---|
| GET | `/gateway/catalog/items/` | viewer / operator | دریافت فهرست محصولات |
| GET | `/gateway/catalog/items/{id}/` | viewer / operator | دریافت اطلاعات یک محصول |
| GET | `/gateway/ops/jobs/` | operator | دریافت فهرست Jobها |
| POST | `/gateway/ops/jobs/` | operator | ایجاد Job جدید |

### نمونه درخواست موفق

در مثال زیر یک کاربر دارای دسترسی operator، فهرست محصولات را از طریق Gateway دریافت می‌کند:

<div dir="ltr">

```bash
curl -X GET http://localhost:8000/gateway/catalog/items/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

</div>

### نمونه درخواست ناموفق

در مثال زیر کاربر دارای نقش viewer تلاش می‌کند به سرویس Operations دسترسی پیدا کند. این درخواست به دلیل نداشتن مجوز با پاسخ 403 رد می‌شود.

<div dir="ltr">

```bash
curl -X GET http://localhost:8000/gateway/ops/jobs/ \
  -H "Authorization: Bearer VIEWER_ACCESS_TOKEN"
```

</div>

نمونه پاسخ مورد انتظار:

<div dir="ltr">

```json
{
  "detail": "You do not have permission to perform this action."
}
```

</div>

## ۷. اجرای تست‌ها

برای بررسی عملکرد پروژه، مجموعه تست‌های End-to-End در نظر گرفته شده است. این تست‌ها درخواست‌های HTTP واقعی به Gateway ارسال می‌کنند و پاسخ سرویس‌ها را بررسی می‌کنند.

ابتدا مطمئن شوید سرویس‌ها در حال اجرا هستند و سپس دستور زیر را اجرا کنید:

<div dir="ltr">

```bash
docker compose exec gateway python manage.py test
```

</div>

تست‌های پیاده‌سازی‌شده موارد زیر را بررسی می‌کنند:

- رد درخواست‌های فاقد JWT یا دارای JWT نامعتبر.
- بررسی سطح دسترسی کاربران viewer و operator.
- دسترسی مجاز به سرویس Catalog و Operations.
- ایجاد Job جدید.
- انتقال صحیح متد، Query String و بدنه درخواست به Backend.
- عدم انتقال Authorization به سرویس Backend.
- برخورد با مسیرهای ناشناخته.
- رد درخواست‌هایی با بدنه بزرگ‌تر از یک مگابایت.
- برخورد با متد HTTP پشتیبانی‌نشده.
- مدیریت Timeout سرویس Backend.
- اعمال محدودیت تعداد درخواست‌ها با Redis.
- جلوگیری از دور زدن Rate Limit با تغییر هدر X-Forwarded-For.

در اجرای ثبت‌شده این مجموعه، هر ۱۲ تست با موفقیت اجرا شده‌اند.

## ۸. خاموش کردن پروژه

برای متوقف کردن و حذف کانتینرهای پروژه، دستور زیر را اجرا کنید:

<div dir="ltr">

```bash
docker compose down
```

</div>

برای حذف Volumeهای مربوط به سرویس‌ها نیز می‌توانید از دستور زیر استفاده کنید. توجه داشته باشید که این دستور داده‌های ذخیره‌شده در Volumeها را نیز حذف می‌کند.

<div dir="ltr">

```bash
docker compose down -v
```

</div>

## ۹. ساختار پروژه

ساختار کلی فایل‌ها و پوشه‌های پروژه به شکل زیر است:

<div dir="ltr">

```text
secure-api-gateway/
├── gateway/
│   ├── config/
│   ├── gateway_api/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── permissions.py
│   │   ├── proxy.py
│   │   ├── throttles.py
│   │   ├── middleware.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── manage.py
│   └── requirements.txt
├── services/
│   ├── catalog/
│   └── operations/
├── setup.sh
├── .env.example
└── docker-compose.yml
```

</div>

## ۱۰. فناوری‌های استفاده‌شده

- **Python:** زبان برنامه‌نویسی اصلی.
- **Django و Django REST Framework:** پیاده‌سازی API Gateway.
- **FastAPI:** پیاده‌سازی سرویس‌های Backend.
- **JWT:** احراز هویت کاربران.
- **Redis:** مدیریت Rate Limiting.
- **HTTPX:** ارسال درخواست از Gateway به سرویس‌های Backend.
- **Docker و Docker Compose:** اجرای سرویس‌ها در محیط کانتینری.

</div>