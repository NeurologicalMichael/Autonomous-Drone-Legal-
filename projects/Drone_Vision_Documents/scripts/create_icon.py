"""Create the crimson circular Windows application icon."""
from pathlib import Path

from PIL import Image, ImageDraw


root = Path(__file__).resolve().parents[1]
size = 512
image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)
draw.ellipse((28, 28, size - 28, size - 28), fill="#DC143C")
image.save(root / "assets" / "drone_vision.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
