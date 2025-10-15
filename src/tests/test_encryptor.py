from PIL import Image
from encryptor import xor_encrypt, swap_encrypt, swap_decrypt

def test_xor_roundtrip():
    img = Image.new("RGB", (4, 4), color=(10,20,30))
    key = 77
    enc = xor_encrypt(img, key)
    dec = xor_encrypt(enc, key)
    assert list(dec.getdata()) == list(img.getdata())

def test_swap_roundtrip():
    img = Image.new("RGB", (6, 5))
    # paint each pixel unique-ish
    pixels = []
    for y in range(5):
        for x in range(6):
            pixels.append(((x*10)%256, (y*20)%256, (x*y*5)%256))
    img.putdata(pixels)
    enc, seed = swap_encrypt(img, None)
    dec = swap_decrypt(enc, seed)
    assert list(dec.getdata()) == list(img.getdata())

