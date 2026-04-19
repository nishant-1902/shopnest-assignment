# ShopNest — E-Commerce User Management System
### Technical Assignment | Python + Django + REST API

---

## Project Overview
A complete Django-based E-Commerce User Management System with:
- Admin and User login with role-based access
- Full user registration with profile photo upload
- Admin dashboard with live data table and status toggle
- REST API with JWT authentication
- Django REST Framework integration

---

## Tech Stack
- Python 3.x
- Django 4.2
- Django REST Framework
- JWT Authentication (SimpleJWT)
- SQLite Database
- HTML, CSS, JavaScript
- Font Awesome, Chart.js

---

## Setup Instructions

### 1. Extract the zip file
### 2. Create virtual environment
    python -m venv venv
    venv\Scripts\activate        (Windows)
    source venv/bin/activate     (Mac/Linux)

### 3. Install dependencies
    pip install -r requirements.txt

### 4. Run migrations
    python manage.py makemigrations ecom_app
    python manage.py migrate

### 5. Create admin account
    python manage.py createsuperuser

### 6. Run the server
    python manage.py runserver

### 7. Open browser
    http://127.0.0.1:8000/

---

## Login
- Admin : create via createsuperuser command
- User  : register via /register/ page

---

## API Endpoints

| Method | Endpoint                        | Description         |
|--------|---------------------------------|---------------------|
| POST   | /api/v1/auth/login/             | Get JWT token       |
| POST   | /api/v1/auth/logout/            | Logout              |
| POST   | /api/v1/auth/token/refresh/     | Refresh token       |
| GET    | /api/v1/users/                  | List all users      |
| POST   | /api/v1/users/create/           | Create user         |
| GET    | /api/v1/users/<id>/             | Get user detail     |
| PATCH  | /api/v1/users/<id>/update/      | Update user         |
| DELETE | /api/v1/users/<id>/delete/      | Delete user         |
| PATCH  | /api/v1/users/<id>/toggle-status/ | Toggle active     |
| GET    | /api/v1/me/                     | My profile          |
| GET    | /api/v1/stats/                  | Dashboard stats     |

---

## Project Features

### 1. Login Page
- Role-based redirect (Admin → panel, User → dashboard)
- Inactive account blocking
- JWT API authentication

### 2. Registration Page
- Full form: Name, Email, Phone, DOB, Gender, Photo, Address
- Password validation
- Live photo preview

### 3. Admin Dashboard
- All users in searchable, filterable table
- Active/Inactive toggle (AJAX — no page reload)
- View, Edit, Delete actions
- Stats cards + Chart.js donut chart

### 4. REST API
- JWT token authentication
- Full CRUD for users
- Admin-only endpoints protected
- CORS enabled for frontend integration

---

## Developer
Name  : Nishant
Email : nishantjadhav1907@email.com
Date  : April 2026