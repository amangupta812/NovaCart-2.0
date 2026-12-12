# NovaCart 2.0

Full-stack e-commerce platform built with **Django 5**, **Django REST Framework + SimpleJWT**, **Bootstrap 5**, and **MySQL**.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Update DB_PASSWORD and payment test keys in .env
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

## Production Deployment (Render / Railway / VPS)

1. Push code to GitHub (`.env` is ignored via `.gitignore`).
2. Provision a managed **MySQL** database (`utf8mb4`).
3. Set all environment variables from `.env.example` in your hosting dashboard (`DEBUG=False`, `ALLOWED_HOSTS=yourdomain.com`, `SECRET_KEY`, `DB_*`, `RAZORPAY_*`, `STRIPE_*`).
4. Build command:
   ```bash
   pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
   ```
5. Start command (configured in `Procfile` & `render.yaml`):
   ```bash
   gunicorn config.wsgi:application
   ```
6. Uncomment the HTTPS security settings at the bottom of `config/settings.py` when SSL is enabled.
