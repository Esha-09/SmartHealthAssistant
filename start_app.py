"""
Starter file for Smart Health Assistant.

Step 1: Login screen (name, email, phone, water goals)
Step 2: Launch main SmartHealthApp (from health_app.py)
Step 3: Chhota water-tracker window + time-to-time water reminder
"""

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

from health_app import SmartHealthApp  # <-- existing app ko import kar rahe hain

USER_PROFILE_FILE = "user_profile.json"


# ---------------- USER PROFILE LOAD / SAVE ----------------

def load_user_profile():
    if not os.path.exists(USER_PROFILE_FILE):
        return {}
    try:
        with open(USER_PROFILE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            return {}
    except Exception:
        return {}


def save_user_profile(profile: dict):
    with open(USER_PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)


# ---------------- LOGIN WINDOW ----------------

def run_login_window():
    """
    Login window run karega, user ka data return karega dict me.
    Agar user ne Cancel kiya to None return hoga.
    """
    profile = load_user_profile()

    root = tk.Tk()
    root.title("Smart Health Assistant – Login")
    root.geometry("420x340")
    root.resizable(False, False)
    root.configure(bg="#f5f7ff")

    tk.Label(
        root,
        text="Welcome to Smart Health Assistant",
        font=("Segoe UI", 14, "bold"),
        bg="#f5f7ff",
        fg="#1f3c88",
    ).pack(pady=(15, 5))

    tk.Label(
        root,
        text="Please enter your basic details to personalise reminders.",
        bg="#f5f7ff",
        font=("Segoe UI", 9),
    ).pack()

    form = tk.Frame(root, bg="#f5f7ff")
    form.pack(pady=15, padx=20, fill="x")

    # --- input vars ---
    name_var = tk.StringVar(value=profile.get("name", ""))
    email_var = tk.StringVar(value=profile.get("email", ""))
    phone_var = tk.StringVar(value=profile.get("phone", ""))
    water_target_var = tk.StringVar(value=str(profile.get("water_target_ml", 2000)))
    water_interval_var = tk.StringVar(value=str(profile.get("water_interval_min", 60)))

    # --- layout ---
    def add_row(row, label, var, width=25):
        tk.Label(form, text=label, bg="#f5f7ff").grid(row=row, column=0, sticky="w", pady=4)
        tk.Entry(form, textvariable=var, width=width).grid(row=row, column=1, pady=4)

    add_row(0, "Full Name:", name_var)
    add_row(1, "Email:", email_var)
    add_row(2, "Phone No.:", phone_var)
    add_row(3, "Daily water target (ml):", water_target_var, width=10)
    add_row(4, "Water reminder every (min):", water_interval_var, width=10)

    info = tk.Label(
        root,
        text="* Reminders app ke andar popup ke through aayenge.\n"
             "  Future scope: email / SMS notifications.",
        bg="#f5f7ff",
        font=("Segoe UI", 8, "italic"),
        justify="left",
    )
    info.pack(pady=(0, 5), anchor="w", padx=20)

    btn_frame = tk.Frame(root, bg="#f5f7ff")
    btn_frame.pack(pady=10)

    result = {"data": None}  # closure ke liye

    def on_start():
        name = name_var.get().strip()
        email = email_var.get().strip()
        phone = phone_var.get().strip()
        w_target = water_target_var.get().strip()
        w_interval = water_interval_var.get().strip()

        if not name:
            messagebox.showwarning("Missing", "Please enter your name.")
            return
        if not email:
            messagebox.showwarning("Missing", "Please enter your email.")
            return
        if not phone:
            messagebox.showwarning("Missing", "Please enter your phone number.")
            return

        try:
            w_target_ml = max(500, int(w_target))
        except ValueError:
            messagebox.showwarning("Invalid", "Water target must be a number (ml).")
            return

        try:
            w_interval_min = max(10, int(w_interval))
        except ValueError:
            messagebox.showwarning("Invalid", "Interval must be a number (minutes).")
            return

        profile_data = {
            "name": name,
            "email": email,
            "phone": phone,
            "water_target_ml": w_target_ml,
            "water_interval_min": w_interval_min,
        }

        save_user_profile(profile_data)
        result["data"] = profile_data
        root.destroy()

    def on_cancel():
        if messagebox.askyesno("Exit", "Do you really want to exit?"):
            result["data"] = None
            root.destroy()

    tk.Button(
        btn_frame,
        text="Start App",
        bg="#1f3c88",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        command=on_start,
        width=14,
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        btn_frame,
        text="Cancel",
        bg="#eeeeee",
        command=on_cancel,
        width=10,
    ).grid(row=0, column=1, padx=5)

    root.protocol("WM_DELETE_WINDOW", on_cancel)
    root.mainloop()

    return result["data"]


# ---------------- WATER REMINDER WINDOW ----------------

class WaterReminderWindow(tk.Toplevel):
    def __init__(self, master, profile: dict):
        super().__init__(master)
        self.profile = profile
        self.title("Water Tracker 💧")
        # thoda right-top corner me
        self.geometry("260x210+830+50")
        self.resizable(False, False)
        self.configure(bg="#e3f2fd")

        self.target = profile.get("water_target_ml", 2000)
        self.interval_min = profile.get("water_interval_min", 60)
        self.consumed = 0

        tk.Label(
            self,
            text="Daily Water Tracker",
            font=("Segoe UI", 11, "bold"),
            bg="#e3f2fd",
            fg="#0d47a1",
        ).pack(pady=(8, 3))

        self.status_label = tk.Label(
            self,
            text="",
            bg="#e3f2fd",
            font=("Segoe UI", 9),
        )
        self.status_label.pack()

        # progress bar
        self.progress = ttk.Progressbar(self, orient="horizontal", length=200, mode="determinate")
        self.progress.pack(pady=5)

        # drink button
        btn_frame = tk.Frame(self, bg="#e3f2fd")
        btn_frame.pack(pady=5)

        self.drink_amount = 250  # ml per click
        tk.Button(
            btn_frame,
            text=f"I drank {self.drink_amount} ml",
            bg="#1e88e5",
            fg="white",
            command=self.add_drink,
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Reset",
            bg="#eeeeee",
            command=self.reset_today,
        ).pack(side="left", padx=5)

        tk.Label(
            self,
            text=f"Target: {self.target} ml/day\nReminder every {self.interval_min} min.",
            bg="#e3f2fd",
            font=("Segoe UI", 8),
        ).pack(pady=(0, 5))

        self.update_status()
        self.schedule_next_reminder()

    def update_status(self):
        percent = min(100, int(self.consumed * 100 / self.target)) if self.target else 0
        self.progress["value"] = percent
        self.status_label.config(
            text=f"Consumed: {self.consumed} / {self.target} ml  ({percent}%)"
        )

    def add_drink(self):
        self.consumed += self.drink_amount
        self.update_status()
        if self.consumed >= self.target:
            messagebox.showinfo("Great!", "You reached your water target for today! 🎉")

    def reset_today(self):
        self.consumed = 0
        self.update_status()

    def schedule_next_reminder(self):
        # minutes -> milliseconds
        delay_ms = max(5, self.interval_min) * 60 * 1000
        self.after(delay_ms, self.show_reminder)

    def show_reminder(self):
        if self.consumed < self.target:
            messagebox.showinfo("Water Reminder", "Time to drink some water 💧")
        self.schedule_next_reminder()


# ---------------- MAIN LAUNCH FLOW ----------------

def main():
    profile = run_login_window()
    if profile is None:
        return  # user cancelled

    # ab main health app launch karte hain
    app = SmartHealthApp()

    # login name ko app ke header me set kar dete hain
    try:
        app.logged_in_name.set(profile.get("name", "Guest"))
    except Exception:
        pass

    # extra fields app object me attach kar sakte hain (Python allow karta hai)
    app.user_email = profile.get("email")
    app.user_phone = profile.get("phone")

    # corner me water tracker window open
    WaterReminderWindow(app, profile)

    app.mainloop()


if __name__ == "__main__":
    main()
