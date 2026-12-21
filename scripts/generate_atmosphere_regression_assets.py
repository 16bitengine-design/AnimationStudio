#!/usr/bin/env python3
"""Create deterministic synthetic layers for the Remotion atmosphere regression."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "video" / "public" / "atmosphere-regression"
ROOT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
palette = [(18 + i * 2, 34 + i * 3, 52 + i * 4, 255) for i in range(9)]
for i, color in enumerate(palette, 1):
    Image.new("RGBA", (W, H), color).save(ROOT / f"background-{i}.png")
environment = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(environment).rectangle((0, 1510, W, H), fill=(35, 48, 57, 255))
environment.save(ROOT / "environment.png")
subject = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(subject).rounded_rectangle((430, 1260, 650, 1500), radius=35, fill=(235, 90, 45, 255))
subject.save(ROOT / "subject.png")
rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(rain)
for row in range(-80, H + 100, 34):
    for col in range(80, W + 80, 42):
        x = col + ((row // 34) % 3) * 7
        draw.line((x, row, x - 13, row + 28), fill=(245, 250, 255, 235), width=3)
rain.save(ROOT / "rain.png")
print(f"Generated deterministic atmosphere regression assets in {ROOT}")
