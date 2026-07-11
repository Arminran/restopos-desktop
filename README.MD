<div align="center">

# 🏪 زنجیره هوشمند مدیریت رستوران و صدور فاکتور (POS)

### *یک سامانه دسکتاپ مدرن، ماژولار و بومی‌سازی شده برای مدیریت چندشعبه‌ای*

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-2b2b2b?style=for-the-badge)](https://github.com/tomschimansky/CustomTkinter)
[![Database](https://img.shields.io/badge/Database-SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)


<br>

> **یک نرم‌افزار مدیریت نقطه فروش (POS) زنجیره‌ای** با معماری کاملاً تفکیک‌شده (ماژولار).
> مجهز به پایگاه‌داده دیسکی امن، چیدمان کاملاً راست‌چین (RTL) و تم تاریک مدرن.

</div>

---

##  قابلیت‌های کلیدی (Features)

###  مدیریت شعب و زنجیره
* **ثبت و حذف شعب:** تعریف بی‌نهایت شعبه جدید با بررسی خودکار عدم تکراری بودن نام‌ها در سطح پایگاه‌داده.
* **حذف آبشاری (Cascade Delete):** حذف هوشمند یک شعبه به همراه تمام محصولات متصل به آن برای حفظ یکپارچگی داده‌ها (`Referential Integrity`).

###  منوی داینامیک و ثبت سفارش
* **منوی شبکه‌ای (Grid UI):** نمایش محصولات هر شعبه به صورت کارت‌های مجزا با قابلیت افزودن مستقیم به سبد خرید.
* **سبد خرید بلادرنگ:** محاسبه آنی جمع کل فاکتور، امکان حذف اقلام و مدیریت وضعیت سفارش.
* **حذف نرم (Soft Delete):** غیرفعال‌سازی محصولات بدون حذف فیزیکی از آرشیو فاکتورها با استفاده از فلگ `is_active`.

### 🗄 پایداری داده‌ها و ترجیحات
* **پایگاه‌داده مکانیکی (SQLite):** ذخیره‌سازی داده‌ها روی دیسک با پشتیبانی از کلیدهای خارجی (`Foreign Keys`).
* **مدیریت ترجیحات (State Persistence):** ذخیره خودکار وضعیت تم و تنظیمات در قالب فایل کانفیگ JSON در محیط محلی سیستم کاربر.

---

## 🏗️ معماری و ساختار فایل‌ها (Architecture)

پروژه بر اساس اصول **برنامه‌نویسی ماژولار** به ۴ بخش مجزا با وظایف تفکیک‌شده (Separation of Concerns) تقسیم شده است:

| فایل | نقش در پروژه | توضیحات فنی |
|:-----|:------------|:------------|
|  `main.py` | **Application Entry** | نقطه شروع برنامه و مدیریت چرخه حیات متد `mainloop`. |
|  `app_ui.py` | **Presentation Layer** | رندر قالب، تب‌ها، فرم‌ها، هندل رویدادها و منطق سبد خرید. |
|  `database.py` | **Data Access Layer (DAL)** | مدیریت کانکشن‌ها، تراکنش‌های SQLite و کوئری‌های SQL. |
|  `settings.py` | **Configuration Layer** | بارگذاری پالت رنگی تم‌ها و خواندن/نوشتن فایل تنظیمات JSON. |

---

##  ساختار پایگاه‌داده (Database Schema)

برنامه از یک دیتابیس ارتباطی (Relational) با ساختار زیر استفاده می‌کند:

```sql
-- جدول شعب
CREATE TABLE restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- جدول محصولات (ارتباط ۱ به چند با شعب)
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    is_active INTEGER DEFAULT 1,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants (id) ON DELETE CASCADE
);

-- جدول آرشیو فاکتورها
CREATE TABLE invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT UNIQUE NOT NULL,
    restaurant_name TEXT NOT NULL,
    items TEXT NOT NULL, -- اقلام فاکتور به صورت Serialized JSON
    total_price REAL NOT NULL,
    created_at TEXT NOT NULL
);