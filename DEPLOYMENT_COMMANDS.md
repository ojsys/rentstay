# RentStay - Deployment Quick Reference Commands

Essential commands for deploying and maintaining RentStay on cPanel.

---

## SSH Connection

```bash
# Connect to cPanel via SSH
ssh username@yourdomain.com

# Or with specific port
ssh -p 2222 username@yourdomain.com

# Copy files to server
scp -r backend/ username@yourdomain.com:~/rentstay_backend/

# Sync files (faster, recommended)
rsync -avz --exclude='venv' --exclude='*.pyc' backend/ username@yourdomain.com:~/rentstay_backend/
```

---

## Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Deactivate
deactivate

# Install requirements
pip install -r requirements.txt

# Upgrade pip
pip install --upgrade pip

# Freeze installed packages
pip freeze > requirements.txt
```

---

## Django Management

### Migrations

```bash
# Make migrations
python manage.py makemigrations

# Show migration SQL
python manage.py sqlmigrate app_name migration_number

# Apply migrations
python manage.py migrate

# Show migrations status
python manage.py showmigrations

# Rollback migration
python manage.py migrate app_name previous_migration_name
```

### Database

```bash
# Open Django shell
python manage.py shell

# Open database shell
python manage.py dbshell

# Create superuser
python manage.py createsuperuser

# Change user password
python manage.py changepassword username
```

### Static Files

```bash
# Collect static files
python manage.py collectstatic

# Collect without prompts
python manage.py collectstatic --noinput

# Clear collected static files
python manage.py collectstatic --clear
```

### Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test users

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

---

## Database Operations

### MySQL

```bash
# Connect to database
mysql -u username_rentadmin -p username_rentstay

# Backup database
mysqldump -u username_rentadmin -p username_rentstay > backup.sql

# Restore database
mysql -u username_rentadmin -p username_rentstay < backup.sql

# Show databases
mysql -u root -p -e "SHOW DATABASES;"

# Show tables
mysql -u username_rentadmin -p username_rentstay -e "SHOW TABLES;"
```

### Inside MySQL shell

```sql
-- Show all databases
SHOW DATABASES;

-- Use database
USE username_rentstay;

-- Show tables
SHOW TABLES;

-- Describe table structure
DESCRIBE users_user;

-- Count records
SELECT COUNT(*) FROM users_user;
SELECT COUNT(*) FROM properties_property;

-- Show recent users
SELECT id, email, user_type, created_at FROM users_user ORDER BY created_at DESC LIMIT 10;

-- Show recent properties
SELECT id, title, rent_amount, status FROM properties_property ORDER BY created_at DESC LIMIT 10;

-- Exit
EXIT;
```

---

## File Operations

### Permissions

```bash
# Set directory permissions
chmod 755 rentstay_backend/
chmod 755 media/
chmod 755 staticfiles/

# Set file permissions
chmod 644 passenger_wsgi.py
chmod 644 .env

# Recursive permissions
chmod -R 755 staticfiles/
```

### File Management

```bash
# List files with details
ls -la

# Show disk usage
du -sh *

# Show free space
df -h

# Find files
find . -name "*.py"

# Search in files
grep -r "search_term" .

# View file contents
cat filename
less filename
head -n 20 filename
tail -n 20 filename

# Edit file
nano filename
vim filename

# Create directory
mkdir dirname

# Remove files/directories
rm filename
rm -rf dirname/
```

### Compress/Extract

```bash
# Create tar.gz archive
tar -czf backup.tar.gz directory/

# Extract tar.gz archive
tar -xzf backup.tar.gz

# Create zip archive
zip -r backup.zip directory/

# Extract zip archive
unzip backup.zip
```

---

## Application Control

### Restart Application

```bash
# Restart Passenger application
touch ~/rentstay_backend/passenger_wsgi.py

# Alternative
mkdir -p tmp
touch tmp/restart.txt
```

### Check Application Status

```bash
# Check if Python process is running
ps aux | grep python

# Check port usage
netstat -tulpn | grep :8000

# View error logs
tail -f ~/logs/error.log
tail -100 ~/logs/error.log

# View access logs
tail -f ~/logs/access.log
```

---

## Environment Variables

```bash
# Edit .env file
nano ~/rentstay_backend/.env

# View .env file (careful - contains secrets!)
cat ~/rentstay_backend/.env

# Check if variable is set
echo $DJANGO_SETTINGS_MODULE

# Set temporary variable
export DEBUG=False
```

---

## Frontend Build & Deploy

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Upload to server
scp -r dist/* username@yourdomain.com:~/public_html/
```

---

## Monitoring & Logs

### View Logs

```bash
# Real-time error log
tail -f ~/logs/error.log

# Last 100 lines of error log
tail -100 ~/logs/error.log

# Search in logs
grep "ERROR" ~/logs/error.log
grep "500" ~/logs/access.log

# Django application logs (if configured)
tail -f ~/rentstay_backend/logs/django.log
```

### System Monitoring

```bash
# CPU and memory usage
top

# More user-friendly
htop

# Disk usage
df -h

# Memory usage
free -h

# Network connections
netstat -tulpn

# Process list
ps aux
```

---

## Backup Commands

### Database Backup

```bash
# Create backup
mysqldump -u username_rentadmin -p username_rentstay > ~/backups/db_$(date +%Y%m%d_%H%M%S).sql

# With gzip compression
mysqldump -u username_rentadmin -p username_rentstay | gzip > ~/backups/db_$(date +%Y%m%d).sql.gz

# Restore from backup
mysql -u username_rentadmin -p username_rentstay < ~/backups/db_20250111.sql

# Restore from compressed
gunzip < ~/backups/db_20250111.sql.gz | mysql -u username_rentadmin -p username_rentstay
```

