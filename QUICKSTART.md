# 🚀 FitFuel Quick Start Guide

## Install & Run in 5 Minutes

### Step 1: Create Virtual Environment
```bash
cd /Users/michieee/Desktop/fitfuel_Integgg
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Database
Make sure MySQL is running (you can use XAMPP's MySQL).

Create `.env` file:
```bash
echo 'SECRET_KEY=dev-secret-key-change-in-production
DB_HOST=127.0.0.1
DB_NAME=sia_fitfuel
DB_USER=root
DB_PASSWORD=' > .env
```

### Step 4: Initialize Database
```bash
python init_db.py
```

### Step 5: Run Application
```bash
python app.py
```

**Done! Visit:** http://localhost:5000

## Default Login

- **Admin**: username=`admin`, password=`admin123`
- **Customer**: username=`customer`, password=`customer123`

## Common Issues

**Port 5000 in use?**
```bash
flask run --port 8000
```

**Database error?**
- Start MySQL in XAMPP Control Panel
- Check database name is `sia_fitfuel`

**Import error?**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## What's Next?

1. ✅ Login at http://localhost:5000/login
2. ✅ Visit admin panel at http://localhost:5000/admin/dashboard
3. ✅ Browse shop at http://localhost:5000/shop
4. ✅ Test checkout process
5. 📝 Convert remaining PHP templates to Jinja2 (if needed)
6. 🔧 Configure Google OAuth and PayPal (optional)
7. 📧 Set up email for password reset (optional)

## File Structure

```
app.py          ← Main application (START HERE)
config.py       ← Configuration
models.py       ← Database models
routes/         ← All routes (auth, shop, cart, admin)
templates/      ← HTML templates
static/         ← CSS, JS, images (use existing files)
uploads/        ← User uploads
```

## Important Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run app
python app.py

# Run with debug
flask run --debug

# Reset database
python init_db.py

# Deactivate
deactivate
```

## URLs Changed

| Old (PHP) | New (Python) |
|-----------|--------------|
| `/login.php` | `/login` |
| `/shop.php` | `/shop` |
| `/cart.php` | `/cart` |
| `/admin/dashboard.php` | `/admin/dashboard` |

**No more `.php` extensions!** ✨

---

**Need help?** Read [PYTHON_MIGRATION_GUIDE.md](PYTHON_MIGRATION_GUIDE.md) for details.

