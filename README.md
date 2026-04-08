# 🚀 JobPortal – Django Job Recruitment Portal

A full-featured job recruitment portal built with Django, Bootstrap 5, and SQLite.

---

## ⚙️ Setup Instructions

### 1. Create & Activate Virtual Environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### 5. Start the Server
```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000

---

## 👤 User Roles

| Role | Capabilities |
|------|-------------|
| **Job Seeker** | Browse jobs, apply, track applications, update profile |
| **Recruiter** | Post/edit/delete jobs, view applicants, update application status |
| **Admin** | Full access via `/admin/` panel |

---

## 📁 Project Structure

```
job_portal/
├── job_portal/         # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/               # Main app
│   ├── models.py       # Profile, Job, Application
│   ├── views.py        # All view logic
│   ├── forms.py        # All forms
│   ├── urls.py         # URL routes
│   ├── admin.py        # Admin customization
│   ├── decorators.py   # Role-based access
│   └── templates/core/ # All HTML templates
├── media/              # Uploaded resumes (auto-created)
├── static/             # CSS/JS assets
├── requirements.txt
└── manage.py
```

---

## 🔗 URL Routes

| URL | View |
|-----|------|
| `/` | Home page |
| `/jobs/` | Job listings with search |
| `/jobs/<id>/` | Job detail |
| `/jobs/create/` | Post a job (recruiter) |
| `/jobs/<id>/edit/` | Edit job (recruiter) |
| `/jobs/<id>/applicants/` | View applicants (recruiter) |
| `/jobs/<id>/apply/` | Apply to job (seeker) |
| `/dashboard/` | Auto-routes by role |
| `/profile/` | Edit profile |
| `/register/` | Register |
| `/login/` | Login |
| `/admin/` | Django admin panel |
