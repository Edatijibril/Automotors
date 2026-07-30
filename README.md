# AutoMarket — Flask Car Marketplace

A responsive car listing site built with Flask + PostgreSQL. Public visitors can
browse, search, and filter cars. A logged-in admin can add, edit, delete, and
mark cars as sold from a dashboard.

## Project structure

```
automarket/
├── app/
│   ├── __init__.py        # Flask app factory
│   ├── models.py          # Car and Admin database models
│   ├── constants.py       # Dropdown option lists (makes, categories, etc.)
│   ├── utils.py           # Image upload handling
│   ├── routes/
│   │   ├── main.py        # Public routes (home, search, car detail)
│   │   ├── admin.py       # Admin routes (add/edit/delete/mark sold)
│   │   └── auth.py        # Login / logout
│   ├── templates/         # Jinja2 HTML templates
│   └── static/
│       ├── css/style.css  # All styling
│       ├── js/main.js     # Mobile nav + image preview
│       └── uploads/       # Uploaded car photos land here
├── config.py               # Reads settings from .env
├── run.py                  # Starts the dev server
├── seed.py                 # Creates tables + admin account + sample cars
├── requirements.txt
└── .env.example
```

## Step-by-step setup

### 1. Create a virtual environment
```bash
cd automarket
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create the PostgreSQL database
Open `psql` (or pgAdmin) and run:
```sql
CREATE DATABASE automarket;
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Then open `.env` and set:
- `DATABASE_URL` — your real PostgreSQL username/password/port
- `SECRET_KEY` — any long random string
- `ADMIN_EMAIL` / `ADMIN_PASSWORD` — the login you'll use for the admin dashboard

### 5. Create tables + admin account + sample cars
```bash
python seed.py
```
You should see confirmation messages for tables, admin account, and sample cars.

### 6. Run the app
```bash
python run.py
```
Visit **http://127.0.0.1:5000** in your browser. You should see the homepage
with sample listings.

### 7. Log in as admin
Go to **http://127.0.0.1:5000/login**, sign in with the `ADMIN_EMAIL` /
`ADMIN_PASSWORD` you set in `.env`, and you'll land on `/admin` — the dashboard
where you can add cars, edit them, mark them sold, or delete them.

## How the "mark as sold" flow works

Marking a car sold does **not** delete it — it flips its status to `sold`, so
it still shows up (with a diagonal "Sold" ribbon, slightly desaturated photo)
under "Recently Sold" in the main nav, and it disappears from the default
"available" grid. You can "Relist" it any time from the dashboard, or delete
it permanently if you no longer want the record.

## Notes for going further

- **Migrations**: this project uses `db.create_all()` for simplicity. If you
  later change a model field, install `Flask-Migrate` to handle schema
  changes without losing data.
- **Contact Seller button**: currently a placeholder link on the car detail
  page — wire it up to a contact form, WhatsApp link, or phone number when
  you're ready.
- **Deploying**: for production, set `FLASK_ENV=production`, run behind
  gunicorn + nginx, and point `DATABASE_URL` at your hosted PostgreSQL
  instance (Render, Railway, Supabase, etc. all work well with this setup).

## If something goes wrong

- **`psycopg2` fails to install** on Windows/Mac: try
  `pip install psycopg2-binary` again, or make sure PostgreSQL's dev headers
  are installed.
- **"relation cars does not exist"**: you forgot to run `python seed.py`, or
  it's pointing at the wrong database — check `DATABASE_URL`.
- **Login doesn't work**: double check `ADMIN_EMAIL`/`ADMIN_PASSWORD` in
  `.env` match what you typed, and that you ran `seed.py` *after* setting
  them (re-run it — it's safe to run multiple times).
