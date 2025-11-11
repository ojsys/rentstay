# RentStay - Complete cPanel Deployment Guide

This guide will walk you through deploying the RentStay application to cPanel hosting step-by-step.

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Phase 1: Prepare Your Files](#phase-1-prepare-your-files)
3. [Phase 2: Setup cPanel Environment](#phase-2-setup-cpanel-environment)
4. [Phase 3: Upload Backend](#phase-3-upload-backend)
5. [Phase 4: Configure Database](#phase-4-configure-database)
6. [Phase 5: Setup Python Application](#phase-5-setup-python-application)
7. [Phase 6: Configure Environment Variables](#phase-6-configure-environment-variables)
8. [Phase 7: Run Migrations](#phase-7-run-migrations)
9. [Phase 8: Deploy Frontend](#phase-8-deploy-frontend)
10. [Phase 9: SSL & Domain Configuration](#phase-9-ssl--domain-configuration)
11. [Phase 10: Testing & Verification](#phase-10-testing--verification)
12. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### What You Need Before Starting

**Hosting Requirements:**
- cPanel hosting account with:
  - Python 3.8+ support
  - SSH access (recommended)
  - MySQL or PostgreSQL database
  - At least 1GB disk space
  - SSL certificate support

**Local Requirements:**
- Your domain name (e.g., www.myrentstay.com)
- FTP/SFTP client (FileZilla recommended)
- SSH client (Terminal, PuTTY)
- Code editor (VS Code)

**Account Credentials:**
- Paystack API keys (test or live)
- cPanel login credentials
- Domain DNS access
- Email account for notifications

**Time Required:** 2-4 hours for first deployment

---

## Phase 1: Prepare Your Files

### Step 1.1: Build Frontend Locally

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies if not already installed
npm install

# Create production build
npm run build

# This creates a 'dist' folder with optimized files
```

**Expected Output:** `frontend/dist/` folder containing:
- `index.html`
- `assets/` folder with JS and CSS files

### Step 1.2: Prepare Backend for Production

1. **Update Django Settings:**

Edit `backend/config/settings.py`:

```python
# Set to False for production
DEBUG = False

# Add your domains
ALLOWED_HOSTS = [
    'www.myrentstay.com',
    'myrentstay.com',
    'api.myrentstay.com',
    'your-cpanel-domain.com',
]

# Static files configuration
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Media files configuration
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

2. **Test Locally First:**

```bash
cd backend

# Activate virtual environment
source venv/bin/activate

# Test with production settings
DEBUG=False python manage.py runserver

# Ensure no errors
```

### Step 1.3: Create Compressed Archive

```bash
# From project root
cd backend

# Create a clean archive (exclude unnecessary files)
tar -czf rentstay-backend.tar.gz \
  --exclude='venv' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.git' \
  --exclude='db.sqlite3' \
  --exclude='media/*' \
  .

# This creates rentstay-backend.tar.gz
```

---

## Phase 2: Setup cPanel Environment

### Step 2.1: Access cPanel

1. Login to your cPanel at: `https://yourdomain.com:2083`
2. Or: `https://server-ip:2083`

### Step 2.2: Setup Python App (If Available)

Look for "Setup Python App" or "Python Selector" in cPanel:

**If Available:**
1. Click "Setup Python App"
2. Click "Create Application"
3. Configure:
   - **Python version:** 3.8 or higher (choose latest available)
   - **Application root:** `/home/username/rentstay_backend`
   - **Application URL:** Choose subdomain or main domain
   - **Application startup file:** `passenger_wsgi.py`
   - **Application Entry point:** `application`

**If Not Available:**
- You'll need to configure via SSH and `.htaccess`
- Continue to next steps

### Step 2.3: Setup Subdomain (Recommended)

Create a subdomain for your API:

1. Go to **Domains** or **Subdomains**
2. Create subdomain: `api.myrentstay.com`
3. Document root: `/home/username/public_html/api`
4. Save

### Step 2.4: Enable SSH Access

1. Search for "SSH Access" or "Terminal" in cPanel
2. If not enabled, contact your hosting provider
3. Generate SSH key pair (optional but recommended)

---

## Phase 3: Upload Backend

### Option A: Using cPanel File Manager (Easiest)

1. **Login to cPanel File Manager**
2. **Navigate to home directory** (`/home/username/`)
3. **Create directory:** `rentstay_backend`
4. **Enter the directory**
5. **Upload compressed file:**
   - Click "Upload"
   - Select `rentstay-backend.tar.gz`
   - Wait for upload to complete
6. **Extract files:**
   - Right-click on `rentstay-backend.tar.gz`
   - Click "Extract"
   - Confirm extraction
   - Delete the `.tar.gz` file after extraction

### Option B: Using FTP/SFTP (Recommended)

**Using FileZilla:**

1. **Connect to server:**
   - Host: `ftp.yourdomain.com` or `yourdomain.com`
   - Username: Your cPanel username
   - Password: Your cPanel password
   - Port: 21 (FTP) or 22 (SFTP)

2. **Upload files:**
   - Navigate to `/home/username/`
   - Create folder: `rentstay_backend`
   - Upload all backend files to this folder

### Option C: Using SSH (Fastest)

```bash
# From your local machine
cd /path/to/your/project/backend

# Upload via SCP
scp -r . username@yourdomain.com:~/rentstay_backend/

# Or use rsync (faster, skips unchanged files)
rsync -avz --exclude='venv' --exclude='*.pyc' \
  . username@yourdomain.com:~/rentstay_backend/
```

---

## Phase 4: Configure Database

### Step 4.1: Create Database

1. **In cPanel, go to "MySQL Databases"**

2. **Create Database:**
   - Database name: `username_rentstay` (cPanel adds prefix automatically)
   - Click "Create Database"

3. **Create Database User:**
   - Username: `username_rentadmin`
   - Password: Generate strong password (save it!)
   - Click "Create User"

4. **Grant Privileges:**
   - Select User: `username_rentadmin`
   - Select Database: `username_rentstay`
   - Grant ALL PRIVILEGES
   - Click "Make Changes"

5. **Note Down Credentials:**
   ```
   Database Name: username_rentstay
   Database User: username_rentadmin
   Database Password: [your generated password]
   Database Host: localhost
   Database Port: 3306
   ```

### Step 4.2: For PostgreSQL (If Available)

1. Go to "PostgreSQL Databases"
2. Follow similar steps as MySQL
3. Note: PostgreSQL is less common on shared hosting

**Alternative: Use MySQL instead**
- Most cPanel hosting supports MySQL out of the box
- Update your Django settings to use MySQL

---

## Phase 5: Setup Python Application

### Step 5.1: Connect via SSH

```bash
# From your local machine
ssh username@yourdomain.com

# You should see your home directory
pwd
# Output: /home/username
```

### Step 5.2: Navigate to Backend Directory

```bash
cd ~/rentstay_backend
ls -la
```

### Step 5.3: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Or if python3 is not available
python -m venv venv

# Activate virtual environment
source venv/bin/activate

# Your prompt should change to show (venv)
```

### Step 5.4: Upgrade pip

```bash
pip install --upgrade pip
```

### Step 5.5: Install Dependencies

```bash
# Install all requirements
pip install -r requirements.txt

# This may take 5-10 minutes
# Watch for any errors
```

**Common Issues:**
- If `psycopg2` fails: `pip install psycopg2-binary` (for PostgreSQL)
- If `mysqlclient` fails: Install MySQL development headers first

**For MySQL support:**
```bash
pip install mysqlclient
# If fails, try:
pip install pymysql
```

---

## Phase 6: Configure Environment Variables

### Step 6.1: Create Production .env File

```bash
# In SSH, navigate to backend
cd ~/rentstay_backend

# Create .env file
nano .env
```

### Step 6.2: Add Configuration

Paste this configuration (update with your actual values):

```bash
# Django Settings
SECRET_KEY=your-strong-secret-key-here-change-this-now
DEBUG=False
ALLOWED_HOSTS=www.myrentstay.com,myrentstay.com,api.myrentstay.com,yourdomain.com

# Database Configuration (MySQL)
DB_ENGINE=django.db.backends.mysql
DB_NAME=username_rentstay
DB_USER=username_rentadmin
DB_PASSWORD=your_database_password_here
DB_HOST=localhost
DB_PORT=3306

# For PostgreSQL (if using)
# DB_ENGINE=django.db.backends.postgresql
# DB_PORT=5432

# Paystack Configuration
PAYSTACK_SECRET_KEY=sk_live_your_live_secret_key
PAYSTACK_PUBLIC_KEY=pk_live_your_live_public_key

# Email Configuration (Gmail example)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=no-reply@myrentstay.com

# Frontend URL
FRONTEND_URL=https://www.myrentstay.com

# Business Settings
CAUTION_FEE_PERCENTAGE=10
INVESTMENT_INTEREST_RATE=5

# Security Settings
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_TYPE_NOSNIFF=True
```

**Save and Exit:**
- Press `CTRL + X`
- Press `Y` to confirm
- Press `Enter`

### Step 6.3: Generate Strong SECRET_KEY

```bash
# In Python shell
python3 << EOF
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
EOF
```

Copy the output and update SECRET_KEY in your .env file.

---

## Phase 7: Run Migrations

### Step 7.1: Prepare Static Files Directories

```bash
cd ~/rentstay_backend

# Create directories
mkdir -p media staticfiles

# Set permissions
chmod 755 media staticfiles
```

### Step 7.2: Run Database Migrations

```bash
# Activate virtual environment if not already
source venv/bin/activate

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Should see output like:
# Running migrations:
#   Applying contenttypes.0001_initial... OK
#   Applying auth.0001_initial... OK
#   ... [more lines]
```

### Step 7.3: Create Superuser

```bash
python manage.py createsuperuser

# Follow prompts:
# Email: admin@myrentstay.com
# Password: [strong password]
# Password (again): [same password]
```

### Step 7.4: Collect Static Files

```bash
python manage.py collectstatic --noinput

# Should see:
# X static files copied to '/home/username/rentstay_backend/staticfiles'
```

---

## Phase 8: Deploy Frontend

### Method 1: Same Domain (Recommended)

**Deploy frontend to main domain, backend to subdomain**

#### Step 8.1: Upload Frontend Files

1. **Using cPanel File Manager:**
   - Navigate to `/home/username/public_html/`
   - Upload all files from `frontend/dist/` folder
   - Contents should include: `index.html`, `assets/` folder

2. **Using FTP:**
   - Connect via FileZilla
   - Navigate to `public_html` folder
   - Upload contents of `dist/` folder

3. **Using SSH/SCP:**
   ```bash
   # From local machine
   cd frontend/dist
   scp -r * username@yourdomain.com:~/public_html/
   ```

#### Step 8.2: Configure Frontend Environment

1. **Update API URL in built files (if needed):**

The build process should have already embedded the correct API URL from your `.env` file.

If you need to change it post-build:

```bash
# In SSH
cd ~/public_html/assets

# Find and edit the main JS file
# Search for old API URL and replace
sed -i 's|http://localhost:8000/api|https://api.myrentstay.com/api|g' *.js
```

### Method 2: Deploy Frontend to Netlify/Vercel

If cPanel doesn't support modern frontend frameworks well:

#### Using Netlify:

1. **Build locally:**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy to Netlify:**
   - Go to [netlify.com](https://netlify.com)
   - Drag and drop `dist` folder
   - Set environment variables:
     - `VITE_API_URL`: https://api.myrentstay.com/api
     - `VITE_PAYSTACK_PUBLIC_KEY`: your_public_key
     - `VITE_APP_NAME`: RentStay
     - `VITE_APP_URL`: https://www.myrentstay.com

3. **Configure Custom Domain:**
   - Go to Domain Settings
   - Add: www.myrentstay.com
   - Update DNS as instructed

---

## Phase 9: SSL & Domain Configuration

### Step 9.1: Install SSL Certificate

1. **In cPanel, go to "SSL/TLS"**
2. **Click "Manage SSL Sites"** or **"Let's Encrypt SSL"**
3. **Select domains:**
   - www.myrentstay.com
   - myrentstay.com
   - api.myrentstay.com
4. **Install Certificate**
5. **Enable "Force HTTPS Redirect"**

### Step 9.2: Configure .htaccess for Frontend

Create/edit `.htaccess` in `public_html`:

```bash
cd ~/public_html
nano .htaccess
```

Add this configuration:

```apache
# Force HTTPS
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# Remove www (optional)
RewriteCond %{HTTP_HOST} ^www\.(.+)$ [NC]
RewriteRule ^ https://%1%{REQUEST_URI} [R=301,L]

# React Router Support
RewriteBase /
RewriteRule ^index\.html$ - [L]
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule . /index.html [L]

# Security Headers
<IfModule mod_headers.c>
    Header set X-Content-Type-Options "nosniff"
    Header set X-Frame-Options "SAMEORIGIN"
    Header set X-XSS-Protection "1; mode=block"
    Header set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>

# Gzip Compression
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/plain text/xml text/css
    AddOutputFilterByType DEFLATE text/javascript application/javascript application/x-javascript
    AddOutputFilterByType DEFLATE application/json
</IfModule>

# Cache Control
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 year"
    ExpiresByType image/jpeg "access plus 1 year"
    ExpiresByType image/gif "access plus 1 year"
    ExpiresByType image/png "access plus 1 year"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>
```

### Step 9.3: Configure Backend WSGI

Verify `passenger_wsgi.py` exists in `~/rentstay_backend/`:

```python
import os
import sys

# Add project directory to path
sys.path.insert(0, os.path.dirname(__file__))

# Activate virtual environment
INTERP = os.path.join(os.path.dirname(__file__), 'venv', 'bin', 'python')
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Import Django application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### Step 9.4: Configure Backend .htaccess

Create `.htaccess` in `~/public_html/api/`:

```apache
# Passenger Configuration
PassengerEnabled on
PassengerPython /home/username/rentstay_backend/venv/bin/python
PassengerAppRoot /home/username/rentstay_backend
PassengerStartupFile passenger_wsgi.py

# Force HTTPS
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# CORS Headers (if needed)
<IfModule mod_headers.c>
    Header set Access-Control-Allow-Origin "https://www.myrentstay.com"
    Header set Access-Control-Allow-Methods "GET, POST, PUT, PATCH, DELETE, OPTIONS"
    Header set Access-Control-Allow-Headers "Content-Type, Authorization"
    Header set Access-Control-Allow-Credentials "true"
</IfModule>
```

**Important:** Replace `/home/username/` with your actual cPanel username.

---

## Phase 10: Testing & Verification

### Step 10.1: Test Backend API

```bash
# Test from SSH
curl https://api.myrentstay.com/api/

# Should return API response (not 404)
```

### Step 10.2: Test Admin Panel

1. Visit: https://api.myrentstay.com/admin/
2. Login with superuser credentials
3. Verify all models are visible
4. Check static files load correctly

### Step 10.3: Test Frontend

1. Visit: https://www.myrentstay.com
2. Should load homepage correctly
3. Check navigation works
4. Test search functionality

### Step 10.4: Test Complete Flow

1. **Register New User:**
   - Go to Register page
   - Create tenant account
   - Check email for confirmation (if configured)

2. **Login:**
   - Login with new account
   - Should redirect to dashboard

3. **Browse Properties:**
   - Visit properties page
   - Test search and filters

4. **Check API Documentation:**
   - Visit: https://api.myrentstay.com/api/docs/
   - All endpoints should be visible

### Step 10.5: Test Database Connection

```bash
# In SSH
cd ~/rentstay_backend
source venv/bin/activate

python manage.py dbshell
```

Should connect to database without errors.

### Step 10.6: Check Logs

```bash
# Check Django logs
tail -f ~/rentstay_backend/logs/*.log

# Check Passenger logs (if available)
tail -f ~/logs/*.log
```

---

## Troubleshooting

### Issue: 500 Internal Server Error

**Possible Causes:**
1. Incorrect file permissions
2. Python path issues
3. Missing dependencies
4. Database connection error

**Solutions:**

```bash
# Check passenger_wsgi.py exists
ls ~/rentstay_backend/passenger_wsgi.py

# Check permissions
chmod 755 ~/rentstay_backend
chmod 644 ~/rentstay_backend/passenger_wsgi.py

# Restart application
touch ~/rentstay_backend/passenger_wsgi.py

# Check error logs
tail -100 ~/logs/error.log
```

### Issue: Static Files Not Loading

```bash
# Recollect static files
cd ~/rentstay_backend
source venv/bin/activate
python manage.py collectstatic --noinput

# Check permissions
chmod -R 755 staticfiles/
```

### Issue: Database Connection Failed

1. **Verify database credentials:**
   ```bash
   nano ~/rentstay_backend/.env
   ```

2. **Test connection:**
   ```bash
   mysql -u username_rentadmin -p username_rentstay
   # Enter password when prompted
   ```

3. **Check database exists:**
   ```sql
   SHOW DATABASES;
   SHOW TABLES;
   ```

### Issue: Module Not Found Errors

```bash
# Reinstall requirements
cd ~/rentstay_backend
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### Issue: CORS Errors

Update CORS settings in `backend/config/settings.py`:

```python
CORS_ALLOWED_ORIGINS = [
    "https://www.myrentstay.com",
    "https://myrentstay.com",
]

CORS_ALLOW_CREDENTIALS = True
```

Then restart:
```bash
touch ~/rentstay_backend/passenger_wsgi.py
```

### Issue: Frontend Shows Wrong API URL

```bash
# Check build was created with correct environment
cd frontend
cat .env

# Rebuild with production settings
npm run build

# Re-upload dist files
```

---

## Post-Deployment Checklist

- [ ] Backend accessible at https://api.myrentstay.com
- [ ] Frontend accessible at https://www.myrentstay.com
- [ ] SSL certificate installed and HTTPS working
- [ ] Admin panel accessible and functional
- [ ] API documentation visible at /api/docs/
- [ ] User registration works
- [ ] User login works
- [ ] Properties can be created
- [ ] Properties can be listed
- [ ] Search and filters work
- [ ] Database backups configured
- [ ] Email sending configured and tested
- [ ] Paystack payment integration tested
- [ ] All static files loading correctly
- [ ] No console errors in browser
- [ ] Mobile responsiveness working
- [ ] Domain DNS configured correctly

---

## Maintenance

### Daily Backups

Create cron job for database backups:

```bash
# In cPanel, go to "Cron Jobs"
# Add daily backup at 2 AM:

0 2 * * * mysqldump -u username_rentadmin -pYOUR_PASSWORD username_rentstay > ~/backups/db_$(date +\%Y\%m\%d).sql
```

### Monitor Error Logs

```bash
# Check regularly
tail -f ~/logs/error.log
```

### Update Dependencies

```bash
# Monthly or when security updates available
cd ~/rentstay_backend
source venv/bin/activate
pip install --upgrade -r requirements.txt

# Restart application
touch passenger_wsgi.py
```

---

## Security Best Practices

1. **Never commit .env files to git**
2. **Use strong database passwords**
3. **Keep DEBUG=False in production**
4. **Regularly update dependencies**
5. **Monitor access logs for suspicious activity**
6. **Enable fail2ban if available**
7. **Use HTTPS only**
8. **Keep backups off-site**

---

## Support Resources

- **Django Documentation:** https://docs.djangoproject.com/
- **cPanel Documentation:** https://docs.cpanel.net/
- **Paystack Docs:** https://paystack.com/docs
- **Hosting Support:** Contact your hosting provider

---

## Estimated Costs

- **Domain:** $10-15/year
- **cPanel Hosting:** $5-20/month
- **SSL Certificate:** Free (Let's Encrypt) or $50-200/year
- **Total:** ~$100-300/year

---

**Congratulations! Your RentStay application is now live! 🎉**

Visit https://www.myrentstay.com to see your deployed application.

For issues or questions, check the troubleshooting section above.
