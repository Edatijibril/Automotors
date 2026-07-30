from flask import Blueprint, render_template, request
from app.models import Car
from app.constants import MAKES, CATEGORIES, PRICE_RATINGS

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    query = Car.query

    make = request.args.get("make", "").strip()
    model = request.args.get("model", "").strip()
    category = request.args.get("category", "").strip()
    condition = request.args.get("condition", "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    status = request.args.get("status", "").strip()  # optional: "sold" to browse sold cars

    if make:
        query = query.filter(Car.make.ilike(f"%{make}%"))
    if model:
        query = query.filter(Car.model.ilike(f"%{model}%"))
    if category:
        query = query.filter(Car.category == category)
    if condition:
        query = query.filter(Car.condition == condition)
    if min_price is not None:
        query = query.filter(Car.price >= min_price)
    if max_price is not None:
        query = query.filter(Car.price <= max_price)

    # By default, hide sold cars from the main grid unless explicitly requested
    if status == "sold":
        query = query.filter(Car.status == "sold")
    else:
        query = query.filter(Car.status == "available")

    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(Car.posted_at.desc()).paginate(page=page, per_page=12, error_out=False)

    # Build a plain dict of the current filters WITHOUT 'page', so pagination
    # links can safely do url_for(..., page=N, **filters) without a duplicate
    # 'page' keyword argument.
    filters = request.args.to_dict()
    filters.pop("page", None)

    # Category counts for the "Browse by category" strip
    category_counts = {}
    for c in CATEGORIES:
        category_counts[c] = Car.query.filter_by(category=c, status="available").count()

    featured = (
        Car.query.filter_by(status="available", is_featured=True)
        .order_by(Car.posted_at.desc())
        .limit(4)
        .all()
    )
    if len(featured) < 4:
        # top up with the newest available listings if not enough are marked featured
        extra = (
            Car.query.filter_by(status="available")
            .order_by(Car.posted_at.desc())
            .limit(4)
            .all()
        )
        for car in extra:
            if car not in featured:
                featured.append(car)
            if len(featured) == 4:
                break

    return render_template(
        "index.html",
        cars=pagination.items,
        pagination=pagination,
        featured=featured,
        category_counts=category_counts,
        makes=MAKES,
        filters=filters,
    )


@main_bp.route("/car/<int:car_id>")
def car_detail(car_id):
    car = Car.query.get_or_404(car_id)
    similar = (
        Car.query.filter(
            Car.category == car.category, Car.id != car.id, Car.status == "available"
        )
        .limit(4)
        .all()
    )
    return render_template("car_detail.html", car=car, similar=similar)
