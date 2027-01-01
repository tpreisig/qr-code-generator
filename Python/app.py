import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlsplit

import pyqrcode
from PIL import Image, ImageTk
from io import BytesIO


class QRCodeGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Code Generator")
        self.root.geometry("520x680")
        self.root.minsize(440, 600)

        # Keep the full-size image for saving and the Tk image for display.
        self.qr_image = None
        self.preview_photo = None

        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=24)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="QR Code Generator",
            font=("Arial", 22, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Enter a web address to create a scannable QR code.",
        ).pack(anchor="w", pady=(4, 20))

        form = ttk.Frame(main)
        form.pack(fill="x")

        ttk.Label(form, text="Link name").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        self.name_entry = ttk.Entry(form)
        self.name_entry.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.name_entry.insert(0, "My QR code")

        ttk.Label(form, text="Web address").grid(
            row=2, column=0, sticky="w", pady=(0, 6)
        )
        self.url_entry = ttk.Entry(form)
        self.url_entry.grid(row=3, column=0, sticky="ew")
        self.url_entry.insert(0, "example.com")
        self.url_entry.bind("<Return>", lambda _event: self.generate())

        form.columnconfigure(0, weight=1)

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=16)

        ttk.Button(
            buttons,
            text="Generate QR code",
            command=self.generate,
        ).pack(side="left")

        self.save_button = ttk.Button(
            buttons,
            text="Save PNG",
            command=self.save_qr,
            state="disabled",
        )
        self.save_button.pack(side="left", padx=(8, 0))

        self.preview = ttk.Label(
            main,
            text="Your QR code will appear here.",
            anchor="center",
            relief="groove",
        )
        self.preview.pack(fill="both", expand=True, pady=(0, 12))

        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(
            main,
            textvariable=self.status_var,
            wraplength=460,
        ).pack(anchor="w")

    def _normalize_url(self, raw_url):
        url = raw_url.strip()

        if not url:
            raise ValueError("Enter a web address first.")

        # Let users enter example.com instead of requiring https://example.com.
        if "://" not in url:
            url = "https://" + url

        parts = urlsplit(url)

        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError(
                "Enter a valid web address, such as example.com "
                "or https://example.com."
            )

        return url

    def generate(self):
        try:
            url = self._normalize_url(self.url_entry.get())

            # Create the QR code and render it to an in-memory PNG.
            qr = pyqrcode.create(url, error="M")
            buffer = BytesIO()
            qr.png(buffer, scale=8, quiet_zone=4)
            buffer.seek(0)

            # Convert the PNG into a Pillow image for previewing and saving.
            with Image.open(buffer) as image:
                self.qr_image = image.convert("RGB")

            preview_image = self.qr_image.copy()
            preview_image.thumbnail((320, 320), Image.Resampling.LANCZOS)

            # Keep a reference: Tkinter needs the PhotoImage object to remain alive.
            self.preview_photo = ImageTk.PhotoImage(preview_image)
            self.preview.configure(image=self.preview_photo, text="")

            self.save_button.configure(state="normal")
            self.status_var.set(f"QR code created for: {url}")

        except (ValueError, OSError, ImportError) as error:
            messagebox.showerror("Could not create QR code", str(error))
            self.status_var.set("QR code was not created.")

    def save_qr(self):
        if self.qr_image is None:
            return

        # Make a safe suggested filename from the link name.
        name = self.name_entry.get().strip() or "qr_code"
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._-")
        if not safe_name:
            safe_name = "qr_code"

        filepath = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save QR code",
            initialfile=f"{safe_name}.png",
            defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
        )

        # An empty path means the user cancelled the dialog.
        if not filepath:
            return

        try:
            self.qr_image.save(filepath, format="PNG")
            self.status_var.set(f"Saved QR code to: {filepath}")
        except OSError as error:
            messagebox.showerror("Could not save QR code", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = QRCodeGenerator(root)
    root.mainloop()