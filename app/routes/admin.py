from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Car
from app.constants import CATEGORIES, MAKES, TRANSMISSIONS, FUEL_TYPES, PRICE_RATINGS, CONDITIONS
from app.utils import save_car_image, delete_car_image

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@login_required
def dashboard():
    status_filter = request.args.get("status", "all")
    query = Car.query
    if status_filter == "available":
        query = query.filter_by(status="available")
    elif status_filter == "sold":
        query = query.filter_by(status="sold")

    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(Car.posted_at.desc()).paginate(page=page, per_page=15, error_out=False)

    stats = {
        "total": Car.query.count(),
        "available": Car.query.filter_by(status="available").count(),
        "sold": Car.query.filter_by(status="sold").count(),
    }
    return render_template(
        "admin/dashboard.html",
        cars=pagination.items,
        pagination=pagination,
        stats=stats,
        status_filter=status_filter,
    )


def _form_options():
    return dict(
        categories=CATEGORIES,
        makes=MAKES,
        transmissions=TRANSMISSIONS,
        fuel_types=FUEL_TYPES,
        price_ratings=PRICE_RATINGS,
        conditions=CONDITIONS,
    )


@admin_bp.route("/cars/new", methods=["GET", "POST"])
@login_required
def add_car():
    if request.method == "POST":
        try:
            image_filename = save_car_image(request.files.get("image"))

            car = Car(
                make=request.form["make"].strip(),
                model=request.form["model"].strip(),
                year=int(request.form["year"]),
                price=float(request.form["price"]),
                mileage_km=int(request.form.get("mileage_km") or 0),
                transmission=request.form["transmission"],
                fuel_type=request.form["fuel_type"],
                category=request.form["category"],
                price_rating=request.form["price_rating"],
                condition=request.form["condition"],
                location=request.form.get("location", "").strip() or "Lagos, Nigeria",
                description=request.form.get("description", "").strip(),
                is_featured=bool(request.form.get("is_featured")),
                image_filename=image_filename,
            )
            db.session.add(car)
            db.session.commit()
            flash(f"{car.title} was added to the listings.", "success")
            return redirect(url_for("admin.dashboard"))

        except ValueError as e:
            flash(str(e), "error")
        except KeyError as e:
            flash(f"Missing required field: {e}", "error")

    return render_template("admin/car_form.html", car=None, **_form_options())


@admin_bp.route("/cars/<int:car_id>/edit", methods=["GET", "POST"])
@login_required
def edit_car(car_id):
    car = Car.query.get_or_404(car_id)

    if request.method == "POST":
        try:
            new_image = request.files.get("image")
            if new_image and new_image.filename:
                filename = save_car_image(new_image)
                delete_car_image(car.image_filename)
                car.image_filename = filename

            car.make = request.form["make"].strip()
            car.model = request.form["model"].strip()
            car.year = int(request.form["year"])
            car.price = float(request.form["price"])
            car.mileage_km = int(request.form.get("mileage_km") or 0)
            car.transmission = request.form["transmission"]
            car.fuel_type = request.form["fuel_type"]
            car.category = request.form["category"]
            car.price_rating = request.form["price_rating"]
            car.condition = request.form["condition"]
            car.location = request.form.get("location", "").strip() or car.location
            car.description = request.form.get("description", "").strip()
            car.is_featured = bool(request.form.get("is_featured"))

            db.session.commit()
            flash(f"{car.title} was updated.", "success")
            return redirect(url_for("admin.dashboard"))

        except ValueError as e:
            flash(str(e), "error")

    return render_template("admin/car_form.html", car=car, **_form_options())


@admin_bp.route("/cars/<int:car_id>/mark-sold", methods=["POST"])
@login_required
def mark_sold(car_id):
    car = Car.query.get_or_404(car_id)
    car.status = "sold"
    db.session.commit()
    flash(f"{car.title} marked as SOLD.", "success")
    return redirect(request.referrer or url_for("admin.dashboard"))


@admin_bp.route("/cars/<int:car_id>/relist", methods=["POST"])
@login_required
def relist(car_id):
    car = Car.query.get_or_404(car_id)
    car.status = "available"
    db.session.commit()
    flash(f"{car.title} is available again.", "success")
    return redirect(request.referrer or url_for("admin.dashboard"))


@admin_bp.route("/cars/<int:car_id>/delete", methods=["POST"])
@login_required
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    delete_car_image(car.image_filename)
    title = car.title
    db.session.delete(car)
    db.session.commit()
    flash(f"{title} was deleted.", "info")
    return redirect(url_for("admin.dashboard"))
