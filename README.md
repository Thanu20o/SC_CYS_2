# Image Encryptor (pixel-manipulation)

Simple image encryption/decryption tool using pixel-level operations.

Features:
- Methods: xor (bytewise XOR), add (byte addition modulo 256), swap (swap pixel positions with PRNG).
- GUI (Tkinter) to open, preview, encrypt/decrypt, and save images.
- Tests included for roundtrip verification.

Requirements:
- Python 3.8+
- Pillow

Install:
pip install -r requirements.txt

Run GUI (from src/):
python main.py

Run tests:
pytest src/tests
