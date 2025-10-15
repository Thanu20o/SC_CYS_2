from PIL import Image
import random
from typing import Tuple, Optional

def xor_encrypt(image: Image.Image, key: int) -> Image.Image:
    """XOR every RGB component with key (0-255). Symmetric operation (same function decrypts)."""
    img = image.convert("RGB")
    pixels = list(img.getdata())
    out = [(r ^ key, g ^ key, b ^ key) for (r, g, b) in pixels]
    result = Image.new("RGB", img.size)
    result.putdata(out)
    return result

def swap_encrypt(image: Image.Image, seed: Optional[int] = None) -> Tuple[Image.Image, int]:
    """
    Deterministic pixel permutation encryption using a seed.
    Returns (encrypted_image, seed_used). If seed is None, a random seed is generated.
    The seed is required to decrypt.
    """
    img = image.convert("RGB")
    pixels = list(img.getdata())
    n = len(pixels)

    if seed is None:
        # generate a large random seed
        seed = random.randrange(1 << 62)

    rng = random.Random(seed)
    indices = list(range(n))
    rng.shuffle(indices)

    # encrypted_pixels[new_pos] = original_pixels[orig_pos]
    encrypted_pixels = [None] * n
    for new_pos, orig_pos in enumerate(indices):
        encrypted_pixels[new_pos] = pixels[orig_pos]

    result = Image.new("RGB", img.size)
    result.putdata(encrypted_pixels)
    return result, seed

def swap_decrypt(image: Image.Image, seed: int) -> Image.Image:
    """
    Reverse the deterministic swap encryption using same seed.
    """
    img = image.convert("RGB")
    pixels = list(img.getdata())
    n = len(pixels)

    rng = random.Random(seed)
    indices = list(range(n))
    rng.shuffle(indices)

    # reverse: decrypted_pixels[orig_pos] = encrypted_pixels[new_pos]
    decrypted_pixels = [None] * n
    for new_pos, orig_pos in enumerate(indices):
        decrypted_pixels[orig_pos] = pixels[new_pos]

    result = Image.new("RGB", img.size)
    result.putdata(decrypted_pixels)
    return result



