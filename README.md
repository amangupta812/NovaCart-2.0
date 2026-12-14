# 🛍️ NovaCart 2.0 - Django E-Commerce Platform

Live Demo: **https://novacart-2-0.onrender.com**

A production-ready, full-stack e-commerce application built with **Python Django**.
From browsing to checkout to payment - complete shopping flow with Admin Dashboard.

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Django](https://img.shields.io/badge/Django-5.2-green)
![MySQL](https://img.shields.io/badge/MySQL-CleverCloud-orange)
![Render](https://img.shields.io/badge/Deployed-Render-black)

---

## ✨ Features

- **Shop:** Search, Category Filter, Price Filter, Sort, Pagination
- **Auth:** Register / Login / Logout / Profile (Email-based)
- **Cart & Wishlist:** DB-based Cart, Navbar Count, Move to Cart
- **Orders:** COD + Online Payment, Atomic Order Creation, Cancel Order
- **Payments:** 【entity-Razorpay¦canonical_name=Razorpay】 (Test Mode) with Signature Verification
- **Admin Dashboard:** Revenue (Delivered only), Orders, Users, Products
- **APIs:** REST API + JWT Auth for Products & Cart
- **Design:** Premium Black / Beige / Burgundy Theme, Full-width Hero Banner

## 🛠️ Tech Stack

**Backend:** Python, Django, Django REST Framework, Simple JWT
**Frontend:** Django Templates, HTML, CSS, JS, Bootstrap 5
**Database:** MySQL (Clever Cloud in Prod, Local in Dev)
**Payments:** Razorpay (India), Stripe (Code Ready)
**Deploy:** Render (Gunicorn + WhiteNoise), 【entity-GitHub¦canonical_name=GitHub】

## 📁 Project Structure
config/ # Settings, URLs, WSGI
accounts/ # Auth, Profile
products/ # Products, Categories, Seed Command
cart/ # Cart Logic
wishlist/ # Wishlist
orders/ # Orders, Checkout
payments/ # Razorpay Integration
dashboard/ # Admin Dashboard
reviews/ # Reviews
core/ # Home, About, Contact
templates/ # HTML Templates
static/ # CSS, JS, Images


## 🚀 Run Locally

```bash
git clone https://github.com/amangupta812/NovaCart-2.0.git
cd NovaCart-2.0
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

Create .env file:

env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=novacart_db
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=xxx

python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver

🔑 Key Design Decisions
Price & Stock always on Backend - Never trust frontend data
Atomic Orders - transaction.atomic prevents half orders
Signature Verification - Razorpay payment verified on backend before confirming order
Revenue Logic - Only Delivered orders count in revenue
🌐 Deployment
Platform: Render (Free)
DB: Clever Cloud MySQL (Free)
Build Command: pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
Start Command:
Bash
gunicorn config.wsgi:application

👨‍💻 Author
Aman Kumar

GitHub: @amangupta812
Project: NovaCart 2.0 - Built for learning Django + Portfolio
⭐ If you like this project, give it a star!
