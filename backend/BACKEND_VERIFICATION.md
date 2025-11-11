# Backend Verification Checklist

Run these tests to ensure your backend is completely ready before frontend development.

## ✅ Step 1: Restart Django Server

```bash
# In your backend terminal (CTRL+C to stop, then):
python manage.py runserver
```

Server should start without errors.

---

## ✅ Step 2: Check API Documentation

Visit: http://localhost:8000/api/docs/

You should see these endpoints:

### User Endpoints
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login
- `POST /api/auth/token/refresh/` - Refresh token
- `GET /api/auth/user/` - Get user profile
- `PATCH /api/auth/user/` - Update profile

### Property Endpoints
- `GET /api/properties/` - List properties
- `POST /api/properties/` - Create property (landlords)
- `GET /api/properties/{id}/` - Property details
- `PATCH /api/properties/{id}/` - Update property
- `DELETE /api/properties/{id}/` - Delete property
- `POST /api/properties/{id}/upload_image/` - Upload property image

### Rental Agreement Endpoints
- `GET /api/agreements/` - List agreements
- `POST /api/agreements/` - Create agreement
- `GET /api/agreements/{id}/` - Agreement details

### Maintenance Endpoints
- `GET /api/maintenance/` - List maintenance requests
- `POST /api/maintenance/` - Create maintenance request

### Review Endpoints
- `GET /api/reviews/` - List reviews
- `POST /api/reviews/` - Create review

---

## ✅ Step 3: Test User Registration

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "landlord@test.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "John",
    "last_name": "Landlord",
    "user_type": "landlord",
    "phone_number": "+2348012345678"
  }'
```

**Expected Response:** HTTP 201 with user data and JWT tokens.

---

## ✅ Step 4: Test Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "landlord@test.com",
    "password": "TestPass123!"
  }'
```

**Expected Response:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJ...",
  "access": "eyJ0eXAiOiJKV1QiLCJ..."
}
```

**Save the access token for next steps!**

---

## ✅ Step 5: Create Test Property

```bash
# Replace YOUR_ACCESS_TOKEN with token from login
curl -X POST http://localhost:8000/api/properties/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Beautiful 2-Bedroom Apartment in Bukuru",
    "description": "Spacious and well-maintained apartment with modern amenities",
    "property_type": "apartment",
    "address": "123 Main Street, Bukuru",
    "city": "Jos",
    "state": "Plateau",
    "area": "Bukuru",
    "rent_amount": 250000,
    "bedrooms": 2,
    "bathrooms": 1,
    "toilets": 1,
    "has_parking": true,
    "has_kitchen": true,
    "has_water": true,
    "has_electricity": true,
    "status": "available"
  }'
```

**Expected Response:** HTTP 201 with property data including auto-calculated caution_fee (₦25,000).

---

## ✅ Step 6: List Properties

```bash
curl http://localhost:8000/api/properties/
```

**Expected Response:** Array of properties (public, no auth needed).

---

## ✅ Step 7: Test Property Filters

```bash
# Filter by city
curl "http://localhost:8000/api/properties/?city=Jos"

# Filter by price range
curl "http://localhost:8000/api/properties/?min_price=100000&max_price=300000"

# Search
curl "http://localhost:8000/api/properties/?search=apartment"

# Filter by bedrooms
curl "http://localhost:8000/api/properties/?bedrooms=2"
```

---

## ✅ Step 8: Verify Admin Panel

1. Go to: http://localhost:8000/admin/
2. Login with superuser
3. Check these sections exist:
   - **Users** (with user_type field)
   - **Properties** (with all fields)
   - **Property Images**
   - **Rental Agreements**
   - **Payments**
   - **Caution Fee Pool**
   - **Maintenance Requests**
   - **Property Reviews**
   - **Conversations**
   - **Messages**
   - **Notifications**

4. Create a test property via admin
5. Verify caution_fee is auto-calculated (10% of rent)

---

## ✅ Step 9: Check Database

```bash
python manage.py dbshell
```

```sql
-- Check tables exist
.tables

-- Check user count
SELECT COUNT(*) FROM users_user;

-- Check properties
SELECT id, title, rent_amount, caution_fee FROM properties_property;

-- Exit
.quit
```

---

## ✅ Step 10: Verify Paystack Configuration

Check `backend/.env` file has:

```bash
PAYSTACK_SECRET_KEY=sk_test_your_test_key
PAYSTACK_PUBLIC_KEY=pk_test_your_test_key
```

For development, test keys are fine. Get real keys from: https://paystack.com

---

## ✅ Backend Readiness Checklist

Mark each as complete:

- [ ] Django server starts without errors
- [ ] All migrations applied
- [ ] API documentation accessible at /api/docs/
- [ ] User registration works
- [ ] User login returns JWT tokens
- [ ] Properties can be created via API
- [ ] Properties can be listed (with filters)
- [ ] Admin panel shows all models
- [ ] Caution fee auto-calculates (10% of rent)
- [ ] Database has all tables
- [ ] Media/static directories exist
- [ ] CORS configured for frontend
- [ ] Paystack keys configured in .env

---

## 🎯 Quick API Test Script

Save this as `test_api.sh`:

```bash
#!/bin/bash

echo "Testing RentStay Backend API..."

# Register user
echo "\n1. Registering landlord..."
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test-landlord@myrentstay.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "Landlord",
    "user_type": "landlord"
  }')

echo "$REGISTER_RESPONSE"

# Login
echo "\n2. Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test-landlord@myrentstay.com",
    "password": "TestPass123!"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access":"[^"]*"' | sed 's/"access":"//;s/"//')

echo "Token obtained: ${TOKEN:0:20}..."

# Create property
echo "\n3. Creating property..."
curl -X POST http://localhost:8000/api/properties/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "Test Property",
    "description": "Test description",
    "property_type": "apartment",
    "address": "Test Address",
    "city": "Jos",
    "area": "Test Area",
    "rent_amount": 200000,
    "bedrooms": 2,
    "bathrooms": 1,
    "toilets": 1
  }'

# List properties
echo "\n\n4. Listing properties..."
curl -s http://localhost:8000/api/properties/ | python -m json.tool

echo "\n\n✅ Backend API tests complete!"
```

Run with: `bash test_api.sh`

---

## 🚨 Common Issues & Fixes

### Issue: "Authentication credentials were not provided"
**Fix:** Include Authorization header with Bearer token

### Issue: "Invalid token"
**Fix:** Login again to get fresh token (tokens expire)

### Issue: "Method not allowed"
**Fix:** Check HTTP method (GET, POST, etc.)

### Issue: Property creation fails
**Fix:** Ensure user is authenticated and user_type is 'landlord'

### Issue: CORS errors in browser
**Fix:** Check `FRONTEND_URL` in `.env` and restart Django

---

## ✅ Final Verification

If all checks pass, your backend is **production-ready** for frontend development!

**You can now proceed with confidence to build the React frontend.**

---

**Next Step:** Start building frontend pages that consume these APIs.
