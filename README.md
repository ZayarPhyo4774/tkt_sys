<<<<<<< HEAD
# tkt_sys_zynextsolutions
this is the ticketing system for zynext solutions built by Django
=======
# TicketFlow Support

A modern Django + PostgreSQL ticketing system with role-based dashboards, ticket assignment, attachments, comments, internal notes, email notifications, Bootstrap 5 UI, dark mode, and REST API preparation.

## Structure

```text
.
├── accounts/          # Registration, auth views, profiles, roles
├── dashboard/         # Admin, agent, and customer dashboard
├── notifications/     # Email notification service layer
├── tickets/           # Ticket models, forms, views, admin, API
├── config/            # Django settings, URL routing, ASGI/WSGI
├── templates/         # Bootstrap 5 templates
├── static/            # CSS and JavaScript
├── media/             # Uploaded files in local development
├── Dockerfile
└── docker-compose.yml
```

## Features

- User registration, login/logout, password reset, and profile management.
- Roles: Admin, Support Agent, Customer.
- Ticket CRUD with categories, priorities, statuses, assignment, auto-generated ticket numbers, attachments, comments, internal notes, filters, pagination, and activity logs.
- Dashboards for admins, agents, and customers with metrics, charts, recent tickets, and recent activity.
- Email notifications for ticket creation, assignment, replies, and resolution.
- Secure upload validation, CSRF protection, auth protection, role checks, environment-driven settings, and Docker support.
- REST API foundation at `/api/tickets/`.

## Local Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create your environment file.

```bash
cp .env.example .env
```

4. Start PostgreSQL locally or use Docker Compose for the database.

```bash
docker compose up -d db
```

5. Create migrations and migrate.

```bash
python manage.py makemigrations
python manage.py migrate
```

6. Create an admin user.

```bash
python manage.py createsuperuser
```

7. Run the app.

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Docker Setup

```bash
cp .env.example .env
docker compose up --build
```

The web app runs at `http://127.0.0.1:8000/`.

## Role Management

New registrations are customers by default. Use Django admin at `/admin/` to update a user's profile role to `Admin` or `Support Agent`.

## Production Notes

- Set `DEBUG=False`.
- Use a strong `SECRET_KEY`.
- Set `ALLOWED_HOSTS` to your real domains.
- Configure SMTP variables in `.env`.
- Serve uploaded media through your web server or object storage.
- Put the app behind HTTPS and a reverse proxy.
- Run `python manage.py collectstatic` during deployment.
>>>>>>> 13f8087 (1st version of TK T)
