from PIL import Image
import os

def load_image(path: str) -> Image.Image:
    img = Image.open(path)
    # ensure RGB so encryption functions behave consistently
    return img.convert("RGB")

def save_image(image, path: str):
    # Ensure folder exists
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
    # Choose format from extension if possible
    ext = os.path.splitext(path)[1].lower()
    fmt = "PNG"
    if ext in [".jpg", ".jpeg"]:
        fmt = "JPEG"
    elif ext == ".bmp":
        fmt = "BMP"
    image.save(path, fmt)


