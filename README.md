# StayActive Pro — Corporate Wellness & Activity Tracking Platform

**StayActive Pro** is a corporate wellness, fitness gamification, and departmental engagement web application built with **Django 5.2** and **Django REST Framework**. Employees log physical activities, earn experience points and milestone badges, join company-wide challenges, cheer teammates on the public Wall of Fame, and compete across company departments.

- **Live Deployed Application:** [https://stay-active-pro.onrender.com](https://stay-active-pro.onrender.com)
- **GitHub Repository:** [https://github.com/TeddyBelezhkova/stay_active_pro](https://github.com/TeddyBelezhkova/stay_active_pro)

> **Note on Cold Starts:** The live application runs on Render's free tier and spins down after 15 minutes of inactivity. The initial page load after inactivity may take ~45–50 seconds while the container wakes up; subsequent requests respond immediately.

---

## Demo Accounts for Evaluation

Pre-seeded test accounts covering all role tiers and admin permission groups are included in both the live Render deployment and `seed_data.json`:

| Role / Group | Email (Login) | Password | Access & Capabilities |
| :--- | :--- | :--- | :--- |
| **Superuser / Admin** | `admin@stayactive.local` | `bo4951B$` | Full Django Admin (`/admin/`), user & group management, system-wide oversight |
| **HR Manager** (`HR` Group) | `HR@stayactive.local` | `umwEED!p4wnCzLM` | Create/manage departments, launch company challenges, create & award badges, approve/verify activities |
| **Department Manager** (`Manager` Group) | `manager@stayactive.local` | `sqYpwjgjuEVz72J` | Manage department roster, review team progress, participate in challenges |
| **Regular Employee** | `employee@stayactive.local` | `user_123` | Log workouts, upload Wall of Fame photos, join challenges, cheer & comment on posts |

---

## Key Features & Architecture

### Modular Django Apps (6 Apps)
1. **`accounts`**: Custom `AppUser` model (email-based authentication), automatic `Profile` creation via signals, role-based access mixins, registration, login/logout, and user profile management.
2. **`departments`**: Organizational departments (`Engineering`, `Marketing`, `HR`, etc.), departmental leaderboards, member directories, and manager assignments.
3. **`activities`**: Workout logging across multiple categories (`Running`, `Cycling`, `Yoga`, `Strength`, `Swimming`, `Special Badge`), duration/distance/points tracking, photo uploads, full CRUD with owner/staff permissions, and deletion confirmation steps.
4. **`gamification`**: Company-wide fitness challenges with enrollment tracking, automated badge criteria, milestone awards, and custom template tags/filters.
5. **`social`**: Public **Wall of Fame** (`fame-board`), workout photo sharing, teammate cheers (likes), and discussion comments.
6. **`common`**: Public landing page, authenticated personal dashboard, custom context processors (`role_flags`), custom error handlers (`403.html`, `404.html`, `500.html`), and DRF REST API endpoints.

### Technical Highlights
- **Class-Based Views (CBVs):** Built predominantly with Django CBVs (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, `TemplateView`) paired with `LoginRequiredMixin` and custom role permission mixins.
- **RESTful API (Django REST Framework):** Session and Token authenticated endpoints under `/api/` with pagination, serializers, and object-level permissions.
- **Asynchronous Task Processing:** Configured with **Celery** & **Redis** (with `CELERY_TASK_ALWAYS_EAGER=True` fallback for single-container environments) for background badge evaluation and notifications.
- **Production Hardening:** Environment-driven configuration (`python-dotenv`, `dj-database-url`), `WhiteNoise` compressed static file storage, `HttpOnly` session/CSRF cookies, `CSRF_TRUSTED_ORIGINS`, and custom `403`, `404`, and `500` error pages.

---

## Local Setup & Installation

The application runs out of the box using default SQLite settings if `DATABASE_URL` is omitted, or connects to PostgreSQL when `DATABASE_URL` is provided.

### 1. Clone the Repository & Create a Virtual Environment

```bash
git clone [https://github.com/TeddyBelezhkova/stay_active_pro.git](https://github.com/TeddyBelezhkova/stay_active_pro.git)
cd stay_active_pro

python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate