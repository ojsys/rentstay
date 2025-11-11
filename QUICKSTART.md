# RentStay - Quick Start Guide

Get RentStay up and running in 10 minutes!

---

## Prerequisites Checklist

- [ ] Python 3.8+ installed (`python3 --version`)
- [ ] Node.js 16+ installed (`node --version`)
- [ ] Git installed (`git --version`)
- [ ] Code editor (VS Code recommended)

---

## 🚀 Quick Setup (Development)

### 1. Clone & Navigate

```bash
cd rentstay
```

---

### 2. Backend Setup (3 minutes)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate

# Create admin user
python manage.py createsuperuser
# Follow prompts (email, password)

# Create necessary directories
mkdir -p media static

# Start server
python manage.py runserver
```

✅ Backend running at: **http://localhost:8000**

---

### 3. Frontend Setup (2 minutes)

**Open a new terminal window:**

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

✅ Frontend running at: **http://localhost:5173**

---

## 🎯 Test It Out!

### Access the Platform

1. **Frontend:** http://localhost:5173
2. **Backend API:** http://localhost:8000/api
3. **Admin Panel:** http://localhost:8000/admin
4. **API Docs:** http://localhost:8000/api/docs

### Quick Test

1. **Register a New User**
   - Go to http://localhost:5173
   - Click "Sign Up"
   - Fill in details
   - Choose "Tenant" or "Landlord"

2. **Login**
   - Use credentials from registration
   - Or use superuser credentials in admin panel

3. **Browse Properties** (when available)
   - Navigate to properties page
   - View listings

---

## 🔧 Configuration (Optional)

### Backend Environment Variables

Create `backend/.env`:

```bash
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# For development, SQLite is used by default
# No database configuration needed

# Paystack (Optional for testing)
PAYSTACK_SECRET_KEY=sk_test_your_test_key
PAYSTACK_PUBLIC_KEY=pk_test_your_test_key

# Email (Console backend for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

FRONTEND_URL=http://localhost:5173
```

### Frontend Environment Variables

Create `frontend/.env`:

```bash
VITE_API_URL=http://localhost:8000/api
VITE_PAYSTACK_PUBLIC_KEY=pk_test_your_test_key
VITE_APP_NAME=RentStay
```

---

## 🎨 Next Steps

### As a Developer

1. **Explore the codebase:**
   ```bash
   # Backend structure
   backend/
   ├── users/       # User management
   ├── properties/  # Property listings
   ├── payments/    # Payment & caution fees
   └── messaging/   # Communication

   # Frontend structure
   frontend/src/
   ├── components/  # UI components
   ├── pages/       # Page views
   ├── services/    # API calls
   └── store/       # State management
   ```

2. **Read the docs:**
   - [README.md](./README.md) - Full overview
   - [DESIGN_SYSTEM.md](./docs/DESIGN_SYSTEM.md) - Design guide
   - [DEPLOYMENT.md](./DEPLOYMENT.md) - Deploy to production

3. **Make changes:**
   - Edit backend models in `backend/*/models.py`
   - Create migrations: `python manage.py makemigrations`
   - Apply migrations: `python manage.py migrate`
   - Edit frontend components in `frontend/src/`

---

## 🐛 Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
python manage.py runserver 8001
```

**Migration errors:**
```bash
# Reset database (CAUTION: Deletes data)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

**Module not found:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend Issues

**Port 5173 already in use:**
```bash
# Vite will automatically try next available port
# Or specify manually:
npm run dev -- --port 3000
```

**Dependencies error:**
```bash
# Clear and reinstall
rm -rf node_modules package-lock.json
npm install
```

**API connection failed:**
- Check backend is running on port 8000
- Verify `VITE_API_URL` in frontend `.env`
- Check CORS settings in Django

---

## 📝 Common Tasks

### Create Sample Data

```bash
cd backend
python manage.py shell
```

```python
# In Python shell
from users.models import User
from properties.models import Property

# Create a landlord
landlord = User.objects.create_user(
    email='landlord@test.com',
    password='password123',
    first_name='John',
    last_name='Landlord',
    user_type='landlord'
)

# Create a property
Property.objects.create(
    landlord=landlord,
    title='Beautiful 2-Bedroom Apartment',
    description='Spacious apartment in Jos North',
    property_type='apartment',
    address='123 Main Street, Bukuru',
    area='Bukuru',
    city='Jos',
    rent_amount=250000,
    bedrooms=2,
    bathrooms=1,
    toilets=1,
    has_parking=True,
    has_kitchen=True,
    status='available',
    is_verified=True
)
```

### Run Tests

```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests (when configured)
cd frontend
npm run test
```

### Check Database

```bash
cd backend
python manage.py dbshell
```

```sql
-- View users
SELECT * FROM users_user;

-- View properties
SELECT * FROM properties_property;
```

---

## 🎓 Learning Resources

### Django
- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)

### React
- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [Tailwind CSS](https://tailwindcss.com/)

### Paystack
- [Paystack Documentation](https://paystack.com/docs)

---

## 💡 Pro Tips

1. **Use VS Code Extensions:**
   - Python
   - ESLint
   - Tailwind CSS IntelliSense
   - Thunder Client (API testing)

2. **Keep Both Servers Running:**
   - Use terminal tabs or split panes
   - Backend on one, frontend on another

3. **Check API Docs:**
   - http://localhost:8000/api/docs/
   - Interactive API testing

4. **Use Git:**
   ```bash
   git checkout -b feature/your-feature
   # Make changes
   git add .
   git commit -m "Add feature description"
   ```

---

## 🆘 Getting Help

1. **Check error messages** in terminal
2. **Read the documentation** (README.md)
3. **Check Django logs** for backend issues
4. **Check browser console** for frontend issues
5. **Search error messages** on Google/Stack Overflow

---

## ✅ You're Ready!

You now have:
- ✅ Backend API running on port 8000
- ✅ Frontend app running on port 5173
- ✅ Admin access configured
- ✅ Development environment set up

**Start building RentStay!** 🚀

---

**Need help?** Check [README.md](./README.md) for detailed information.
