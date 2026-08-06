"""
Generates 50 distinct flat-illustration car images for demo purposes.
These are original vector-style illustrations (not photos), so there's no
copyright concern using them as placeholder content. Swap them out with real
photos via the admin "Edit" screen whenever you like.

Run:
    python generate_demo_images.py
Images are written to app/static/uploads/demo_XX.jpg
"""
import os
import random
from PIL import Image, ImageDraw

_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(_PROJECT_ROOT, "app", "static", "uploads")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 900, 675  # 4:3 to match the car card aspect ratio

# Body color / background pairings, echoing the site's palette but varied
PALETTES = [
    {"bg": "#F4E7D3", "body": "#10192B", "window": "#8FA3C4", "wheel": "#20242C"},
    {"bg": "#DCEAE1", "body": "#2E9E5C", "window": "#EAF6EF", "wheel": "#12261B"},
    {"bg": "#F7DFDD", "body": "#C94F4F", "window": "#F6E9E3", "wheel": "#1E1414"},
    {"bg": "#E4E9F5", "body": "#3E5C99", "window": "#DCE6F7", "wheel": "#151B29"},
    {"bg": "#FBEAD2", "body": "#E8A33D", "window": "#FFF4E0", "wheel": "#241A0B"},
    {"bg": "#E9E4F2", "body": "#6B4FA3", "window": "#EFE9F8", "wheel": "#19131F"},
    {"bg": "#DDEFF0", "body": "#2F8F98", "window": "#E7F6F7", "wheel": "#0F2224"},
    {"bg": "#F2E3E9", "body": "#A34B72", "window": "#F8ECF1", "wheel": "#1F0F17"},
    {"bg": "#EDEDED", "body": "#4B5A70", "window": "#F5F6FA", "wheel": "#101319"},
    {"bg": "#FCE9D8", "body": "#D96C2B", "window": "#FFF1E3", "wheel": "#231205"},
]

random.seed(42)


def draw_car(draw, palette, body_style="sedan"):
    ground_y = H * 0.74
    body_top = H * 0.42 if body_style != "truck" else H * 0.38

    # ground shadow
    draw.ellipse(
        [W * 0.12, ground_y + H * 0.03, W * 0.88, ground_y + H * 0.11],
        fill=_darken(palette["bg"], 0.92),
    )

    # main body
    draw.rounded_rectangle(
        [W * 0.06, body_top, W * 0.94, ground_y], radius=H * 0.05, fill=palette["body"]
    )

    # cabin / roof
    if body_style in ("sedan", "coupe", "hatchback"):
        draw.polygon(
            [
                (W * 0.26, body_top + 2),
                (W * 0.37, H * 0.20),
                (W * 0.68, H * 0.20),
                (W * 0.80, body_top + 2),
            ],
            fill=palette["body"],
        )
        draw.polygon(
            [(W * 0.31, body_top - 2), (W * 0.40, H * 0.25), (W * 0.50, H * 0.25), (W * 0.47, body_top - 2)],
            fill=palette["window"],
        )
        draw.polygon(
            [(W * 0.53, body_top - 2), (W * 0.50, H * 0.25), (W * 0.62, H * 0.25), (W * 0.71, body_top - 2)],
            fill=palette["window"],
        )
    elif body_style == "suv" or body_style == "van":
        top = H * 0.16 if body_style == "van" else H * 0.20
        draw.polygon(
            [(W * 0.20, body_top + 2), (W * 0.24, top), (W * 0.78, top), (W * 0.82, body_top + 2)],
            fill=palette["body"],
        )
        draw.rectangle([W * 0.27, top + 6, W * 0.49, body_top - 4], fill=palette["window"])
        draw.rectangle([W * 0.53, top + 6, W * 0.75, body_top - 4], fill=palette["window"])
    elif body_style == "truck":
        draw.polygon(
            [(W * 0.10, body_top + 2), (W * 0.16, H * 0.22), (W * 0.44, H * 0.22), (W * 0.48, body_top + 2)],
            fill=palette["body"],
        )
        draw.rectangle([W * 0.20, H * 0.27, W * 0.42, body_top - 4], fill=palette["window"])
        # truck bed
        draw.rectangle([W * 0.52, body_top - H * 0.10, W * 0.90, body_top + 4], fill=_darken(palette["body"], 0.85))
    elif body_style == "convertible":
        draw.rounded_rectangle(
            [W * 0.30, H * 0.30, W * 0.72, body_top + 2], radius=H * 0.02, fill=_darken(palette["body"], 0.85)
        )
        draw.polygon(
            [(W * 0.34, H * 0.31), (W * 0.40, H * 0.30), (W * 0.62, H * 0.30), (W * 0.68, H * 0.31)],
            fill=palette["window"],
        )

    # wheels
    wheel_r = H * 0.085
    for cx in (W * 0.24, W * 0.76):
        draw.ellipse([cx - wheel_r, ground_y - wheel_r, cx + wheel_r, ground_y + wheel_r], fill=palette["wheel"])
        hub_r = wheel_r * 0.42
        draw.ellipse([cx - hub_r, ground_y - hub_r, cx + hub_r, ground_y + hub_r], fill="#C7CEDC")

    # headlight + taillight accents
    draw.ellipse([W * 0.885, body_top + (ground_y - body_top) * 0.28, W * 0.925, body_top + (ground_y - body_top) * 0.48],
                 fill="#FFE9B8")
    draw.ellipse([W * 0.075, body_top + (ground_y - body_top) * 0.28, W * 0.115, body_top + (ground_y - body_top) * 0.48],
                 fill="#E8555A")


def _darken(hex_color, factor):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return f"#{int(r*factor):02x}{int(g*factor):02x}{int(b*factor):02x}"


BODY_STYLES = ["sedan", "suv", "hatchback", "coupe", "convertible", "truck", "van"]


def generate(n=50):
    filenames = []
    for i in range(1, n + 1):
        palette = PALETTES[i % len(PALETTES)]
        style = BODY_STYLES[i % len(BODY_STYLES)]

        img = Image.new("RGB", (W, H), palette["bg"])
        draw = ImageDraw.Draw(img)
        draw_car(draw, palette, style)

        filename = f"demo_{i:02d}.jpg"
        img.save(os.path.join(OUT_DIR, filename), quality=87, optimize=True)
        filenames.append(filename)

    print(f"✔ Generated {len(filenames)} placeholder images in {OUT_DIR}")
    return filenames


if __name__ == "__main__":
    generate(50)
