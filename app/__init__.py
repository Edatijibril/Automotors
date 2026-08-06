import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Make sure the upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access the admin area."
    login_manager.login_message_category = "info"

    from app.models import Admin

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp)

    # Make categories available to every template (used in the nav / footer)
    from app.constants import CATEGORIES, MAKES

    @app.context_processor
    def inject_globals():
        return {"CATEGORIES": CATEGORIES, "MAKES": MAKES}

    with app.app_context():
        _bootstrap_database(app)

    return app


def _bootstrap_database(app):
    """
    Creates tables and a starter admin/demo-car set if they don't exist yet.

    This runs automatically every time the app starts (safe to run repeatedly
    — everything here is idempotent). It exists so the site works out of the
    box on hosts that don't give you shell access to run seed.py manually,
    like Render's free tier. If you deploy somewhere with shell access, you
    can still run `python seed.py` yourself any time (e.g. `--force-demo` to
    reset the demo cars) — this bootstrap won't fight with that.
    """
    from app.models import Admin, Car

    try:
        db.create_all()
    except Exception as e:
        app.logger.warning(f"Bootstrap: could not create tables yet ({e}).")
        return

    try:
        admin_email = os.environ.get("ADMIN_EMAIL", "admin@smmotors.com").lower()
        admin_password = os.environ.get("ADMIN_PASSWORD", "changeme123")

        if not Admin.query.filter_by(email=admin_email).first():
            admin = Admin(name="SM Motors Admin", email=admin_email)
            admin.set_password(admin_password)
            db.session.add(admin)
            db.session.commit()
            app.logger.info(f"Bootstrap: created admin account {admin_email}.")

        if Car.query.count() == 0:
            uploads_dir = app.config["UPLOAD_FOLDER"]
            if not os.path.exists(os.path.join(uploads_dir, "demo_01.jpg")):
                import generate_demo_images
                generate_demo_images.generate(50)

            from app.demo_data import generate_sample_cars
            for data in generate_sample_cars(50):
                db.session.add(Car(**data))
            db.session.commit()
            app.logger.info("Bootstrap: added 50 demo cars.")
    except Exception as e:
        db.session.rollback()
        app.logger.warning(f"Bootstrap: skipped seeding ({e}).")
