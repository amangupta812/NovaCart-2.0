# 🛍️ NovaCart 2.0 | Django E-Commerce Platform

A full-stack e-commerce platform built with **Python, Django, Django REST Framework, and MySQL**, featuring a complete shopping experience — from product discovery and cart management to secure checkout, payment processing, and order management.

🌐 **Live Demo:** [NovaCart 2.0](https://novacart-2-0.onrender.com)

---

## 🚀 Overview

NovaCart 2.0 is a feature-rich e-commerce application designed to demonstrate real-world full-stack development concepts using Django.

The platform provides customer-facing shopping functionality, secure authentication, online payment integration, REST APIs with JWT authentication, and an administrative dashboard for managing store operations.

## ✨ Key Features

### 🛒 Shopping Experience
- Browse products with category-based filtering.
- Search products by name.
- Filter products by price.
- Sort products and navigate using pagination.
- Responsive product browsing experience.

### 🔐 Authentication & User Management
- User registration, login, and logout.
- Email-based authentication.
- User profile management.
- Secure account access.

### ❤️ Cart & Wishlist
- Database-backed shopping cart.
- Dynamic cart item count in the navbar.
- Add and remove wishlist items.
- Move products directly from wishlist to cart.

### 📦 Order Management
- Complete checkout workflow.
- Cash on Delivery (COD).
- Online payment integration.
- Order history and cancellation.
- Atomic order creation to maintain data consistency.

### 💳 Payment Integration
- Razorpay integration (Test Mode).
- Server-side payment signature verification.
- Stripe integration code ready for future use.

### 📊 Admin Dashboard
- Revenue analytics (delivered orders only).
- Order management.
- User management.
- Product management.
- Store performance overview.

### ⚡ REST API
- RESTful APIs using Django REST Framework.
- JWT-based authentication using Simple JWT.
- Product and cart API functionality.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django 5.2 |
| API Development | Django REST Framework |
| Authentication | Simple JWT |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Database | MySQL |
| Payment Gateway | Razorpay |
| Deployment | Render |
| Application Server | Gunicorn |
| Static Files | WhiteNoise |
| Database Hosting | Clever Cloud |

---

## 🏗️ Project Architecture

The application follows Django's modular app-based architecture, separating business logic into independent applications.

```text
NovaCart-2.0/
│
├── config/          # Project settings, URLs, WSGI
│
├── accounts/        # Authentication and user profiles
├── products/        # Products, categories, seed command
├── cart/            # Shopping cart functionality
├── wishlist/        # Wishlist management
├── orders/          # Orders and checkout
├── payments/        # Razorpay integration
├── dashboard/       # Administrative dashboard
├── reviews/         # Product reviews
├── core/            # Home, About and Contact
│
├── templates/       # Django HTML templates
├── static/          # CSS, JavaScript and images
│
├── manage.py
├── requirements.txt
└── .env             # Environment configuration
```

---

## ⚙️ Getting Started

Follow these instructions to run NovaCart locally.

### 1. Clone the Repository

```bash
git clone https://github.com/amangupta812/NovaCart-2.0.git

cd NovaCart-2.0
```

### 2. Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# MySQL Configuration
DB_NAME=novacart_db
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306

# Razorpay Configuration
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=your-razorpay-secret
```

Replace the placeholder values with your local database credentials and Razorpay test credentials.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Populate Sample Products

```bash
python manage.py seed_products
```

### 7. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 8. Start the Development Server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

---

## 🧠 Engineering Highlights

Some important backend design decisions implemented in NovaCart:

**1. Backend Price & Stock Validation**

Product prices and stock availability are handled and validated on the backend instead of trusting frontend-submitted values.

**2. Atomic Order Creation**

Uses Django's `transaction.atomic()` to maintain database consistency and prevent partially created orders.

**3. Payment Signature Verification**

Razorpay payment signatures are verified on the backend before confirming successful online payments.

**4. Revenue Calculation**

Only orders with a Delivered status are included in revenue calculations.

**5. Database-Driven Cart**

Cart information is persisted in the database rather than relying exclusively on browser storage.

---

## 🌐 Deployment

NovaCart 2.0 is deployed using the following infrastructure:

| Component | Platform |
|---|---|
| Application Hosting | Render |
| Database | Clever Cloud MySQL |
| Application Server | Gunicorn |
| Static File Serving | WhiteNoise |

**Build Command:**

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

**Start Command:**

```bash
gunicorn config.wsgi:application
```

---

## 🔮 Future Improvements

- Production payment gateway configuration.
- Enhanced product recommendation functionality.
- Advanced analytics and reporting.
- Automated testing and expanded API coverage.

---

## 👨‍💻 Author

**Aman Kumar**

B.Tech Computer Science & Engineering | Python Full Stack Developer

- GitHub: [@amangupta812](https://github.com/amangupta812)
- Project Repository: [NovaCart 2.0](https://github.com/amangupta812/NovaCart-2.0)
- Live Application: [Visit NovaCart](https://novacart-2-0.onrender.com)

---

⭐ If you find this project interesting, consider giving the repository a star!

**Built with Python & Django.**
