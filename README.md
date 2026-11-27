# 🐾 Pet Hakai - Website E-Commerce Bán Thú Cưng Chuyên Nghiệp

Hệ thống Website E-Commerce Bán Thú Cưng trực tuyến hoàn chỉnh, kiến trúc phân lớp chuẩn mực (Layered Clean Architecture), bảo đảm Exception Handling đầy đủ, bọc Database Transaction ACID an toàn tuyệt đối và tích hợp Trợ lý Ảo AI Bác Sĩ Thú Y (Google Gemini API). Hệ thống được chuẩn hóa làm nền tảng kiểm thử phần mềm (KTPM).

---

## 🚀 Tech Stack

- **Backend**: Python 3.12, Flask 3.x, Flask-SQLAlchemy 3.x, Werkzeug (Password Hashing).
- **Database**: MySQL 8.x (XAMPP / phpMyAdmin), PyMySQL, Cryptography.
- **Frontend**: HTML5 Semantic, Modern Responsive CSS3 (Glassmorphism & Pet Theme), Vanilla JavaScript (AJAX Cart & AI Chat Stream).
- **AI Integration**: Google GenAI SDK (`google-genai` / `google-generativeai`) với Prompt Engineering chuẩn y tế thú y và cơ chế Offline Fallback thông minh.
- **Testing**: PyTest, PyTest-Mock (Đã kiểm thử 67/67 Test Cases đạt 100% PASS).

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
Sao chép file `.env.example` thành `.env` trong thư mục gốc và cấu hình theo môi trường của bạn:
```bash
cp .env.example .env
```
Nội dung cấu hình mẫu:
```ini
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=your_secret_key_here

# MySQL Database (XAMPP localhost)
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=pet_store_db

# Google Gemini API Key (Tùy chọn)
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash-lite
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

## 🔑 Tài Khoản Mẫu Đã Tạo Sẵn (Phục Vụ Kiểm Thử)

| Tài khoản | Username / Email | Mật khẩu | Quyền hạn (Role) | Mô tả sử dụng |
|---|---|---|---|---|
| **Tài khoản kiểm thử đề tài** | `linhdtt` / `linhdtt@gmail.com` | `123456` | `CUSTOMER` | Tài khoản mặc định theo đúng các ca kiểm thử `[Login-1]` đến `[Login-5]` |
| **Quản trị viên** | `admin` | `123456` | `ADMIN` | Toàn quyền hệ thống, phân quyền Manager / Customer, Dashboard doanh thu |
| **Quản lý cửa hàng** | `manager` | `123456` | `MANAGER` | Quản trị kho thú cưng, sản phẩm, duyệt đơn và đối soát thanh toán VietQR |
| **Khách hàng** | `customer` | `123456` | `CUSTOMER` | Khách hàng mua sắm thú cưng & phụ kiện |

---

## 🧪 Chạy Toàn Bộ Test Suite Tự Động (Automation Testing)

Để chạy toàn bộ **67 Automated Unit & Integration Tests**:
```bash
pytest -v
```

Kết quả kiểm thử tự động:
- `tests/test_auth.py`: 12 passed (Đầy đủ ca [Login-1] -> [Login-5], kiểm tra form rỗng, sai pass, tài khoản `linhdtt`).
- `tests/test_cart_order.py`: 10 passed (Tính toán Decimal, chính sách Freeship 5M, đối soát VietQR, ACID transaction).
- `tests/test_admin_crud.py`: 8 passed (CRUD thú cưng, phụ kiện, upload ảnh, Dashboard KPI).
- `tests/test_manager_role.py`: 9 passed (Phân quyền RBAC Admin vs Manager vs Customer, bảo mật người dùng).
- `tests/test_ai_service.py`: 9 passed (Context MySQL, đồng bộ kho hàng, tư vấn Gemini và Offline Fallback).
- `tests/test_pet_service.py`: 7 passed (Lọc giá biên, tìm kiếm theo keyword, kiểm tra tồn kho khả dụng).
- `tests/test_products.py`: 6 passed (Danh mục thức ăn/phụ kiện, tồn kho sản phẩm, luồng mua sắm phụ kiện).
- `tests/test_reviews.py`: 5 passed (Đánh giá 5 sao, validate rating, thống kê sao trung bình).
- `tests/test_e2e_flow.py`: 1 passed (Luồng E2E trọn vẹn từ Khách duyệt hàng -> AI tư vấn -> Giỏ -> VietQR -> Nhận hàng).

**Tổng kết: 67/67 tests passed 100% (0 Failures, 0 Errors).**
