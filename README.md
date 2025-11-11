# RentStay - 360° Housing Solutions

![RentStay Logo](https://via.placeholder.com/800x200/0EA5E9/FFFFFF?text=RentStay)

> **Transforming rental housing in Nigeria through technology, transparency, and trust.**

RentStay is a comprehensive property technology (proptech) platform that connects tenants and landlords in a transparent, secure, and user-friendly ecosystem for house rentals, property management, and financial protection.

---

## 🌟 Key Features

### For Tenants
- 🏘️ **Verified Property Listings** - Browse agent-free, verified properties with photos and detailed info
- 💰 **Transparent Pricing** - No hidden fees, clear breakdown of rent + caution fee
- 🔒 **Secure Payments** - Integrated Paystack payment gateway
- 📱 **Direct Communication** - Message landlords directly through the platform
- 🛠️ **Maintenance Requests** - Submit and track maintenance issues
- 💵 **Refundable Caution Fee** - Get your caution fee back with interest (5% annually)

### For Landlords
- 📊 **Free Management Tools** - Track rent, tenants, and maintenance requests
- ✅ **Tenant Verification** - Access verified tenant profiles
- 💳 **Automated Rent Collection** - Seamless payment processing
- 📈 **Property Analytics** - Views, inquiries, and performance metrics
- 🎯 **Premium Listings** - Feature your properties for better visibility
- 🔔 **Notifications** - Stay updated on payments and tenant communications

### Core Innovation: **Caution Fee Investment Pool**
- Tenants pay 10% caution fee (fully refundable)
- Funds are pooled and invested at 5% annual interest
- Landlords have security deposit protection
- Tenants earn interest on their deposit
- Platform generates passive income from investment returns

---

## 🚀 Tech Stack

### Backend
- **Framework:** Django 5.1.5
- **API:** Django REST Framework 3.15.2
- **Authentication:** JWT (Simple JWT)
- **Database:** PostgreSQL (production) / SQLite (development)
- **Payment Gateway:** Paystack
- **File Storage:** Django Storages
- **Documentation:** drf-yasg (Swagger/OpenAPI)

### Frontend
- **Framework:** React 18 + Vite
- **Styling:** Tailwind CSS 3
- **State Management:** Zustand
- **API Client:** Axios + React Query
- **Routing:** React Router v6
- **Forms:** React Hook Form
- **Icons:** Lucide React
- **Notifications:** React Hot Toast

### Deployment
- **Backend:** cPanel (Passenger WSGI)
- **Frontend:** Netlify / Vercel / cPanel Static
- **Database:** PostgreSQL / MySQL
- **File Storage:** Local / Cloud Storage

---

## 📁 Project Structure

```
rentstay/
│
├── backend/                # Django backend
│   ├── config/             # Project settings
│   ├── users/              # User authentication & profiles
│   ├── properties/         # Property listings & management
│   ├── payments/           # Payment processing & caution fee pool
│   ├── messaging/          # Messaging & notifications
│   ├── media/              # Uploaded files
│   ├── staticfiles/        # Collected static files
│   ├── manage.py           # Django management script
│   ├── passenger_wsgi.py   # cPanel WSGI configuration
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── store/          # Zustand state management
│   │   ├── hooks/          # Custom React hooks
│   │   ├── utils/          # Utility functions
│   │   └── assets/         # Images, fonts, etc.
│   ├── public/             # Public assets
│   ├── index.html          # HTML entry point
│   └── package.json        # Node dependencies
│
├── docs/                   # Documentation
│   └── DESIGN_SYSTEM.md    # Design system & branding
│
├── DEPLOYMENT.md           # Deployment guide
└── README.md               # This file
```

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+ & npm
- PostgreSQL or MySQL (for production)
- Git

### Backend Setup

```bash
# Clone repository
git clone https://github.com/yourusername/rentstay.git
cd rentstay

# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your configuration

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run development server
python manage.py runserver
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env
# Edit .env with your configuration

# Run development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

---

## 📊 Database Models

### Core Models

**User**
- Custom user model with email authentication
- User types: Tenant, Landlord, Admin
- Profile information and verification status

**Property**
- Property listings with details, pricing, location
- Amenities, images, and verification status
- View counts and inquiry tracking

**RentalAgreement**
- Agreements between tenants and landlords
- Rent amount, duration, payment status

**CautionFeePool** (Business Logic Core)
- Tracks caution fee deposits
- Calculates interest (5% annually)
- Handles refunds with interest

**Payment**
- Payment transactions via Paystack
- Transaction history and status tracking

**MaintenanceRequest**
- Tenant maintenance requests
- Priority levels and status tracking

**Conversation & Message**
- Landlord-tenant communication
- Real-time messaging system

---

## 🎨 Design System

### Color Palette

**Primary (Sky Blue):**
- Main: `#0EA5E9`
- Represents trust, clarity, professionalism

**Accent (Amber):**
- Main: `#F59E0B`
- Used for CTAs and highlights

**Dark (Slate):**
- Main: `#1E293B`
- Text and UI elements

### Typography
- **Display:** Poppins
- **Body:** Inter

See full design system: [DESIGN_SYSTEM.md](./docs/DESIGN_SYSTEM.md)

---

## 💼 Business Model

### Revenue Streams

**Year 1:**
- 1.5% transaction commission on each rental
- Passive income from caution fee investments
- Premium listing fees (₦2,000)

**Year 2+:**
- Landlord subscriptions (₦5,000/month)
- Insurance commissions
- Advertising revenue
- Value-added services (tenant screening, legal templates)

### Financial Projections (3 Years)

| Year | Revenue | Costs | Net Profit |
|------|---------|-------|------------|
| 1    | ₦15.3M  | ₦23.5M| -₦8.2M     |
| 2    | ₦46.5M  | ₦35M  | +₦11.5M    |
| 3    | ₦85.5M  | ₦47M  | +₦38.5M    |

---

## 🔐 Security Features

- JWT-based authentication
- Password hashing with Django's built-in security
- HTTPS/SSL encryption (production)
- CORS configuration
- CSRF protection
- SQL injection prevention
- XSS protection
- Rate limiting (future)
- Two-factor authentication (future)

---

## 📱 API Documentation

Once the backend is running, access API documentation at:

- **Swagger UI:** `http://localhost:8000/api/docs/`
- **ReDoc:** `http://localhost:8000/api/redoc/`

### Key Endpoints

```
POST   /api/auth/register/          # User registration
POST   /api/auth/login/             # User login
GET    /api/auth/user/              # Get user profile
GET    /api/properties/             # List properties
POST   /api/properties/             # Create property (landlords)
GET    /api/properties/{id}/        # Property details
POST   /api/payments/initialize/    # Initialize payment
GET    /api/payments/verify/{ref}/  # Verify payment
```

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm run test
```

---

## 🚀 Deployment

See detailed deployment guide: [DEPLOYMENT.md](./DEPLOYMENT.md)

### Quick Deploy Checklist

**Backend:**
- [ ] Set `DEBUG=False`
- [ ] Configure production database
- [ ] Set secure `SECRET_KEY`
- [ ] Configure Paystack keys
- [ ] Run migrations
- [ ] Collect static files
- [ ] Setup SSL certificate

**Frontend:**
- [ ] Build production bundle
- [ ] Set API URL in environment
- [ ] Configure Paystack public key
- [ ] Deploy to hosting (Netlify/Vercel)

---

## 📈 Roadmap

### Phase 1 (Current - Q1 2025)
- ✅ Core platform development
- ✅ Property listings
- ✅ User authentication
- ✅ Payment integration
- ✅ Caution fee system

### Phase 2 (Q2 2025)
- [ ] Mobile app (React Native)
- [ ] Advanced search & filters
- [ ] Property recommendations
- [ ] Email notifications
- [ ] SMS integration

### Phase 3 (Q3 2025)
- [ ] Insurance integration
- [ ] Tenant digital cards
- [ ] Rent financing options
- [ ] Virtual property tours
- [ ] Landlord analytics dashboard

### Phase 4 (Q4 2025)
- [ ] Expansion to other Nigerian cities
- [ ] Agent management system
- [ ] Advertising platform
- [ ] Community forum
- [ ] Review system

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style
- **Backend:** Follow PEP 8 (Python)
- **Frontend:** ESLint + Prettier
- Write meaningful commit messages
- Add tests for new features

---

## 📄 License

This project is proprietary software. All rights reserved.

Copyright © 2025 RentStay (Hub390)

---

## 👥 Team

**Development Team:**
- Product Owner: [Your Name]
- Lead Developer: [Your Name]
- UI/UX Designer: [Designer Name]

**Contact:**
- Email: support@myrentstay.com
- Website: https://www.myrentstay.com
- Phone: +234-XXX-XXX-XXXX

---

## 🙏 Acknowledgments

- Django & Django REST Framework community
- React & Tailwind CSS communities
- Paystack for payment infrastructure
- All beta testers and early users

---

## 📞 Support

- **Documentation:** [Link to docs]
- **Bug Reports:** Create an issue on GitHub
- **Feature Requests:** Create an issue with "enhancement" label
- **Email:** support@myrentstay.com

---

## 🌍 Vision

**Africa's most trusted rental housing platform, delivering transparency, efficiency, and financial empowerment in every housing experience.**

---

## 📊 Status

- **Development:** ✅ Complete
- **Testing:** 🔄 In Progress
- **Beta Launch:** 📅 Scheduled
- **Full Launch:** 📅 Q2 2025

---

**Built with ❤️ in Jos, Nigeria 🇳🇬**

**Transforming housing, one rental at a time.**
