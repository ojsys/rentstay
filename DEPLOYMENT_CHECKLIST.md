# RentStay Deployment Checklist

Quick reference checklist for deploying RentStay to cPanel hosting.

---

## Pre-Deployment Preparation

### Local Testing
- [ ] Backend runs without errors locally
- [ ] Frontend builds successfully (`npm run build`)
- [ ] All migrations applied
- [ ] Database contains test data
- [ ] Paystack test keys work
- [ ] Email configuration tested
- [ ] All tests pass

### Required Information
- [ ] cPanel login credentials saved
- [ ] Domain name configured
- [ ] Paystack live API keys ready
- [ ] Email credentials ready
- [ ] Database name decided
- [ ] Strong SECRET_KEY generated

---

## Backend Deployment

### File Upload
- [ ] Backend files uploaded to `~/rentstay_backend/`
- [ ] `.env` file not included (create on server)
- [ ] `passenger_wsgi.py` present
- [ ] `requirements.txt` present

### Python Environment
- [ ] SSH access working
- [ ] Virtual environment created
- [ ] pip upgraded
- [ ] All requirements installed
- [ ] No installation errors

### Database Configuration
- [ ] MySQL database created
- [ ] Database user created with password
- [ ] All privileges granted
- [ ] Credentials saved securely

### Environment Setup
- [ ] `.env` file created with production values
- [ ] `DEBUG=False` set
- [ ] `ALLOWED_HOSTS` includes all domains
- [ ] Database credentials correct
- [ ] Paystack LIVE keys configured
- [ ] Email settings configured
- [ ] `SECRET_KEY` is strong and unique

### Django Setup
- [ ] Migrations run successfully
- [ ] Superuser created
- [ ] Static files collected
- [ ] Media directory created with proper permissions
- [ ] No migration errors

---

## Frontend Deployment

### Build & Upload
- [ ] Production build created
- [ ] Environment variables set correctly
- [ ] API URL points to production backend
- [ ] Files uploaded to `public_html`
- [ ] `.htaccess` configured for React Router

### Static Assets
- [ ] All images loading
- [ ] CSS files loading
- [ ] JavaScript files loading
- [ ] Fonts loading correctly

---

## Domain & SSL

### Domain Configuration
- [ ] Primary domain configured (www.myrentstay.com)
- [ ] API subdomain configured (api.myrentstay.com)
- [ ] DNS records updated
- [ ] DNS propagation complete (24-48 hours)

### SSL Certificate
- [ ] SSL certificate installed
- [ ] HTTPS working on main domain
- [ ] HTTPS working on API subdomain
- [ ] HTTP redirects to HTTPS
- [ ] No mixed content warnings

---

## Application Configuration

### Backend API
- [ ] API accessible at https://api.myrentstay.com/api/
- [ ] Admin panel accessible at /admin/
- [ ] API documentation at /api/docs/
- [ ] Swagger UI loading correctly
- [ ] Static files loading in admin

### Frontend Application
- [ ] Homepage loads at https://www.myrentstay.com
- [ ] All routes accessible
- [ ] Navigation working
- [ ] No 404 errors on refresh
- [ ] Assets loading from correct paths

### CORS Configuration
- [ ] Frontend can communicate with backend
- [ ] No CORS errors in console
- [ ] Cookies/sessions working
- [ ] Authentication working

---

## Functionality Testing

### User Management
- [ ] User registration works
- [ ] Email verification sends (if enabled)
- [ ] User login works
- [ ] JWT tokens generated correctly
- [ ] User logout works
- [ ] Password reset works (if enabled)
- [ ] Profile update works

### Property Management
- [ ] Properties list loads
- [ ] Property details page works
- [ ] Search functionality works
- [ ] Filters work correctly
- [ ] Landlords can create properties
- [ ] Property images upload correctly
- [ ] Property edit/delete works

