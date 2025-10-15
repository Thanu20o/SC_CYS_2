import sys

def run_cli():
    import argparse
    from utils import load_image, save_image
    from encryptor import xor_encrypt, swap_encrypt

    parser = argparse.ArgumentParser(description="Simple Image Encryption Tool")
    parser.add_argument("mode", choices=["xor", "swap"], help="Encryption mode")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("output", help="Output image path")
    parser.add_argument("--key", type=int, default=42, help="Key for XOR encryption (0-255)")
    parser.add_argument("--seed", type=int, default=None, help="Seed for swap encryption (optional)")

    args = parser.parse_args()

    img = load_image(args.input)
    if args.mode == "xor":
        if not (0 <= args.key <= 255):
            raise ValueError("Key must be 0-255")
        out = xor_encrypt(img, args.key)
        save_image(out, args.output)
        print(f"Saved XOR image to {args.output}")
    else:
        out, used_seed = swap_encrypt(img, args.seed)
        save_image(out, args.output)
        print(f"Saved SWAP image to {args.output} (seed={used_seed})")


def run_gui():
    import tkinter as tk
    from gui import ImageEncryptionApp
    root = tk.Tk()
    app = ImageEncryptionApp(root)
    root.mainloop()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli()
    else:
        run_gui()



