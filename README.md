# FitFuel - Python/Flask E-Commerce Platform

Welcome to the **Python version** of FitFuel! Your PHP/XAMPP application has been successfully migrated to Python with Flask framework.

## 🚀 Quick Start

### 1. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate   # On Windows

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file (you can copy from `.env.example`):

```env
SECRET_KEY=change-this-to-a-random-secret-key
DB_HOST=127.0.0.1
DB_NAME=sia_fitfuel
DB_USER=root
DB_PASSWORD=
```

### 3. Initialize Database

```bash
# Create tables and seed initial data
python init_db.py
```

### 4. Run the Application

```bash
# Start Flask development server
python app.py
```

Visit: **http://localhost:5000**

## 📝 Default Credentials

After running `init_db.py`, you can login with:

- **Admin**: username=`admin`, password=`admin123`
- **Customer**: username=`customer`, password=`customer123`

**⚠️ IMPORTANT**: Change these passwords immediately in production!

## 🗂️ Project Structure

```
fitfuel_Integgg/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models (SQLAlchemy)
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── routes/                # Application routes
│   ├── auth.py           # Authentication (login, register, logout)
│   ├── main.py           # Homepage and main routes
│   ├── shop.py           # Shop and product listing
│   ├── cart.py           # Shopping cart
│   ├── profile.py        # User profile and orders
│   └── admin.py          # Admin panel
├── templates/             # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   └── registration.html
├── static/                # Static files (CSS, JS, images)
│   ├── css/
│   ├── JS/
│   └── img/
└── uploads/               # User uploaded files
```

## 🔄 Key Changes from PHP

| Feature | PHP/XAMPP | Python/Flask |
|---------|-----------|--------------|
| **Web Server** | Apache | Flask/Gunicorn |
| **Database Access** | PDO | SQLAlchemy ORM |
| **Templates** | PHP | Jinja2 |
| **URL Format** | `/page.php` | `/page` |
| **Session** | `$_SESSION` | Flask sessions |
| **Authentication** | Custom | Flask-Login |

## 📚 Features

✅ **User Authentication**
- Login & Registration
- Password hashing (bcrypt)
- Session management
- Google OAuth support (configurable)

✅ **E-Commerce Functionality**
- Product catalog with categories
- Shopping cart
- Checkout process
- Order management
- Wishlist

✅ **Admin Panel**
- Dashboard with statistics
- Product management (CRUD)
- Order management
- User management
- Inventory tracking
- Content Management System (CMS)
- Audit logs

✅ **User Features**
- Profile management
- Order history
- Multiple shipping addresses
- Password change

## 🛠️ Development Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run development server
python app.py

# Run with Flask CLI
flask run

# Run with debug mode
flask run --debug

# Run on custom port
flask run --port 8000

# Database migrations (if needed)
flask db init
flask db migrate -m "Your migration message"
flask db upgrade
```

## 🚀 Production Deployment

### Using Gunicorn

```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 worker processes
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🗄️ Database

The Python version uses the **same MySQL database schema** as your PHP version. You can:

1. Keep using XAMPP's MySQL server
2. Install standalone MySQL
3. Use any MySQL-compatible database

**Connection String Format:**
```
mysql+pymysql://username:password@host:port/database_name
```

## 🔧 Configuration

Key configuration options in `.env`:

```env
# Flask
SECRET_KEY=your-secret-key
FLASK_ENV=development  # or 'production'

# Database
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=sia_fitfuel
DB_USER=root
DB_PASSWORD=

# Upload Settings
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216  # 16MB

# Email (for password reset)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret

# PayPal
PAYPAL_MODE=sandbox  # or 'live'
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret
```

## 📖 API Endpoints

### Public Routes
- `GET /` - Homepage
- `GET /shop` - Product listing
- `GET /product/<id>` - Product details
- `GET /login` - Login page
- `POST /login` - Login submission
- `GET /registration` - Registration page
- `POST /registration` - Registration submission

### Authenticated Routes
- `GET /cart` - View cart
- `POST /add-to-cart` - Add item to cart
- `GET /checkout` - Checkout page
- `POST /process-checkout` - Process order
- `GET /profile` - User profile
- `GET /my-orders` - Order history

### Admin Routes (requires admin role)
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/products` - Product management
- `GET /admin/orders` - Order management
- `GET /admin/users` - User management
- `GET /admin/inventory` - Inventory management
- `GET /admin/content` - Content management

## 🔐 Security Features

- Password hashing with bcrypt
- CSRF protection (Flask-WTF)
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection (Jinja2 auto-escaping)
- Secure session cookies
- File upload validation

## 📦 Static Files

Static files (CSS, JS, images) are served from:
- `css/` → CSS stylesheets
- `JS/` → JavaScript files
- `img/` → Images and graphics
- `uploads/` → User uploaded content

Access in templates:
```jinja2
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
<script src="{{ url_for('static', filename='JS/main.js') }}"></script>
<img src="{{ url_for('static', filename='img/logo.png') }}">
```

## 🐛 Troubleshooting

### Port 5000 Already in Use
```bash
# Use a different port
flask run --port 8000
```

### Database Connection Failed
- Check if MySQL is running
- Verify credentials in `.env`
- Test: `mysql -u root -p sia_fitfuel`

### ModuleNotFoundError
```bash
# Ensure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### Template Not Found
- Templates must be in `templates/` directory
- Check template name in route functions

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Flask-Login](https://flask-login.readthedocs.io/)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)

## 📝 Migration Guide

For detailed migration information, see [PYTHON_MIGRATION_GUIDE.md](PYTHON_MIGRATION_GUIDE.md)

## 🤝 Support

If you encounter any issues during migration or setup:
1. Check the migration guide
2. Review Flask documentation
3. Check database connection
4. Verify Python version (3.8+)

## 📄 License

[Your License Here]

---

**Ready to get started?**

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python init_db.py
python app.py
```

Then visit: **http://localhost:5000** 🎉

