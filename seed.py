"""
Run this once to set up your database (for local development, where you have
shell access):
    python seed.py

It will:
  1. Create all tables (cars, admins) in your PostgreSQL database.
  2. Create an admin account using ADMIN_EMAIL / ADMIN_PASSWORD from your .env file.
  3. Add 50 demo car listings using the illustrated placeholder photos generated
     by generate_demo_images.py (run that script first, or this one will do it
     for you automatically if the images aren't there yet).

Safe to re-run normally: it won't create duplicate admins or duplicate cars if
cars already exist.

To wipe existing cars and reload a fresh set of 50 demo cars (handy right
before a demo), run:
    python seed.py --force-demo

NOTE: on hosts without shell access (e.g. Render's free tier), you don't need
to run this manually at all — the app bootstraps its own database
automatically on startup. See app/__init__.py's _bootstrap_database().
"""
import os
import sys
from app import create_app, db
from app.models import Admin, Car
from app.demo_data import generate_sample_cars

app = create_app()


def run(force_demo=False):
    with app.app_context():
        db.create_all()
        print("Tables created (or already existed).")

        admin_email = os.environ.get("ADMIN_EMAIL", "admin@smmotors.com").lower()
        admin_password = os.environ.get("ADMIN_PASSWORD", "changeme123")

        if not Admin.query.filter_by(email=admin_email).first():
            admin = Admin(name="SM Motors Admin", email=admin_email)
            admin.set_password(admin_password)
            db.session.add(admin)
            db.session.commit()
            print(f"Admin account created: {admin_email}")
        else:
            print(f"Admin account already exists: {admin_email}")

        # Make sure the illustrated placeholder images exist
        uploads_dir = app.config["UPLOAD_FOLDER"]
        if not os.path.exists(os.path.join(uploads_dir, "demo_01.jpg")):
            print("Placeholder images not found — generating them now...")
            import generate_demo_images
            generate_demo_images.generate(50)

        if force_demo:
            deleted = Car.query.delete()
            db.session.commit()
            print(f"Removed {deleted} existing car(s).")

        if Car.query.count() == 0:
            demo_cars = generate_sample_cars(50)
            for data in demo_cars:
                db.session.add(Car(**data))
            db.session.commit()
            print(f"Added {len(demo_cars)} demo cars with placeholder photos.")
        else:
            print("Cars already exist, skipping demo data. "
                  "Run with --force-demo to reset and reload fresh demo cars.")


if __name__ == "__main__":
    run(force_demo="--force-demo" in sys.argv)