### Files Backup

```bash
# Backup media files
tar -czf ~/backups/media_$(date +%Y%m%d).tar.gz ~/rentstay_backend/media/

# Backup entire application
tar -czf ~/backups/rentstay_$(date +%Y%m%d).tar.gz ~/rentstay_backend/ --exclude='venv' --exclude='*.pyc'

# Download backup to local machine
scp username@yourdomain.com:~/backups/db_20250111.sql ~/local_backups/
```

---

## Cron Jobs

### Create Backup Cron Job

```bash
# Edit crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * mysqldump -u username_rentadmin -pYOUR_PASSWORD username_rentstay > ~/backups/db_$(date +\%Y\%m\%d).sql 2>&1

# Weekly cleanup old backups (keep last 30 days)
0 3 * * 0 find ~/backups/ -name "db_*.sql" -mtime +30 -delete

# List cron jobs
crontab -l

# Remove all cron jobs
crontab -r
```

---

## Security

### Generate Strong Password

```bash
# Generate random password
openssl rand -base64 32

# Generate SECRET_KEY for Django
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### SSL Certificate

```bash
# Check SSL certificate expiry
echo | openssl s_client -servername www.myrentstay.com -connect www.myrentstay.com:443 2>/dev/null | openssl x509 -noout -dates

# Test SSL configuration
curl -I https://www.myrentstay.com
```

---

## Testing APIs

### Using curl

```bash
# Test homepage
curl https://www.myrentstay.com

# Test API endpoint
curl https://api.myrentstay.com/api/

# Test with headers
curl -H "Content-Type: application/json" https://api.myrentstay.com/api/properties/

# POST request (register user)
curl -X POST https://api.myrentstay.com/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "User",
    "user_type": "tenant"
  }'

# With authentication
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.myrentstay.com/api/auth/user/
```

---

## Git Operations (If using)

```bash
# Clone repository
git clone https://github.com/yourusername/rentstay.git

# Pull latest changes
git pull origin main

# Check status
git status

# View commit history
git log --oneline -10

# Checkout specific branch
git checkout production

# Stash uncommitted changes
git stash
git stash pop
```

---

## Troubleshooting Commands

### Fix Permissions

```bash
# Fix all permissions
cd ~/rentstay_backend
find . -type f -exec chmod 644 {} \;
find . -type d -exec chmod 755 {} \;
chmod 755 passenger_wsgi.py
chmod -R 755 staticfiles media
```

### Clear Cache

```bash
# Clear Python cache
find . -type d -name "__pycache__" -exec rm -r {} +
find . -type f -name "*.pyc" -delete

# Clear Django cache (if using cache)
python manage.py clear_cache
```

### Reset Database (CAREFUL!)

```bash
# Drop all tables and recreate
python manage.py flush

# Or delete and recreate database
mysql -u root -p -e "DROP DATABASE IF EXISTS username_rentstay;"
mysql -u root -p -e "CREATE DATABASE username_rentstay;"
python manage.py migrate
python manage.py createsuperuser
```

---

## Useful Aliases (Add to ~/.bashrc)

```bash
# Add these to ~/.bashrc
alias rentstay='cd ~/rentstay_backend && source venv/bin/activate'
alias restart='touch ~/rentstay_backend/passenger_wsgi.py'
alias logs='tail -f ~/logs/error.log'
alias backup='mysqldump -u username_rentadmin -p username_rentstay > ~/backups/db_$(date +\%Y\%m\%d).sql'

# Apply aliases
source ~/.bashrc
```

---

## Quick Deployment Script

Save as `deploy.sh`:

```bash
#!/bin/bash

echo "🚀 Deploying RentStay..."

# Navigate to backend
cd ~/rentstay_backend

# Activate virtual environment
source venv/bin/activate

# Pull latest changes (if using git)
# git pull origin main

# Install/update dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart application
touch passenger_wsgi.py

echo "✅ Deployment complete!"
```

Make executable and run:
```bash
chmod +x deploy.sh
./deploy.sh
```

---

## Emergency Rollback

```bash
# Restore database from backup
mysql -u username_rentadmin -p username_rentstay < ~/backups/db_20250110.sql

# Restore files from backup
tar -xzf ~/backups/rentstay_20250110.tar.gz -C ~/

# Restart application
touch ~/rentstay_backend/passenger_wsgi.py
```

---

## Performance Optimization

```bash
# Optimize database tables
mysql -u username_rentadmin -p username_rentstay -e "OPTIMIZE TABLE users_user, properties_property;"

# Check slow queries
mysql -u username_rentadmin -p username_rentstay -e "SHOW FULL PROCESSLIST;"

# Check table sizes
mysql -u username_rentadmin -p username_rentstay -e "
SELECT
  table_name AS 'Table',
  ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Size (MB)'
FROM information_schema.TABLES
WHERE table_schema = 'username_rentstay'
ORDER BY (data_length + index_length) DESC;
"
```

---

## Useful One-Liners

```bash
# Count Python files
find . -name "*.py" | wc -l

# Find largest files
du -ah . | sort -rh | head -20

# Check Python version
python3 --version

# Check Django version
python -c "import django; print(django.get_version())"

# Test database connection
python manage.py migrate --check

# Count database records
python manage.py shell -c "from users.models import User; print(User.objects.count())"

# List all Django commands
python manage.py help

# Check for security issues
python manage.py check --deploy
```

---

**Keep this file handy during deployment and maintenance!**

Most commonly used:
1. `touch passenger_wsgi.py` - Restart app
2. `tail -f ~/logs/error.log` - View errors
3. `python manage.py migrate` - Update database
4. `python manage.py collectstatic` - Update static files

---

💡 **Pro Tip:** Bookmark this file and keep it open in a terminal window during deployment!