### Payment Integration
- [ ] Paystack initialization works
- [ ] Payment redirect works
- [ ] Payment verification works
- [ ] Webhooks configured (if used)
- [ ] Payment history displays

### Features
- [ ] Messaging system works
- [ ] Notifications display
- [ ] Maintenance requests work
- [ ] Dashboard data loads
- [ ] File uploads work

---

## Security & Performance

### Security
- [ ] `DEBUG=False` in production
- [ ] Strong `SECRET_KEY` in use
- [ ] Database password is strong
- [ ] `.env` file not publicly accessible
- [ ] Admin URL not easily guessable (optional)
- [ ] Rate limiting configured (optional)
- [ ] HTTPS enforced everywhere
- [ ] Security headers configured

### Performance
- [ ] Page load time < 3 seconds
- [ ] Images optimized
- [ ] Gzip compression enabled
- [ ] Browser caching configured
- [ ] Database queries optimized
- [ ] Static files served efficiently

---

## Monitoring & Maintenance

### Logging
- [ ] Error logging configured
- [ ] Log files accessible
- [ ] No critical errors in logs
- [ ] Sentry/monitoring tool configured (optional)

### Backups
- [ ] Database backup script created
- [ ] Cron job for daily backups
- [ ] Backup restoration tested
- [ ] Media files backup configured

### Documentation
- [ ] Deployment process documented
- [ ] Credentials stored securely
- [ ] Team members have access
- [ ] Support contacts documented

---

## Post-Deployment

### Communication
- [ ] Stakeholders notified
- [ ] Beta testers invited (if applicable)
- [ ] Social media announcement prepared
- [ ] Support email configured

### Analytics
- [ ] Google Analytics configured (optional)
- [ ] Error tracking setup
- [ ] Uptime monitoring configured
- [ ] Performance monitoring setup

### Legal & Compliance
- [ ] Privacy policy uploaded
- [ ] Terms of service uploaded
- [ ] Cookie consent configured (if EU)
- [ ] GDPR compliance checked (if applicable)

---

## Final Verification

Run through this end-to-end test:

1. [ ] Visit homepage as guest
2. [ ] Register new tenant account
3. [ ] Verify email (if configured)
4. [ ] Login with new account
5. [ ] Browse properties
6. [ ] Search for property
7. [ ] View property details
8. [ ] Register as landlord (separate account)
9. [ ] Login as landlord
10. [ ] Create new property
11. [ ] Upload property images
12. [ ] View property on frontend
13. [ ] Message landlord as tenant
14. [ ] Check landlord receives message
15. [ ] Admin login works
16. [ ] Admin can see all data
17. [ ] Test payment flow (with test card)
18. [ ] Check payment success/failure handling

---

## Common Issues Checklist

If something isn't working:

- [ ] Check error logs: `tail -f ~/logs/error.log`
- [ ] Check Django logs
- [ ] Check browser console for errors
- [ ] Verify environment variables
- [ ] Test database connection
- [ ] Clear browser cache
- [ ] Check file permissions
- [ ] Restart application: `touch passenger_wsgi.py`
- [ ] Check DNS propagation
- [ ] Verify SSL certificate is valid

---

## Support Contacts

- **Hosting Support:** [Provider contact]
- **Domain Registrar:** [Registrar contact]
- **Payment Gateway:** support@paystack.com
- **Team Lead:** [Your contact]

---

## Deployment Date

- **Deployed:** ___________
- **Deployed by:** ___________
- **Version:** ___________
- **Next Review:** ___________

---

## Notes

```
Add any deployment-specific notes here:
- Custom configurations
- Known issues
- Temporary workarounds
- Performance observations
```

---

**Status:**
- [ ] Deployment In Progress
- [ ] Deployment Complete
- [ ] Production Ready
- [ ] Monitoring Active

**Sign-off:**
- Developer: ___________
- QA: ___________
- Project Manager: ___________

---

Print this checklist and check items off as you complete them!
