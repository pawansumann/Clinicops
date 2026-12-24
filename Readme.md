# ClinicOps — Multi-Tenant Clinic Management System

A backend-focused web application built with **Python and Django** to manage clinic operations, including doctors, patients, appointments, payments, and room allotments. Designed with row-level multi-tenancy so each registered clinic operates in an isolated workspace.

**Live Demo:** https://pawansumann.pythonanywhere.com

### Demo Credentials
- **Username:** `demo_clinic`
- **Password:** `Democlinic`

*(You can also register a new clinic account directly from the `/register/` page to test data isolation.)*

---

## Key Backend Features

- **Row-Level Multi-Tenancy:** Every core model (`Doctor`, `Patient`, `Appointment`, `Payment`, `RoomAllotment`) is scoped to an `owner` (`ForeignKey` to Django's `User` model), ensuring complete data isolation between clinics.
- **IDOR Protection:** All detail, edit, and delete views enforce strict ownership checks using `get_object_or_404(Model, id=pk, owner=request.user)` to prevent Insecure Direct Object Reference (IDOR) vulnerabilities.
- **Authentication & Route Protection:** Custom registration, login, and logout flows with backend input validation (whitespace stripping and space prevention) and `@login_required` guards on all operational endpoints.
- **Per-Clinic Auto-Token Generation:** Appointment booking automatically generates sequential token numbers starting at `#101` independently for each clinic.
- **Full CRUD Operations:** Complete create, read, update, and delete workflows across Doctors, Patients (with consolidated patient history view), Appointments, Payments, and Room Allotments.

---

## Tech Stack

- **Backend:** Python, Django
- **Database:** SQLite
- **Frontend:** HTML, Bootstrap, Django Templates
- **Deployment:** PythonAnywhere (WSGI)

---

## Local Setup

```bash
# 1. Clone the repository
git clone [https://github.com/pawansumann/Clinicops.git](https://github.com/pawansumann/Clinicops.git)
cd Clinicops

# 2. Create and activate a virtual environment
python -m venv env
# Windows:
env\Scripts\activate
# Linux/Mac:
source env/bin/activate

# 3. Install dependencies
pip install django

# 4. Run migrations and start the server
python manage.py migrate
python manage.py runserver