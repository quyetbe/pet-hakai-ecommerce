# 🐾 Pet Hakai - Website E-Commerce Bán Thú Cưng Chuyên Nghiệp

Hệ thống Website E-Commerce Bán Thú Cưng trực tuyến hoàn chỉnh, kiến trúc phân lớp chuẩn mực (Layered Clean Architecture), bảo đảm Exception Handling đầy đủ, bọc Database Transaction ACID an toàn tuyệt đối và tích hợp Trợ lý Ảo AI Bác Sĩ Thú Y (Google Gemini API). Hệ thống được chuẩn hóa làm nền tảng kiểm thử phần mềm (KTPM).

---

## 🚀 Tech Stack

- **Backend**: Python 3.12, Flask 3.x, Flask-SQLAlchemy 3.x, Werkzeug (Password Hashing).
- **Database**: MySQL 8.x (XAMPP / phpMyAdmin), PyMySQL, Cryptography.
- **Frontend**: HTML5 Semantic, Modern Responsive CSS3 (Glassmorphism & Pet Theme), Vanilla JavaScript (AJAX Cart & AI Chat Stream).
- **AI Integration**: Google GenAI SDK (`google-genai` / `google-generativeai`) với Prompt Engineering chuẩn y tế thú y và cơ chế Offline Fallback thông minh.
- **Testing**: PyTest, PyTest-Mock (Đã kiểm thử 26/26 Test Cases đạt 100% PASS).

---

## 📁 Cấu Trúc Dự Án (Modular Architecture)

```
KTPM/
├── app/
│   ├── __init__.py                # Application Factory, Context Processors & Blueprints
│   ├── config.py                  # Cấu hình môi trường (MySQL XAMPP, Secret Key, Gemini)
│   ├── database.py                # Khởi tạo SQLAlchemy DB instance & check_database_connection
│   ├── models/                    # Data Models (ORM Entities)
│   │   ├── __init__.py
│   │   ├── user.py                # Entity Users (Auth, Roles, Password Hashing)
│   │   ├── pet.py                 # Entity Categories, Pets (Pricing, Stock, Health)
│   │   └── order.py               # Entity Orders, OrderItems (Financials, Statuses)
│   ├── services/                  # Business Logic Layer (Clean & Testable)
│   │   ├── __init__.py
│   │   ├── auth_service.py        # Đăng ký, đăng nhập an toàn, validation
│   │   ├── pet_service.py         # Tìm kiếm, lọc danh mục, phân trang, kiểm tra tồn kho
│   │   ├── cart_service.py        # Giỏ hàng Session, tính toán chính xác (Decimal)
│   │   ├── order_service.py       # Thanh toán Transaction ACID, trừ tồn kho an toàn
│   │   └── ai_service.py          # Tích hợp Google Gemini AI Chatbot & Fallback
│   ├── routes/                    # Presentation / Controller Layer (Flask Blueprints)
│   │   ├── __init__.py            # Auth Decorators (@login_required, @admin_required)
│   │   ├── main_routes.py         # Trang chủ, Giới thiệu, Liên hệ
│   │   ├── auth_routes.py         # /auth/login, /auth/register, /auth/profile
│   │   ├── pet_routes.py          # /pets, /pets/<id>, /category/<slug>
│   │   ├── cart_routes.py         # /cart, /cart/add, /cart/update, /cart/remove
│   │   ├── order_routes.py        # /checkout, /checkout/success/<code\>, /orders
│   │   └── ai_routes.py           # /api/chat (Endpoint Chatbot AI)
│   ├── templates/                 # Jinja2 Templates (Giao diện người dùng)
│   │   ├── base.html              # Layout chính, Header, Footer & Floating AI Widget
│   │   ├── index.html             # Trang chủ, Hero Banner, Featured Pets
│   │   ├── auth/                  # login.html, register.html, profile.html
│   │   ├── pets/                  # list.html, detail.html
│   │   ├── cart/                  # index.html (Giỏ hàng tương tác)
│   │   ├── checkout/              # index.html, success.html
│   │   ├── orders/                # list.html, detail.html (Hóa đơn chi tiết)
│   │   ├── about.html, contact.html
│   │   └── errors/                # 404.html, 500.html
│   └── static/                    # CSS, JS, Assets
│       ├── css/style.css          # Giao diện hiện đại, responsive, hiệu ứng mượt mà
│       └── js/
│           ├── main.js            # Toast notification, tiện ích chung
│           ├── cart.js            # AJAX thêm vào giỏ hàng tức thì
│           └── chat.js            # Widget AI Chatbot tương tác Gemini API
├── tests/                         # Bộ Test Cases Chuẩn mực cho KTPM
│   ├── conftest.py                # Test Fixtures & In-Memory SQLite Database
│   ├── test_auth.py               # Test xác thực, mã hóa mật khẩu, validation
│   ├── test_pet_service.py        # Test lọc danh mục, tìm kiếm, kiểm tra tồn kho
│   ├── test_cart_order.py         # Test tính toán tài chính, trừ tồn kho ACID, rollback
│   ├── test_ai_service.py         # Test AI Chatbot prompt, fallback & API endpoint
│   └── test_e2e_flow.py           # Test luồng End-to-End toàn diện
├── database.sql                   # File SQL chuẩn hóa sẵn sàng import vào phpMyAdmin
├── seed.py                        # Script tự động khởi tạo và nạp dữ liệu mẫu
├── run.py                         # File khởi chạy ứng dụng chính
├── requirements.txt               # Danh sách thư viện Python
├── pytest.ini                     # Cấu hình Pytest
└── .env                           # File cấu hình môi trường
```

