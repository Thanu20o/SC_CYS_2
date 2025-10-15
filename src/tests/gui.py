import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import secrets
import os
from encryptor import xor_encrypt, swap_encrypt, swap_decrypt
from utils import load_image, save_image
import time

class ImageEncryptionApp:
    def __init__(self, root):
        self.root = root
        root.title(" IMAGE ENCRYPTION TOOL")
        root.configure(bg="#0b0b0b")

        # Top title
        title = tk.Label(root, text=" IMAGE ENCRYPTION",
                         font=("Courier", 18, "bold"), fg="#00fff0", bg="#0b0b0b")
        title.pack(pady=(10, 6))

        # Main frame: left controls, right preview + versions
        main = tk.Frame(root, bg="#0b0b0b")
        main.pack(padx=12, pady=8, fill="both", expand=True)

        # ========== LEFT: Controls ==========
        left = tk.Frame(main, bg="#0b0b0b")
        left.grid(row=0, column=0, sticky="n")

        # Mode selector
        tk.Label(left, text="Algorithm:", fg="#7effc7", bg="#0b0b0b", font=("Courier", 11)).grid(row=0, column=0, sticky="w")
        self.mode_var = tk.StringVar(value="xor")
        mode_box = ttk.Combobox(left, textvariable=self.mode_var, values=["xor", "swap"], state="readonly", width=10)
        mode_box.grid(row=0, column=1, padx=8, pady=6)

        # XOR key entry
        tk.Label(left, text="XOR Key (0-255):", fg="#7effc7", bg="#0b0b0b", font=("Courier", 11)).grid(row=1, column=0, sticky="w")
        self.key_entry = tk.Entry(left, width=10, font=("Courier", 11))
        self.key_entry.insert(0, "42")
        self.key_entry.grid(row=1, column=1, padx=8, pady=6)

        # Swap seed entry (optional). If left empty, GUI will generate and store seed.
        tk.Label(left, text="Swap Seed (optional):", fg="#7effc7", bg="#0b0b0b", font=("Courier", 11)).grid(row=2, column=0, sticky="w")
        self.seed_entry = tk.Entry(left, width=18, font=("Courier", 11))
        self.seed_entry.grid(row=2, column=1, padx=8, pady=6)

        # Buttons
        btn_frame = tk.Frame(left, bg="#0b0b0b")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=(6, 0))

        self.load_btn = tk.Button(btn_frame, text="LOAD IMAGE", width=12, font=("Courier", 10, "bold"),
                                  bg="#00cfe8", fg="black", command=self.load_image_ui)
        self.load_btn.grid(row=0, column=0, padx=6, pady=6)

        self.encrypt_btn = tk.Button(btn_frame, text="ENCRYPT", width=12, font=("Courier", 10, "bold"),
                                     bg="#00d36a", fg="black", command=self.encrypt_selected)
        self.encrypt_btn.grid(row=0, column=1, padx=6, pady=6)

        self.decrypt_btn = tk.Button(btn_frame, text="DECRYPT", width=12, font=("Courier", 10, "bold"),
                                     bg="#ff5959", fg="black", command=self.decrypt_selected)
        self.decrypt_btn.grid(row=1, column=0, padx=6, pady=6)

        self.save_btn = tk.Button(btn_frame, text="SAVE", width=12, font=("Courier", 10, "bold"),
                                  bg="#ffd24a", fg="black", command=self.save_selected)
        self.save_btn.grid(row=1, column=1, padx=6, pady=6)

        self.delete_btn = tk.Button(left, text="DELETE VERSION", width=26, font=("Courier", 10, "bold"),
                                    bg="#7b7b7b", fg="white", command=self.delete_selected)
        self.delete_btn.grid(row=4, column=0, columnspan=2, pady=(10,0))

        # Info label
        self.info_label = tk.Label(left, text="Load an image to start", fg="#99ffea", bg="#0b0b0b", font=("Courier", 10))
        self.info_label.grid(row=5, column=0, columnspan=2, pady=(8,0))

        # ========== RIGHT: Preview + Version list ==========
        right = tk.Frame(main, bg="#0b0b0b")
        right.grid(row=0, column=1, padx=(18,0), sticky="n")

        # Preview area (image)
        self.preview_label = tk.Label(right, bg="#0b0b0b")
        self.preview_label.pack(padx=6, pady=6)

        # Metadata area
        self.meta_label = tk.Label(right, text="", fg="#aaf0d1", bg="#0b0b0b", font=("Courier", 9))
        self.meta_label.pack(pady=(0,8))

        # Versions list
        tk.Label(right, text="Versions:", fg="#7effc7", bg="#0b0b0b", font=("Courier", 11)).pack(anchor="w")
        self.versions_list = tk.Listbox(right, width=40, height=10, activestyle="dotbox", selectmode="browse",
                                        bg="#121212", fg="#d6fff4", font=("Courier", 10))
        self.versions_list.pack(padx=6, pady=(4,10))
        self.versions_list.bind("<<ListboxSelect>>", self.on_version_select)

        # internal data: list of versions (dicts)
        # each: {'name', 'image' (PIL), 'algo', 'params' (dict), 'created'}
        self.versions = []

        # selected index
        self.selected_index = None

        # ensure combobox selection disables/enables inputs appropriately
        mode_box.bind("<<ComboboxSelected>>", lambda e: self._update_inputs_state())

        self._update_inputs_state()

    def _update_inputs_state(self):
        mode = self.mode_var.get()
        if mode == "xor":
            self.key_entry.configure(state="normal")
            self.seed_entry.configure(state="disabled")
        else:
            self.key_entry.configure(state="disabled")
            self.seed_entry.configure(state="normal")

    def load_image_ui(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
        if not path:
            return
        try:
            img = load_image(path)
        except Exception as e:
            messagebox.showerror("Load error", f"Failed to load image:\n{e}")
            return

        name = f"Original — {os.path.basename(path)}"
        version = {
            "name": name,
            "image": img,
            "algo": "original",
            "params": {},
            "created": time.time()
        }
        self.versions.append(version)
        self.versions_list.insert(tk.END, version["name"])
        self.versions_list.selection_clear(0, tk.END)
        last_index = self.versions_list.size() - 1
        self.versions_list.selection_set(last_index)
        self.versions_list.activate(last_index)
        self.on_version_select()
        self.info_label.config(text=f"Loaded {os.path.basename(path)}")

    def _get_thumbnail_tk(self, pil_img, max_size=(420, 420)):
        img = pil_img.copy()
        img.thumbnail(max_size)
        return ImageTk.PhotoImage(img)

    def on_version_select(self, event=None):
        sel = self.versions_list.curselection()
        if not sel:
            self.selected_index = None
            self.preview_label.config(image="", text="No image")
            self.meta_label.config(text="")
            return
        idx = sel[0]
        self.selected_index = idx
        version = self.versions[idx]
        tkimg = self._get_thumbnail_tk(version["image"])
        self.preview_label.configure(image=tkimg)
        self.preview_label.image = tkimg
        # metadata
        meta_text = f"Name: {version['name']}  |  Algo: {version['algo'].upper()}"
        if version["params"]:
            meta_text += "  |  " + ", ".join([f"{k}={v}" for k, v in version["params"].items()])
        self.meta_label.config(text=meta_text)

    def _get_selected_version(self):
        if self.selected_index is None:
            # if none selected, try last
            if not self.versions:
                return None, None
            idx = len(self.versions) - 1
            return self.versions[idx], idx
        return self.versions[self.selected_index], self.selected_index

    def encrypt_selected(self):
        sel, idx = self._get_selected_version()
        if sel is None:
            messagebox.showwarning("No image", "Load an image first.")
            return

        mode = self.mode_var.get()
        try:
            if mode == "xor":
                # read key
                try:
                    key = int(self.key_entry.get())
                    if not (0 <= key <= 255):
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Invalid key", "XOR key must be integer 0-255.")
                    return
                new_img = xor_encrypt(sel["image"], key)
                name = f"XOR_{key} — from {sel['name']}"
                params = {"key": key}
            else:  # swap
                seed_text = self.seed_entry.get().strip()
                if seed_text:
                    try:
                        seed = int(seed_text)
                    except ValueError:
                        messagebox.showerror("Invalid seed", "Seed must be an integer.")
                        return
                else:
                    # generate a random seed and show it to the user afterwards
                    seed = secrets.randbelow(1 << 62)
                new_img, used_seed = swap_encrypt(sel["image"], seed)
                name = f"SWAP_{used_seed} — from {sel['name']}"
                params = {"seed": used_seed}
        except Exception as exc:
            messagebox.showerror("Error", f"Encryption failed:\n{exc}")
            return

        version = {"name": name, "image": new_img, "algo": mode, "params": params, "created": time.time()}
        self.versions.append(version)
        self.versions_list.insert(tk.END, version["name"])
        last_index = self.versions_list.size() - 1
        self.versions_list.selection_clear(0, tk.END)
        self.versions_list.selection_set(last_index)
        self.versions_list.activate(last_index)
        self.on_version_select()
        self.info_label.config(text=f"Encrypted ({mode.upper()}) — version saved in memory.")
        if mode == "swap":
            messagebox.showinfo("Swap Seed", f"Swap seed used: {params['seed']}\nSave this seed if you want to decrypt later.")

    def decrypt_selected(self):
        sel, idx = self._get_selected_version()
        if sel is None:
            messagebox.showwarning("No image", "Load an image first.")
            return

        algo = sel["algo"]
        if algo == "original":
            messagebox.showinfo("No decryption", "Selected version is original (nothing to decrypt).")
            return

        try:
            if algo == "xor":
                key = sel["params"].get("key")
                if key is None:
                    messagebox.showerror("Missing key", "This XOR version doesn't have a stored key.")
                    return
                new_img = xor_encrypt(sel["image"], key)  # XOR is symmetric
                name = f"DECRYPTED_XOR_{key} — from {sel['name']}"
                params = {"from": sel["name"], "key": key}
            elif algo == "swap":
                seed = sel["params"].get("seed")
                if seed is None:
                    messagebox.showerror("Missing seed", "This SWAP version doesn't have a stored seed.")
                    return
                new_img = swap_decrypt(sel["image"], seed)
                name = f"DECRYPTED_SWAP_{seed} — from {sel['name']}"
                params = {"from": sel["name"], "seed": seed}
            else:
                messagebox.showerror("Unknown algo", f"Cannot decrypt algo: {algo}")
                return
        except Exception as exc:
            messagebox.showerror("Decrypt failed", f"Decryption failed:\n{exc}")
            return

        version = {"name": name, "image": new_img, "algo": "decrypted", "params": params, "created": time.time()}
        self.versions.append(version)
        self.versions_list.insert(tk.END, version["name"])
        last_index = self.versions_list.size() - 1
        self.versions_list.selection_clear(0, tk.END)
        self.versions_list.selection_set(last_index)
        self.versions_list.activate(last_index)
        self.on_version_select()
        self.info_label.config(text=f"Decrypted — new version saved in memory.")

    def save_selected(self):
        sel, idx = self._get_selected_version()
        if sel is None:
            messagebox.showwarning("No image", "Load an image first.")
            return
        suggested = sel["name"].replace(" ", "_").replace("/", "_")
        path = filedialog.asksaveasfilename(defaultextension=".png", initialfile=suggested + ".png",
                                            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), ("BMP", "*.bmp")])
        if not path:
            return
        try:
            save_image(sel["image"], path)
            self.info_label.config(text=f"Saved: {os.path.basename(path)}")
            messagebox.showinfo("Saved", f"Image saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Save error", f"Saving failed:\n{exc}")

    def delete_selected(self):
        sel, idx = self._get_selected_version()
        if sel is None:
            messagebox.showwarning("No image", "No version to delete.")
            return
        confirm = messagebox.askyesno("Delete version", f"Delete version:\n{sel['name']} ?")
        if not confirm:
            return
        # remove from lists
        del self.versions[idx]
        self.versions_list.delete(idx)
        # select previous if possible
        size = self.versions_list.size()
        if size == 0:
            self.selected_index = None
            self.preview_label.config(image="", text="No image")
            self.meta_label.config(text="")
            self.info_label.config(text="No versions available.")
            return
        new_idx = max(0, idx - 1)
        self.versions_list.selection_set(new_idx)
        self.versions_list.activate(new_idx)
        self.on_version_select()
        self.info_label.config(text="Version deleted.")

if __name__ == "__main__":
    root = tk.Tk()
    # make ttk look slightly nicer
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    app = ImageEncryptionApp(root)
    root.mainloop()
