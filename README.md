# Placement Portal Web Application

This is a Flask-based placement portal with three main user roles:
- **Admin**
- **Company**
- **Student**

## 🚀 Project Overview
This application manages campus placement activities. Companies can create placement drives, students can apply for approved drives, and admins can review and manage companies and drives.

## Main Features

### Admin
- View totals for students, companies, drives, and applications
- Approve or reject company registrations
- Approve or reject placement drives
- Blacklist or activate companies
- Blacklist or activate students
- View all students and companies
- View all applications

### Company
- Log in as a company user
- Create placement drives
- Edit existing drives
- Delete drives
- Close drives
- View applicants for each drive
- Update application status (shortlisted, selected, rejected)

### Student
- View approved placement drives
- Apply for approved drives
- Check application history
- Edit profile details
- Upload resume files

## 🧰 Technology Stack
- Python
- Flask
- Flask-Login
- Flask-SQLAlchemy
- SQLite
- HTML/CSS

## Project Structure

- app.py - Flask application entry point
- models.py - Database models (Admin, Student, Company, PlacementDrive, Application)
- routes/ - Route handlers organized by role
  - auth.py
  - admin.py
  - company.py
  - student.py
- 	emplates/ - HTML templates
- static/ - Static files and upload storage




## 🔑 Default Admin Credentials
- Username: `admin`
- Password: `admin123`

> The application automatically creates this admin user on first run.

## User Flow

- /home - Home page
- /login - Login page
- /register - Student or company registration
- /admin/dashboard - Admin dashboard
- /company/dashboard - Company dashboard
- /student/dashboard - Student dashboard

## Notes
- Company registrations require admin approval
- Only approved drives are visible to students
- Separate access control exists for students, companies, and admins
- Uploaded resumes are saved to static/uploads/

## Future Enhancements
- Email notifications
- More robust role-based authorization
- Improved UI/UX
- Admin audit logs
- Database migrations

## License
This project is provided as an educational demo.
