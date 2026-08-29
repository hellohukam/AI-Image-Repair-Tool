"""
AI Image Repair Tool — Forensic Header & Metadata Repair for Images
===================================================================
Desktop GUI utility for repairing corrupted, truncated, and malformed
AI-generated images (Midjourney, Stable Diffusion, DALL-E, ComfyUI)
that fail to load in Adobe Illustrator, Photoshop, or InDesign.
"""

import os
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageFile, ImageOps
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

# Allow loading of truncated image streams
ImageFile.LOAD_TRUNCATED_IMAGES = True

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}


def repair_single_image(src_path: Path, dest_path: Path, convert_rgb: bool = True) -> Tuple[bool, str]:
    """
    Forensically parses and rebuilds the image stream, removing corrupt markers and repairing EOF/IEND.
    """
    ext = src_path.suffix.lower()
    tmp_dest = dest_path.with_suffix(f"{dest_path.suffix}.tmp_repair")

    try:
        with Image.open(src_path) as img:
            # Force decode of full pixel buffer into memory
            img.load()

            # Auto-orient based on EXIF before stripping malformed chunks
            try:
                img = ImageOps.exif_transpose(img)
            except Exception:
                pass

            if ext in {".jpg", ".jpeg"}:
                if img.mode not in ("RGB", "L"):
                    img = img.convert("RGB")
                img.save(
                    tmp_dest,
                    format="JPEG",
                    quality=100,
                    subsampling=0,
                    optimize=True,
                )
            elif ext == ".png":
                # Ensure RGBA / RGB mode compatibility
                if img.mode not in ("RGB", "RGBA", "L", "LA"):
                    img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
                img.save(tmp_dest, format="PNG", optimize=True)
            elif ext == ".webp":
                img.save(tmp_dest, format="WEBP", quality=100, lossless=True)
            else:
                img.save(tmp_dest, optimize=True)

        if dest_path.exists() and dest_path != src_path:
            dest_path.unlink()

        os.replace(tmp_dest, dest_path)
        return True, "OK"
    except Exception as err:
        if tmp_dest.exists():
            try:
                tmp_dest.unlink()
            except OSError:
                pass
        return False, str(err)


class ImageRepairApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Image Repair Tool — Adobe Placement Fixer")
        self.geometry("720x680")
        self.minsize(660, 580)
        self.configure(padx=16, pady=14)

        self.input_path = tk.StringVar()
        self.input_is_folder = tk.BooleanVar(value=True)
        self.output_mode = tk.StringVar(value="subfolder")  # "subfolder" or "inplace"
        self.backup_var = tk.BooleanVar(value=True)
        self.running = False

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.configure("TButton", padding=5, font=("Segoe UI", 9))
        style.configure("TLabelframe", padding=10)
        style.configure("Header.TLabel", font=("Segoe UI", 15, "bold"))

        # Header Title
        ttk.Label(self, text="🛠️ AI Image Forensic Repair Tool", style="Header.TLabel").pack(anchor="w", pady=(0, 4))
        ttk.Label(self, text="Fix corrupted JPG/PNG files that trigger 'file format cannot be placed' errors in Illustrator", foreground="#555").pack(anchor="w", pady=(0, 10))

        # 1. Input Selection
        f_input = ttk.LabelFrame(self, text=" 1. Select Target Images ")
        f_input.pack(fill="x", pady=5)

        r_mode = ttk.Frame(f_input)
        r_mode.pack(fill="x", pady=2)
        ttk.Radiobutton(r_mode, text="📁 Entire Folder (Batch Recursive)", variable=self.input_is_folder, value=True).pack(side="left", padx=5)
        ttk.Radiobutton(r_mode, text="📄 Single Image File", variable=self.input_is_folder, value=False).pack(side="left", padx=15)

        r_path = ttk.Frame(f_input)
        r_path.pack(fill="x", pady=4)
        ttk.Entry(r_path, textvariable=self.input_path).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(r_path, text="Browse...", command=self.browse_input, width=12).pack(side="left")

        # 2. Output Mode & Safety Backup
        f_mode = ttk.LabelFrame(self, text=" 2. Repair Strategy & Safety ")
        f_mode.pack(fill="x", pady=5)

        r_strat = ttk.Frame(f_mode)
        r_strat.pack(fill="x", pady=2)
        ttk.Radiobutton(r_strat, text="📦 Export to 'Repaired_HQ' Subfolder (Safe & Recommended)", variable=self.output_mode, value="subfolder").pack(anchor="w", pady=2)
        ttk.Radiobutton(r_strat, text="⚡ In-Place Overwrite (Same filenames & location)", variable=self.output_mode, value="inplace").pack(anchor="w", pady=2)

        ttk.Checkbutton(f_mode, text="🛡️ Create timestamped safety backup of originals before in-place repair", variable=self.backup_var).pack(anchor="w", padx=5, pady=(4, 2))

        # 3. Action Button
        self.start_btn = tk.Button(
            self,
            text="✨ START FORENSIC IMAGE REPAIR ✨",
            font=("Segoe UI", 11, "bold"),
            bg="#2e7d32",
            fg="white",
            activebackground="#1b5e20",
            activeforeground="white",
            pady=6,
            command=self.start_repair,
        )
        self.start_btn.pack(fill="x", pady=10)

        # 4. Progress & Log
        self.progress_bar = ttk.Progressbar(self, orient="horizontal", mode="determinate")
        self.progress_bar.pack(fill="x", pady=(0, 8))

        log_frame = ttk.LabelFrame(self, text=" Live Repair Terminal ")
        log_frame.pack(fill="both", expand=True)

        self.log_box = ScrolledText(log_frame, height=10, bg="#121212", fg="#00ffcc", font=("Consolas", 9))
        self.log_box.pack(fill="both", expand=True)

    def log(self, msg: str):
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)
        self.update_idletasks()

    def browse_input(self):
        if self.input_is_folder.get():
            folder = filedialog.askdirectory(title="Select Folder Containing Images to Repair")
            if folder:
                self.input_path.set(folder)
        else:
            file_path = filedialog.askopenfilename(
                title="Select Corrupted Image File",
                filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp *.bmp *.tiff"), ("All Files", "*.*")],
            )
            if file_path:
                self.input_path.set(file_path)

    def start_repair(self):
        if self.running:
            return

        target = self.input_path.get().strip()
        if not target or not Path(target).exists():
            messagebox.showerror("Invalid Path", "Please select a valid image file or folder first.")
            return

        self.running = True
        self.start_btn.config(state="disabled", text="⚡ Forensic Repairing in Progress...", bg="#555")
        self.progress_bar["value"] = 0
        self.log_box.delete("1.0", tk.END)

        threading.Thread(target=self._run_repair_thread, args=(Path(target),), daemon=True).start()

    def _run_repair_thread(self, target_path: Path):
        try:
            if target_path.is_dir():
                all_files = [p for p in target_path.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS]
            else:
                all_files = [target_path]

            total = len(all_files)
            if total == 0:
                self.log("⚠️ No supported image files (.jpg, .png, .webp, .bmp, .tiff) found.")
                return

            mode = self.output_mode.get()
            make_backup = self.backup_var.get()

            if mode == "subfolder":
                base_dir = target_path if target_path.is_dir() else target_path.parent
                out_base = base_dir / "Repaired_HQ"
                out_base.mkdir(parents=True, exist_ok=True)
                backup_dir = None
            else:
                out_base = None
                if make_backup:
                    base_dir = target_path if target_path.is_dir() else target_path.parent
                    backup_dir = base_dir / f"_Originals_Backup_{int(time.time())}"
                    backup_dir.mkdir(parents=True, exist_ok=True)
                else:
                    backup_dir = None

            self.progress_bar["maximum"] = total
            self.log("=" * 60)
            self.log(f"[*] Starting AI Image Repair Pipeline")
            self.log(f"[*] Total Files: {total} | Mode: {mode.upper()}")
            if backup_dir:
                self.log(f"[*] Backup Staged in: {backup_dir}")
            elif out_base:
                self.log(f"[*] Repaired Files Output: {out_base}")
            self.log("=" * 60 + "\n")

            success_count = 0
            failed: List[Tuple[str, str]] = []

            for idx, file_path in enumerate(all_files, start=1):
                if mode == "subfolder":
                    if target_path.is_dir():
                        rel = file_path.relative_to(target_path)
                        dest_file = out_base / rel
                    else:
                        dest_file = out_base / file_path.name
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                else:
                    dest_file = file_path
                    if backup_dir:
                        rel = file_path.relative_to(target_path) if target_path.is_dir() else file_path.name
                        b_file = backup_dir / rel
                        b_file.parent.mkdir(parents=True, exist_ok=True)
                        if not b_file.exists():
                            shutil.copy2(file_path, b_file)

                ok, msg = repair_single_image(file_path, dest_file)

                if ok:
                    success_count += 1
                    self.log(f"[{idx}/{total}] ✅ OK — {file_path.name}")
                else:
                    failed.append((file_path.name, msg))
                    self.log(f"[{idx}/{total}] ❌ FAIL — {file_path.name} ({msg})")

                self.progress_bar["value"] = idx

            self.log("\n" + "=" * 60)
            self.log(f"✨ Repair Completed! Total: {total} | Success: {success_count} | Failed: {len(failed)}")
            if failed and mode == "inplace":
                fail_log = target_path / "repair_failures.txt" if target_path.is_dir() else target_path.parent / "repair_failures.txt"
                with open(fail_log, "w", encoding="utf-8") as f:
                    for fname, reason in failed:
                        f.write(f"{fname}\t{reason}\n")
                self.log(f"📄 Failure summary saved to: {fail_log}")
            self.log("=" * 60 + "\n")

            messagebox.showinfo(
                "Repair Complete",
                f"Successfully Repaired: {success_count}/{total} images!\nFailed: {len(failed)}",
            )
        finally:
            self.running = False
            self.start_btn.config(state="normal", text="✨ START FORENSIC IMAGE REPAIR ✨", bg="#2e7d32")


if __name__ == "__main__":
    app = ImageRepairApp()
    app.mainloop()
