import random
import string
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
import requests


class DiscordNameChecker:

    def __init__(self, root):
        self.root = root
        self.root.title("st0les name checker")
        self.root.geometry("400x420")
        self.root.resizable(False, False)

        self.is_running = False
        self.checked_count = 0
        self.found_count = 0
        self.output_file = "available_discord_names.txt"

        self._setup_ui()

    def _setup_ui(self):
        padding = {"padx": 15, "pady": 6}

        title_lbl = ttk.Label(
            self.root, text="st0les name checker", font=("Helvetica", 14, "bold")
        )
        title_lbl.pack(pady=10)

        # Settings
        cfg_frame = ttk.Frame(self.root)
        cfg_frame.pack(fill="x", **padding)

        ttk.Label(cfg_frame, text="Token:").grid(row=0, column=0, sticky="w")
        self.token_entry = ttk.Entry(cfg_frame, show="*", width=30)
        self.token_entry.grid(row=0, column=1, pady=2)

        ttk.Label(cfg_frame, text="Length (1-10):").grid(row=1, column=0, sticky="w")
        self.len_entry = ttk.Entry(cfg_frame, width=10)
        self.len_entry.insert(0, "4")
        self.len_entry.grid(row=1, column=1, sticky="w", pady=2)

        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", **padding)

        self.start_btn = ttk.Button(
            btn_frame, text="Start Checking", command=self.start_checking
        )
        self.start_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.stop_btn = ttk.Button(
            btn_frame, text="Stop", command=self.stop_checking, state="disabled"
        )
        self.stop_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # Status Display
        status_frame = ttk.LabelFrame(self.root, text=" Live Status ")
        status_frame.pack(fill="both", expand=True, **padding)

        self.checked_lbl = ttk.Label(status_frame, text="Checked: 0")
        self.checked_lbl.pack(anchor="w", padx=10, pady=2)

        self.last_lbl = ttk.Label(status_frame, text="Last checked:  -")
        self.last_lbl.pack(anchor="w", padx=10, pady=2)

        self.available_lbl = ttk.Label(
            status_frame,
            text="AVAILABLE:  -",
            foreground="green",
            font=("Helvetica", 10, "bold"),
        )
        self.available_lbl.pack(anchor="w", padx=10, pady=5)

        self.found_lbl = ttk.Label(status_frame, text="Found: 0")
        self.found_lbl.pack(anchor="w", padx=10, pady=2)

    def generate_username(self, length):
        chars = string.ascii_lowercase + string.digits + "_."
        first = random.choice(string.ascii_lowercase + string.digits)
        last = random.choice(string.ascii_lowercase + string.digits)

        if length == 1:
            return first
        if length == 2:
            return first + last

        middle = "".join(random.choices(chars, k=length - 2))
        return first + middle + last

    def check_loop(self, length, token):
        url = "https://discord.com/api/v9/users/@me/pomelo-attempt"
        headers = {
            "Authorization": token,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        }

        while self.is_running:
            username = self.generate_username(length)

            try:
                time.sleep(3.5)

                res = requests.post(
                    url, json={"username": username}, headers=headers, timeout=5
                )

                if res.status_code == 200:
                    data = res.json()
                    if data.get("taken") is False:
                        self.found_count += 1
                        self.save_name(username)
                        self.root.after(
                            0,
                            self.update_gui,
                            self.checked_count + 1,
                            username,
                            username,
                            self.found_count,
                        )
                    else:
                        self.root.after(
                            0,
                            self.update_gui,
                            self.checked_count + 1,
                            username,
                            None,
                            self.found_count,
                        )
                elif res.status_code == 429:
                    self.root.after(
                        0,
                        self.last_lbl.config,
                        {"text": "Last checked: RATE LIMITED (Pausing 30s)"},
                    )
                    time.sleep(30)
                    continue

                self.checked_count += 1

            except Exception:
                time.sleep(2)

    def save_name(self, username):
        with open(self.output_file, "a") as f:
            f.write(f"{username}\n")

    def update_gui(self, checked, last, available, found):
        self.checked_lbl.config(text=f"Checked: {checked}")
        self.last_lbl.config(text=f"Last checked:  {last}")
        if available:
            self.available_lbl.config(text=f"AVAILABLE:  {available}")
        self.found_lbl.config(text=f"Found: {found}")

    def start_checking(self):
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showerror(
                "Error", "A valid Discord User Token is required."
            )
            return

        try:
            length = int(self.len_entry.get())
            if length < 1 or length > 10:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Error", "Length must be an integer between 1 and 10."
            )
            return

        self.is_running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.len_entry.config(state="disabled")
        self.token_entry.config(state="disabled")

        self.thread = threading.Thread(
            target=self.check_loop, args=(length, token), daemon=True
        )
        self.thread.start()

    def stop_checking(self):
        self.is_running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.len_entry.config(state="normal")
        self.token_entry.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    app = DiscordNameChecker(root)
    root.mainloop()
