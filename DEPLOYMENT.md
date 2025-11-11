# RentStay Deployment Guide

## Table of Contents
1. [Backend Deployment (cPanel)](#backend-deployment-cpanel)
2. [Frontend Deployment](#frontend-deployment)
3. [Database Setup](#database-setup)
4. [Environment Variables](#environment-variables)
5. [Post-Deployment](#post-deployment)

---

## Backend Deployment (cPanel)

### Prerequisites
- cPanel hosting account with Python support
- SSH access (recommended)
- MySQL/PostgreSQL database
- Domain/subdomain configured

### Step 1: Prepare cPanel Environment

1. **Login to cPanel**
2. **Setup Python App** (if available)
   - Navigate to "Setup Python App"
   - Create new application
   - Python version: 3.8 or higher
   - Application root: `/home/username/rentstay_backend`
   - Application URL: `api.yourdomain.com` or `/api`

3. **Create Database**
   - Go to MySQL Databases
   - Create database: `username_rentstay`
   - Create user with strong password
   - Grant all privileges to user

### Step 2: Upload Backend Files

**Option A: Using File Manager**
1. Compress backend folder locally
2. Upload via cPanel File Manager
3. Extract in desired location

**Option B: Using Git (Recommended)**
```bash
# SSH into your server
ssh username@yourdomain.com

# Navigate to application directory
cd ~/rentstay_backend

# Clone repository
git clone your-repository-url .

# Or upload files via FTP/SFTP
```

### Step 3: Setup Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create `.env` file in backend root:

```bash
# Django Settings
SECRET_KEY=your-production-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com,www.yourdomain.com

# Database (PostgreSQL recommended for production)
DB_ENGINE=django.db.backends.postgresql
DB_NAME=username_rentstay
DB_USER=db_username
DB_PASSWORD=db_password
DB_HOST=localhost
DB_PORT=5432

# Paystack
PAYSTACK_SECRET_KEY=your_paystack_secret_key
PAYSTACK_PUBLIC_KEY=your_paystack_public_key

# Email (Gmail example)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password

# Frontend URL
FRONTEND_URL=https://yourdomain.com

# Business Settings
CAUTION_FEE_PERCENTAGE=10
INVESTMENT_INTEREST_RATE=5
```

### Step 5: Database Migration

```bash
# Activate virtual environment
source venv/bin/activate

# Create database tables
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

### Step 6: Configure Passenger WSGI

Ensure `passenger_wsgi.py` is in your backend root directory (already created).

Update cPanel Python app configuration:
- Application startup file: `passenger_wsgi.py`
- Application Entry point: `application`

### Step 7: Restart Application

```bash
# In cPanel Python App interface, click "Restart"
# Or touch passenger_wsgi.py to trigger restart
touch ~/rentstay_backend/passenger_wsgi.py
```

---

## Frontend Deployment

### Option 1: Static Hosting (Netlify/Vercel - Recommended)

**Using Netlify:**

1. **Build the app locally:**
```bash
cd frontend
npm run build
```

2. **Deploy:**
   - Drag and drop `dist` folder to Netlify
   - Or connect Git repository for auto-deployment

3. **Configure Environment Variables** in Netlify:
   - `VITE_API_URL`: https://api.yourdomain.com/api
   - `VITE_PAYSTACK_PUBLIC_KEY`: your_public_key

**Using Vercel:**
```bash
cd frontend
npm install -g vercel
vercel --prod
```

### Option 2: cPanel Static Hosting

1. **Build the app:**
```bash
cd frontend
npm run build
```

2. **Upload `dist` folder contents to `public_html`** via:
   - cPanel File Manager
   - FTP/SFTP

3. **Create `.htaccess` in `public_html`:**
```apache
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteBase /
  RewriteRule ^index\.html$ - [L]
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule . /index.html [L]
</IfModule>
```

---

## Database Setup

### PostgreSQL (Recommended for Production)

**Create Database:**
```sql
CREATE DATABASE rentstay_db;
CREATE USER rentstay_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE rentstay_db TO rentstay_user;
ALTER ROLE rentstay_user SET client_encoding TO 'utf8';
ALTER ROLE rentstay_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE rentstay_user SET timezone TO 'Africa/Lagos';
```

### MySQL (Alternative)

```sql
CREATE DATABASE rentstay_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rentstay_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON rentstay_db.* TO 'rentstay_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## Environment Variables

### Backend (.env)
See Step 4 in Backend Deployment

### Frontend (.env)
```
VITE_API_URL=https://api.yourdomain.com/api
VITE_PAYSTACK_PUBLIC_KEY=pk_live_xxxxxxxxxxxxx
VITE_APP_NAME=RentStay
VITE_APP_URL=https://yourdomain.com
```

---

## Post-Deployment

### 1. Security Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Use strong `SECRET_KEY`
- [ ] Enable HTTPS/SSL certificate
- [ ] Configure CORS properly
- [ ] Set secure cookie settings
- [ ] Enable firewall
- [ ] Regular backups configured
- [ ] Keep dependencies updated

### 2. Test Critical Paths

```bash
# Test API endpoints
curl https://api.yourdomain.com/api/auth/login/

# Test admin access
# Visit: https://api.yourdomain.com/admin/

# Test API documentation
# Visit: https://api.yourdomain.com/api/docs/
```

### 3. Setup Monitoring

- **Error Logging**: Configure Sentry or similar
- **Uptime Monitoring**: UptimeRobot, Pingdom
- **Performance**: Google Analytics, Plausible

### 4. Backup Strategy

**Database Backups:**
```bash
# PostgreSQL backup
pg_dump -U rentstay_user rentstay_db > backup_$(date +%Y%m%d).sql

# MySQL backup
mysqldump -u rentstay_user -p rentstay_db > backup_$(date +%Y%m%d).sql
```

**Automate with cron:**
```bash
crontab -e

# Add daily backup at 2 AM
0 2 * * * /path/to/backup_script.sh
```

### 5. Setup Email

For production emails, use:
- **SendGrid** (recommended)
- **AWS SES**
- **Mailgun**

Update EMAIL settings in `.env` accordingly.

---

## SSL Certificate

### Let's Encrypt (Free)

Most cPanel hosts support Let's Encrypt:
1. Navigate to SSL/TLS in cPanel
2. Select "Let's Encrypt SSL"
3. Install for your domain
4. Auto-renewal is usually enabled

### Force HTTPS

Add to `.htaccess` in `public_html`:
```apache
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
```

---

## Troubleshooting

### Backend Issues

**500 Internal Server Error:**
- Check error logs in cPanel or `/tmp/`
- Verify virtual environment is activated
- Ensure all dependencies are installed
- Check database connection

**Static files not loading:**
```bash
python manage.py collectstatic --noinput
```

**Database connection errors:**
- Verify credentials in `.env`
- Check database host (usually `localhost`)
- Ensure user has proper permissions

### Frontend Issues

**API calls failing:**
- Check CORS settings in Django
- Verify VITE_API_URL is correct
- Check browser console for errors

**404 on page refresh:**
- Ensure `.htaccess` is properly configured
- Enable mod_rewrite

---

## Scaling Considerations

### When traffic grows:

1. **Database Optimization**
   - Add indexes
   - Use database connection pooling
   - Consider read replicas

2. **Caching**
   - Implement Redis/Memcached
   - Use Django's caching framework

3. **CDN for Static Files**
   - Cloudflare (free tier available)
   - AWS CloudFront

4. **Upgrade Hosting**
   - VPS or dedicated server
   - Consider Docker deployment
   - Load balancing for high traffic

---

## Maintenance

### Regular Tasks

**Weekly:**
- Monitor error logs
- Check disk space
- Review backup integrity

**Monthly:**
- Update dependencies
- Security audit
- Performance review

**Quarterly:**
- Database optimization
- Code review
- User feedback analysis

---

## Support

For deployment issues:
- Check Django logs: `/path/to/app/logs/`
- cPanel error logs
- Contact hosting support for server issues

---

## Quick Reference Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Restart app (cPanel Passenger)
touch passenger_wsgi.py

# View logs
tail -f /tmp/passenger.*.log
```

---

**Deployment Status:**
- Backend: ✅ Ready for cPanel
- Frontend: ✅ Ready for static hosting
- Database: ✅ PostgreSQL/MySQL compatible
- Payments: ✅ Paystack integrated
- Documentation: ✅ Complete

**Estimated Deployment Time:** 2-4 hours (first time)
