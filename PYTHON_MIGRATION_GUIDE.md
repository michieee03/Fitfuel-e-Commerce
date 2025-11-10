# FitFuel Python Migration Guide

## Overview

Your FitFuel application has been successfully migrated from PHP/XAMPP to Python using Flask framework. This guide will help you set up and run the Python version.

## What Changed

### Before (PHP/XAMPP)
- **Language**: PHP
- **Web Server**: Apache (XAMPP)
- **Database**: MySQL (via XAMPP)
- **Templating**: PHP with embedded HTML

### After (Python/Flask)
- **Language**: Python 3.8+
- **Web Framework**: Flask
- **Database**: MySQL (standalone or via your existing XAMPP)
- **ORM**: SQLAlchemy
- **Templating**: Jinja2
- **Authentication**: Flask-Login

## Prerequisites

1. **Python 3.8 or higher**
   ```bash
   python --version  # or python3 --version
   ```

2. **MySQL Database** (you can keep using XAMPP's MySQL)
   - Make sure MySQL is running on port 3306

3. **pip** (Python package manager)
   ```bash
   pip --version  # or pip3 --version
   ```

## Installation Steps

### 1. Navigate to Project Directory
```bash
cd /Users/michieee/Desktop/fitfuel_Integgg
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Edit `.env` and update the following:
```env
# Flask Configuration
SECRET_KEY=your-very-secret-key-change-this-in-production

# Database (keep your existing MySQL settings)
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=sia_fitfuel
DB_USER=root
DB_PASSWORD=

# Google OAuth (if you were using it)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Email (for password reset)
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### 5. Initialize Database

Your existing MySQL database can be used. The Python version uses the same database schema.

To create tables if starting fresh:
```bash
python init_db.py
```

This will:
- Create all necessary tables
- Seed initial data (admin user, categories, sample products)
- Default admin credentials: username=`admin`, password=`admin123`

### 6. Run the Application

```bash
python app.py
```

Or using Flask command:
```bash
flask run
```

The application will be available at: **http://localhost:5000**

## Key Differences

### File Structure
```
Old PHP Structure          New Python Structure
─────────────────         ───────────────────
login.php                 → routes/auth.py (login route)
index.php                 → routes/main.py (index route)
shop.php                  → routes/shop.py
cart.php                  → routes/cart.py
admin/dashboard.php       → routes/admin.py
config/database.php       → config.py + models.py
```

### URLs
| Old PHP URL | New Python URL |
|-------------|----------------|
| `/login.php` | `/login` |
| `/index.php` | `/` |
| `/shop.php` | `/shop` |
| `/cart.php` | `/cart` |
| `/admin/dashboard.php` | `/admin/dashboard` |
| `/product.php?id=123` | `/product/123` |

**Note**: Clean URLs without `.php` extensions!

### Static Files
Move your static files to proper locations:
```bash
# CSS files stay in css/
# JS files stay in JS/
# Images stay in img/
# Uploads stay in uploads/
```

These are served from the Flask static folder automatically.

## Database Connection

The Python version uses **SQLAlchemy ORM** instead of raw PDO queries:

**Old PHP way:**
```php
$pdo = getDBConnection();
$stmt = $pdo->prepare("SELECT * FROM users WHERE username = ?");
$stmt->execute([$username]);
$user = $stmt->fetch();
```

**New Python way:**
```python
user = User.query.filter_by(username=username).first()
```

## Running in Production

### Option 1: Using Gunicorn (Recommended)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Option 2: Using uWSGI
```bash
pip install uwsgi
uwsgi --http 0.0.0.0:5000 --module app:app --processes 4
```

### Option 3: Behind Nginx
Configure Nginx as a reverse proxy to your Flask app.

## Environment Setup

### Development
```bash
export FLASK_ENV=development
flask run --debug
```

### Production
```bash
export FLASK_ENV=production
gunicorn app:app
```

## Migrating Your Data

If you have existing data in your PHP/XAMPP MySQL database:

1. **The data is already compatible!** The Python version uses the same database schema.
2. Just make sure your `.env` points to the correct database.
3. No data migration needed.

## Templates

Templates are now in `templates/` directory using **Jinja2** syntax:

**Old PHP:**
```php
<?php if ($user): ?>
    <p>Welcome <?php echo htmlspecialchars($user['username']); ?></p>
<?php endif; ?>
```

**New Jinja2:**
```jinja2
{% if user %}
    <p>Welcome {{ user.username }}</p>
{% endif %}
```

## Common Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py

# Run development server
python app.py

# Run with debug mode
flask run --debug

# Database migrations (if needed)
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Deactivate virtual environment
deactivate
```

## Troubleshooting

### Port Already in Use
If port 5000 is busy:
```bash
flask run --port 8000
```

### Database Connection Error
- Check if MySQL is running
- Verify `.env` database credentials
- Test connection: `mysql -u root -p sia_fitfuel`

### Import Errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Template Not Found
- Ensure templates are in `templates/` directory
- Check template path in route functions

## Migration Checklist

- [x] ✅ All routes converted (auth, main, shop, cart, profile, admin)
- [x] ✅ Database models created (SQLAlchemy ORM)
- [x] ✅ Configuration system (.env support)
- [x] ✅ Authentication system (Flask-Login)
- [x] ✅ Session management
- [x] ✅ File uploads handling
- [ ] ⏳ Complete all templates (you'll need to convert remaining PHP templates)
- [ ] ⏳ Google OAuth integration (configure in `.env`)
- [ ] ⏳ PayPal integration (configure in `.env`)
- [ ] ⏳ Email functionality (password reset)

## Need Help?

### Documentation
- Flask: https://flask.palletsprojects.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Flask-Login: https://flask-login.readthedocs.io/

### Default Admin Access
- **URL**: http://localhost:5000/login
- **Username**: admin
- **Password**: admin123
- **⚠️ CHANGE THIS IN PRODUCTION!**

## Benefits of Python/Flask

1. **Clean URLs**: No more `.php` extensions
2. **ORM**: SQLAlchemy makes database queries easier and safer
3. **Modern Framework**: Built-in security features
4. **Package Management**: pip makes dependency management simple
5. **Python Ecosystem**: Access to thousands of Python libraries
6. **Better Performance**: Can scale with Gunicorn, uWSGI, etc.
7. **Cleaner Code**: Separation of concerns (routes, models, templates)

## Next Steps

1. Test all functionality
2. Convert remaining PHP templates to Jinja2
3. Configure Google OAuth and PayPal
4. Set up email for password reset
5. Update static file references
6. Test on production server
7. Set up automated backups
8. Configure SSL/HTTPS

---

**Note**: Keep your XAMPP MySQL running, or install standalone MySQL. The Python app only replaces PHP/Apache, not the database!

