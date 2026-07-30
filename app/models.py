from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class Admin(UserMixin, db.Model):
    """The single (or multiple) admin account(s) that can manage listings."""
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<Admin {self.email}>"


class Car(db.Model):
    """A single car listing."""
    __tablename__ = "cars"

    id = db.Column(db.Integer, primary_key=True)

    # Core info shown on the card
    make = db.Column(db.String(50), nullable=False)          # e.g. Toyota
    model = db.Column(db.String(50), nullable=False)         # e.g. Camry LE
    year = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False)      # Naira

    # Spec strip (mileage / transmission / fuel)
    mileage_km = db.Column(db.Integer, nullable=False, default=0)
    transmission = db.Column(db.String(20), nullable=False, default="Automatic")  # Automatic / Manual
    fuel_type = db.Column(db.String(20), nullable=False, default="Petrol")        # Petrol / Diesel / Hybrid / Electric

    # Category used for "Browse by category" (Sedan, SUV, Hatchback, Coupe, Convertible, Truck, Van)
    category = db.Column(db.String(30), nullable=False, default="Sedan")

    # Condition / price badge shown in top-right of the card
    price_rating = db.Column(db.String(20), nullable=False, default="Good Price")  # Great Price / Good Price / Fair Price
    condition = db.Column(db.String(20), nullable=False, default="Used")           # New / Used

    location = db.Column(db.String(100), nullable=False, default="Lagos, Nigeria")

    description = db.Column(db.Text, nullable=True)

    # Status: available (default) or sold. A sold car stays visible with a SOLD ribbon
    # rather than being deleted, unless the admin explicitly deletes it.
    status = db.Column(db.String(10), nullable=False, default="available")  # available / sold

    image_filename = db.Column(db.String(255), nullable=True)  # local upload (admin-added or demo)

    @property
    def has_image(self):
        return bool(self.image_filename)

    is_featured = db.Column(db.Boolean, default=False)

    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def formatted_price(self):
        return f"₦{self.price:,.0f}"

    @property
    def formatted_mileage(self):
        return f"{self.mileage_km:,} km"

    @property
    def title(self):
        return f"{self.year} {self.make} {self.model}"

    def __repr__(self):
        return f"<Car {self.title}>"
