"""
Shared demo-car data generator, used by both seed.py (manual local setup)
and the automatic startup bootstrap in app/__init__.py (used on hosts like
Render's free tier where there's no shell access to run seed.py manually).
"""
import random

# Category order must match BODY_STYLES in generate_demo_images.py so each
# listing gets a visually matching illustration (e.g. an SUV listing gets an
# SUV-shaped placeholder image).
CATEGORY_CYCLE = ["Sedan", "SUV", "Hatchback", "Coupe", "Convertible", "Truck", "Van"]

CAR_CATALOG = {
    "Sedan": [("Toyota", "Camry"), ("Toyota", "Corolla"), ("Honda", "Accord"), ("Honda", "Civic"),
              ("Hyundai", "Elantra"), ("Kia", "Optima"), ("Nissan", "Altima"),
              ("Mercedes-Benz", "C300"), ("BMW", "320i"), ("Volkswagen", "Passat")],
    "SUV": [("Lexus", "RX 350"), ("Toyota", "Highlander"), ("Honda", "CR-V"), ("Hyundai", "Tucson"),
            ("Kia", "Sportage"), ("Nissan", "X-Trail"), ("Ford", "Explorer"), ("BMW", "X5"),
            ("Mercedes-Benz", "GLE"), ("Mazda", "CX-5")],
    "Hatchback": [("Toyota", "Yaris"), ("Honda", "Fit"), ("Volkswagen", "Golf"), ("Kia", "Rio"),
                  ("Hyundai", "i20"), ("Peugeot", "208"), ("Ford", "Focus"), ("Mazda", "2"),
                  ("Nissan", "Micra"), ("Toyota", "Vitz")],
    "Coupe": [("Ford", "Mustang"), ("BMW", "4 Series"), ("Mercedes-Benz", "C-Class Coupe"),
              ("Toyota", "86"), ("Honda", "Civic Si"), ("Hyundai", "Veloster"), ("Nissan", "370Z"),
              ("Lexus", "RC"), ("Kia", "Stinger"), ("Mazda", "MX-5")],
    "Convertible": [("Ford", "Mustang GT Convertible"), ("BMW", "Z4"), ("Mercedes-Benz", "SLK"),
                     ("Mazda", "MX-5 Miata"), ("Volkswagen", "Beetle Convertible"),
                     ("Audi", "A5 Cabriolet"), ("Peugeot", "206 CC"), ("Toyota", "Solara"),
                     ("Mini", "Cooper Convertible"), ("Nissan", "370Z Roadster")],
    "Truck": [("Ford", "F-150 XLT"), ("Toyota", "Hilux"), ("Nissan", "Navara"), ("Ford", "Ranger"),
              ("Mitsubishi", "L200"), ("Isuzu", "D-Max"), ("Toyota", "Tundra"), ("Ford", "F-250"),
              ("Mazda", "BT-50"), ("Toyota", "Hilux Revo")],
    "Van": [("Toyota", "Hiace"), ("Ford", "Transit"), ("Honda", "Odyssey"), ("Toyota", "Sienna"),
            ("Hyundai", "H1"), ("Mercedes-Benz", "Sprinter"), ("Kia", "Carnival"),
            ("Nissan", "NV350"), ("Volkswagen", "Transporter"), ("Peugeot", "Boxer")],
}

LOCATIONS = [
    "Lagos, Nigeria", "Abuja, Nigeria", "Port Harcourt, Nigeria", "Ibadan, Nigeria",
    "Kano, Nigeria", "Enugu, Nigeria", "Benin City, Nigeria", "Kaduna, Nigeria",
]

PRICE_RATING_WEIGHTS = [("Great Price", 0.25), ("Good Price", 0.5), ("Fair Price", 0.25)]


def _weighted_choice(rng, pairs):
    r = rng.random()
    cum = 0
    for value, weight in pairs:
        cum += weight
        if r <= cum:
            return value
    return pairs[-1][0]


def generate_sample_cars(n=50, seed=42):
    rng = random.Random(seed)
    cars = []
    for i in range(1, n + 1):
        category = CATEGORY_CYCLE[(i - 1) % len(CATEGORY_CYCLE)]
        make, model = rng.choice(CAR_CATALOG[category])
        year = rng.randint(2015, 2023)
        base_price = {
            "Sedan": 12_000_000, "SUV": 20_000_000, "Hatchback": 8_500_000,
            "Coupe": 17_000_000, "Convertible": 22_000_000, "Truck": 16_000_000, "Van": 14_000_000,
        }[category]
        age_factor = max(0.5, 1 - (2024 - year) * 0.06)
        price = round(base_price * age_factor * rng.uniform(0.85, 1.25), -4)
        mileage = int(max(2000, (2024 - year) * rng.randint(6000, 15000)))
        transmission = _weighted_choice(rng, [("Automatic", 0.8), ("Manual", 0.2)])
        fuel_type = _weighted_choice(rng, [("Petrol", 0.75), ("Diesel", 0.15), ("Hybrid", 0.08), ("Electric", 0.02)])
        condition = "New" if year >= 2023 and rng.random() < 0.3 else "Used"
        price_rating = _weighted_choice(rng, PRICE_RATING_WEIGHTS)
        location = rng.choice(LOCATIONS)
        is_featured = i <= 6  # first 6 show under "Featured listings"
        status = "sold" if i in (7, 15, 23, 31, 39) else "available"  # a handful marked sold for demo

        cars.append(dict(
            make=make, model=model, year=year, price=price, mileage_km=mileage,
            transmission=transmission, fuel_type=fuel_type, category=category,
            price_rating=price_rating, condition=condition, location=location,
            is_featured=is_featured, status=status,
            image_filename=f"demo_{i:02d}.jpg",
            description=(
                f"{condition} {make} {model} in good condition. "
                f"{'One owner, ' if rng.random() < 0.5 else ''}"
                f"{'full service history, ' if rng.random() < 0.4 else ''}"
                "ready for a test drive."
            ),
        ))
    return cars