---

## 🛠️ Hướng Dẫn Cài Đặt & Chạy Ứng Dụng

### Bước 1: Khởi động MySQL trên XAMPP
1. Mở **XAMPP Control Panel**.
2. Bấm **Start** ở module **MySQL** (và **Apache** nếu muốn dùng phpMyAdmin qua web).

### Bước 2: Import Database vào MySQL (phpMyAdmin)
Cách 1: Truy cập `http://localhost/phpmyadmin` -> Bấm vào tab **Import** -> Chọn file `database.sql` trong thư mục dự án -> Bấm **Import**.

Cách 2: Chạy script tự động `seed.py` ở Bước 4.

### Bước 3: Cấu hình Môi trường (.env)
File `.env` đã được tạo sẵn trong thư mục gốc. Cấu hình mặc định:
```ini
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=pet-hakai-secure-secret-key-2026

# MySQL Database (XAMPP localhost)
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=pet_store_db

# Google Gemini API Key (Tùy chọn)
GEMINI_API_KEY=
GEMINI_MODEL=gemini-1.5-flash
```

> **Ghi chú về Gemini API**: Bạn có thể lấy API Key miễn phí tại [Google AI Studio](https://aistudio.google.com/). Nếu chưa điền key, hệ thống tự động kích hoạt chế độ **Offline Fallback thông minh**, đảm bảo trải nghiệm chat tư vấn thú y vẫn phản hồi chính xác mà không gặp lỗi.

### Bước 4: Chạy Script Khởi Tạo Dữ Liệu Mẫu
```bash
python seed.py
```

### Bước 5: Khởi chạy Ứng Dụng
```bash
python run.py
```
👉 Truy cập website tại: **http://127.0.0.1:5001** (Hoặc http://localhost:5001 - Cổng riêng biệt, không trùng với BTL_TTNT port 5000)

---

## 🔑 Tài Khoản Mẫu Đã Tạo Sẵn

| Tài khoản | Username | Mật khẩu | Quyền hạn (Role) |
|---|---|---|---|
| Quản trị viên | `admin` | `123456` | ADMIN (Toàn quyền hệ thống & phân quyền) |
| Quản lý cửa hàng | `manager` | `123456` | MANAGER (Quản lý kho thú cưng, phụ kiện, đơn hàng) |
| Khách hàng | `customer` | `123456` | CUSTOMER (Khách mua sắm) |

---

## 🧪 Chạy Bộ Test Cases (Kiểm Thử Phần Mềm - KTPM)

Để chạy toàn bộ 26 Unit Tests & Integration Tests:
```bash
pytest -v
```

Kết quả kiểm thử:
- `test_ai_service.py`: 4 passed (Fallback prompt, empty query validation, API integration).
- `test_auth.py`: 9 passed (Validation, duplicate prevention, password hashing security, session auth).
- `test_cart_order.py`: 5 passed (Precise Decimal math, stock locking, transactional rollback).
- `test_pet_service.py`: 7 passed (Catalog querying, boundary price filtering, category slug lookup).
- `test_e2e_flow.py`: 1 passed (Full user journey: Register -> Login -> Browse -> AI Consultation -> Cart -> Checkout -> Order confirmation).

**Tổng: 26/26 tests passed (100% PASS, 0 Errors, 0 Warnings).**
