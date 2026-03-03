import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from playsound import playsound
from chatbot_page import ChatBotPage
from todo_panel import TodoPage

from health_logic import (
    LANG_OPTIONS,
    load_history,
    load_user_profile,
    save_user_profile,
    extract_text_from_pdf,
    extract_text_from_image,
    parse_values_from_text,
    analyze_values,
    build_diet_chart,
    translate_text,
    generate_voice,
    to_float_or_none,
    make_new_history_record,
)
from language_handler import get_msg


class SmartHealthApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Smart Health Assistant")
        self.state("zoomed")
        self.resizable(True, True)

        self.bg_image = None        # ✅ ADD THIS
        self.icons = {}             # ✅ ADD THIS

        self.load_background()      # ✅ ADD THIS
        self.load_icons()           # ✅ ADD THIS

        self.card = tk.Frame(self, bd=0, highlightthickness=0)
        self.card.pack(fill="both", expand=True)
        # state
        self.history = load_history()
        self.user_profile = load_user_profile()

        self.current_language = tk.StringVar(value="English")
        self.logged_in_name = tk.StringVar(value=self.user_profile.get("name", "Guest"))

        self.last_full_text = ""
        self.last_diet_chart = ""
        self.last_values = None

        # main card
        self.card = tk.Frame(self, bg="#ffffff", bd=0, highlightthickness=0)
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=1000, height=600)
        self.build_topbar()

        self.content = tk.Frame(self.card, bg="#ffffff")
        self.content.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        self.frames = {}
        for F in (HomePage, ReportPage, HistoryPage, DietPage, ChatBotPage, TodoPage):
            frame = F(parent=self.content, controller=self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")


        self.show_frame("HomePage")

    # ------------- visuals -------------

    def load_background(self):
        try:
            bg = Image.open("health_bg.png")

            screen_width = self.winfo_screenwidth()
            screen_height = self.winfo_screenheight()

            bg = bg.resize((screen_width, screen_height))
            self.bg_image = ImageTk.PhotoImage(bg)

            lbl = tk.Label(self, image=self.bg_image)
            lbl.place(x=0, y=0, relwidth=1, relheight=1)

        except Exception as e:
            print("Background load error:", e)
            self.configure(bg="#d1e7ff")

    def load_icons(self):
        def load_icon(name, filename, size=(60, 60)):
            try:
                img = Image.open(filename)
                img = img.resize(size)
                self.icons[name] = ImageTk.PhotoImage(img)
            except Exception:
                self.icons[name] = None

        load_icon("report", "icon_report.png")
        load_icon("history", "icon_history.png")
        load_icon("diet", "icon_diet.png")
        load_icon("chat", "icon_chat.png")

    def build_topbar(self):
        bar = tk.Frame(self.card, bg="#f5f7ff", height=60)
        bar.pack(fill="x", pady=(0, 5))

        tk.Label(
            bar,
            text="Smart Health Assistant",
            font=("Segoe UI", 20, "bold"),
            bg="#f5f7ff",
            fg="#1f3c88",
        ).pack(side="left", padx=15)

        right = tk.Frame(bar, bg="#f5f7ff")
        right.pack(side="right", padx=10)

        tk.Label(right, text="Language:", bg="#f5f7ff").pack(side="left")
        lang_box = ttk.Combobox(
            right,
            values=list(LANG_OPTIONS.keys()),
            textvariable=self.current_language,
            state="readonly",
            width=12,
        )
        lang_box.pack(side="left", padx=5)

        tk.Label(
            right,
            textvariable=self.logged_in_name,
            bg="#f5f7ff",
            fg="#333333",
            font=("Segoe UI", 10, "italic"),
        ).pack(side="left", padx=5)

        tk.Button(
            right,
            text="Login / Logout",
            bg="#1f3c88",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=self.handle_login_logout,
        ).pack(side="left", padx=5)

    # ------------- nav & auth -------------

    def show_frame(self, name: str):
        self.frames[name].tkraise()

    def handle_login_logout(self):
        if self.logged_in_name.get() == "Guest":
            self.open_login_dialog()
        else:
            if messagebox.askyesno("Logout", "Logout from current user?"):
                self.logged_in_name.set("Guest")
                self.user_profile = {}
                save_user_profile(self.user_profile)

    def open_login_dialog(self):
        win = tk.Toplevel(self)
        win.title("Login")
        win.geometry("380x220")
        win.resizable(False, False)
        win.configure(bg="#f5f7ff")

        name_var = tk.StringVar(value=self.user_profile.get("name", ""))
        email_var = tk.StringVar(value=self.user_profile.get("email", ""))
        phone_var = tk.StringVar(value=self.user_profile.get("phone", ""))

        form = tk.Frame(win, bg="#f5f7ff")
        form.pack(pady=10, padx=20, fill="x")

        def add_row(row, label, var, width=24):
            tk.Label(form, text=label, bg="#f5f7ff").grid(row=row, column=0, sticky="w", pady=4)
            tk.Entry(form, textvariable=var, width=width).grid(row=row, column=1, pady=4)

        add_row(0, "Full Name:", name_var)
        add_row(1, "Email:", email_var)
        add_row(2, "Phone No.:", phone_var)

        btn_frame = tk.Frame(win, bg="#f5f7ff")
        btn_frame.pack(pady=10)

        def on_save():
            name = name_var.get().strip()
            if not name:
                language = self.current_language.get()
                msg = get_msg(language, "login_missing")
                messagebox.showwarning("Missing", msg)
                return

            self.user_profile["name"] = name
            self.user_profile["email"] = email_var.get().strip()
            self.user_profile["phone"] = phone_var.get().strip()
            save_user_profile(self.user_profile)

            self.logged_in_name.set(name)
            win.destroy()

        tk.Button(
            btn_frame,
            text="Save",
            bg="#1f3c88",
            fg="white",
            width=10,
            command=on_save,
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            btn_frame,
            text="Cancel",
            bg="#eeeeee",
            width=10,
            command=win.destroy,
        ).grid(row=0, column=1, padx=5)


# ---------------- HOME PAGE ----------------

class HomePage(tk.Frame):
    def __init__(self, parent, controller: SmartHealthApp):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        tk.Label(
            self,
            text="Welcome to Smart Health Assistant",
            font=("Segoe UI", 18, "bold"),
            bg="#ffffff",
        ).pack(pady=(10, 5))

        tk.Label(
            self,
            text="Choose what you want to do 👇",
            font=("Segoe UI", 11),
            bg="#ffffff",
        ).pack()

        # Main layout (Left + Right)
        main_area = tk.Frame(self, bg="#ffffff")
        main_area.pack(pady=15)

        # ================= LEFT SIDE (TODO CARD) =================
        todo_card = tk.Frame(
            main_area,
            bg="#e3f2fd",
            bd=1,
            relief="ridge",
            padx=15,
            pady=15,
            width=260,
            height=320
        )
        todo_card.pack(side="left", padx=20)
        todo_card.pack_propagate(False)

        tk.Label(
            todo_card,
            text="To-Do",
            font=("Segoe UI", 13, "bold"),
            bg="#e3f2fd"
        ).pack(pady=(10, 5))

        tk.Label(
            todo_card,
            text="Make your daily plan\nand track what you complete.",
            font=("Segoe UI", 9),
            bg="#e3f2fd",
            justify="center"
        ).pack(pady=(0, 15))

        tk.Button(
            todo_card,
            text="Open",
            bg="#1f3c88",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=lambda: controller.show_frame("TodoPage"),
        ).pack()

        # ================= RIGHT SIDE (4 CARDS GRID) =================
        grid = tk.Frame(main_area, bg="#ffffff")
        grid.pack(side="left")

        def make_card(row, col, icon_key, title, desc, command, color="#e3f2fd"):
            card = tk.Frame(
                grid,
                bg=color,
                bd=1,
                relief="ridge",
                padx=10,
                pady=10,
                width=220,
                height=150
            )
            card.grid(row=row, column=col, padx=25, pady=20)
            card.pack_propagate(False)

            icon = controller.icons.get(icon_key)
            if icon is not None:
                tk.Label(card, image=icon, bg=color).pack()

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 11, "bold"),
                bg=color
            ).pack(pady=(5, 2))

            tk.Label(
                card,
                text=desc,
                font=("Segoe UI", 8),
                bg=color,
                wraplength=180,
                justify="center",
            ).pack(pady=(0, 5))

            tk.Button(
                card,
                text="Open",
                bg="#1f3c88",
                fg="white",
                font=("Segoe UI", 8, "bold"),
                command=command,
            ).pack(pady=3)

        make_card(
            0, 0, "report", "Report Analysis",
            "Upload / enter lab report values and get multilingual analysis.",
            lambda: controller.show_frame("ReportPage"),
        )

        make_card(
            0, 1, "history", "Report History",
            "View previous reports and see trends over time.",
            lambda: controller.show_frame("HistoryPage"),
        )

        make_card(
            1, 0, "diet", "Diet Plan",
            "View diet & lifestyle plan based on your latest report.",
            lambda: controller.show_frame("DietPage"),
        )

        make_card(
            1, 1, "chat", "Chat Bot",
            "Talk to the Smart AI assistant about your report, diet and health.",
            lambda: controller.show_frame("ChatBotPage"),
        )


# ---------------- REPORT PAGE ----------------

class ReportPage(tk.Frame):
    def __init__(self, parent, controller: SmartHealthApp):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        top = tk.Frame(self, bg="#ffffff")
        top.pack(fill="x", pady=(5, 0))

        tk.Button(
            top,
            text="← Back",
            bg="#eeeeee",
            command=lambda: controller.show_frame("HomePage"),
        ).pack(side="left", padx=5)

        tk.Label(
            top,
            text="Report Analysis",
            font=("Segoe UI", 16, "bold"),
            bg="#ffffff",
        ).pack(side="left", padx=10)

        mid = tk.Frame(self, bg="#ffffff")
        mid.pack(fill="both", expand=True, padx=10, pady=5)

        left = tk.Frame(mid, bg="#ffffff")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right = tk.Frame(mid, bg="#ffffff")
        right.pack(side="left", fill="both", expand=True)

        # Patient info
        self.pt_name_var = tk.StringVar()
        self.pt_age_var = tk.StringVar()
        self.pt_gender_var = tk.StringVar(value="Female")
        self.pt_condition_var = tk.StringVar()

        pt = tk.LabelFrame(left, text="Patient Details", bg="#ffffff")
        pt.pack(fill="x", pady=5)

        tk.Label(pt, text="Name:", bg="#ffffff").grid(row=0, column=0, sticky="w", pady=2)
        tk.Entry(pt, textvariable=self.pt_name_var, width=20).grid(row=0, column=1, padx=5)

        tk.Label(pt, text="Age:", bg="#ffffff").grid(row=0, column=2, sticky="w", pady=2)
        tk.Entry(pt, textvariable=self.pt_age_var, width=6).grid(row=0, column=3, padx=5)

        tk.Label(pt, text="Gender:", bg="#ffffff").grid(row=1, column=0, sticky="w", pady=2)
        gender_box = ttk.Combobox(
            pt,
            values=["Male", "Female", "Other"],
            textvariable=self.pt_gender_var,
            state="readonly",
            width=17,
        )
        gender_box.grid(row=1, column=1, padx=5)

        tk.Label(pt, text="Condition/Note:", bg="#ffffff").grid(row=1, column=2, sticky="w", pady=2)
        tk.Entry(pt, textvariable=self.pt_condition_var, width=18).grid(row=1, column=3, padx=5)

        # Raw text
        tk.Label(left, text="Raw Report Text / OCR Output:", bg="#ffffff",
        font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        self.raw_text = tk.Text(left, height=8, font=("Consolas", 9))
        self.raw_text.pack(fill="x")

        tk.Button(
            left,
            text="Upload Report (PDF / Image)",
            bg="#9c27b0",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=self.upload_report_file,
        ).pack(anchor="w", pady=4)

        # Values
        form = tk.LabelFrame(left, text="Key Lab Values", bg="#ffffff")
        form.pack(fill="x", pady=5)

        self.hb_var = tk.StringVar()
        self.sugar_var = tk.StringVar()
        self.chol_var = tk.StringVar()
        self.hba1c_var = tk.StringVar()
        self.eag_var = tk.StringVar()

        tk.Label(form, text="Hemoglobin (g/dL):", bg="#ffffff").grid(row=0, column=0, sticky="w", pady=3)
        tk.Entry(form, textvariable=self.hb_var, width=10).grid(row=0, column=1, padx=5)

        tk.Label(form, text="Fasting Sugar (mg/dL):", bg="#ffffff").grid(row=1, column=0, sticky="w", pady=3)
        tk.Entry(form, textvariable=self.sugar_var, width=10).grid(row=1, column=1, padx=5)

        tk.Label(form, text="Total Cholesterol (mg/dL):", bg="#ffffff").grid(row=2, column=0, sticky="w", pady=3)
        tk.Entry(form, textvariable=self.chol_var, width=10).grid(row=2, column=1, padx=5)

        tk.Label(form, text="HbA1c (%):", bg="#ffffff").grid(row=3, column=0, sticky="w", pady=3)
        tk.Entry(form, textvariable=self.hba1c_var, width=10).grid(row=3, column=1, padx=5)

        tk.Label(form, text="Est. Avg Glucose (mg/dL):", bg="#ffffff").grid(row=4, column=0, sticky="w", pady=3)
        tk.Entry(form, textvariable=self.eag_var, width=10).grid(row=4, column=1, padx=5)

        btn_row = tk.Frame(left, bg="#ffffff")
        btn_row.pack(anchor="w", pady=5)

        tk.Button(
            btn_row,
            text="Auto-Fill from Text",
            bg="#03a9f4",
            fg="white",
            command=self.autofill_from_raw,
        ).pack(side="left", padx=3)

        tk.Button(
            btn_row,
            text="Analyze",
            bg="#4caf50",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=self.analyze_report,
        ).pack(side="left", padx=3)

        tk.Button(
            btn_row,
            text="Clear",
            bg="#eeeeee",
            command=self.clear_inputs,
        ).pack(side="left", padx=3)

        # Right: output
        tk.Label(right, text="Report Analysis:", bg="#ffffff",
        font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 2))
        self.out_text = tk.Text(right, font=("Segoe UI", 10))
        self.out_text.pack(fill="both", expand=True)

        bottom = tk.Frame(right, bg="#ffffff")
        bottom.pack(fill="x", pady=5)

        tk.Button(
            bottom,
            text="Listen Analysis",
            bg="#ff9800",
            fg="white",
            command=self.listen_analysis,
        ).pack(side="left", padx=3)

        tk.Button(
            bottom,
            text="Get Diet Plan",
            bg="#1f3c88",
            fg="white",
            command=self.go_to_diet_with_plan,
        ).pack(side="left", padx=3)

    # --- handlers ---

    def upload_report_file(self):
        path = filedialog.askopenfilename(
            title="Select report",
            filetypes=[("PDF or Image", "*.pdf;*.png;*.jpg;*.jpeg")],
        )
        if not path:
            return
        try:
            if path.lower().endswith(".pdf"):
                text = extract_text_from_pdf(path)
            else:
                text = extract_text_from_image(path)
        except Exception:
            language = self.controller.current_language.get()
            msg = get_msg(language, "file_error")
            messagebox.showerror("Error", msg)
            return

        self.raw_text.delete("1.0", tk.END)
        self.raw_text.insert(tk.END, text)

    def autofill_from_raw(self):
        text = self.raw_text.get("1.0", tk.END)
        vals = parse_values_from_text(text)

        if vals["hemoglobin"] is not None:
            self.hb_var.set(f"{vals['hemoglobin']:.1f}")
        if vals["fasting_sugar"] is not None:
            self.sugar_var.set(f"{vals['fasting_sugar']:.1f}")
        if vals["cholesterol"] is not None:
            self.chol_var.set(f"{vals['cholesterol']:.1f}")
        if vals["hba1c"] is not None:
            self.hba1c_var.set(f"{vals['hba1c']:.1f}")
        if vals["eag"] is not None:
            self.eag_var.set(f"{vals['eag']:.2f}")

        if all(v is None for v in vals.values()):
            language = self.controller.current_language.get()
            msg = get_msg(language, "no_report_text")
            messagebox.showinfo("Info", msg)

    def clear_inputs(self):
        self.raw_text.delete("1.0", tk.END)
        self.pt_name_var.set("")
        self.pt_age_var.set("")
        self.pt_gender_var.set("Female")
        self.pt_condition_var.set("")
        for var in (self.hb_var, self.sugar_var, self.chol_var, self.hba1c_var, self.eag_var):
            var.set("")
        self.out_text.delete("1.0", tk.END)
        self.controller.last_full_text = ""
        self.controller.last_diet_chart = ""
        self.controller.last_values = None

    def analyze_report(self):
        values = {
            "hemoglobin": to_float_or_none(self.hb_var.get()),
            "fasting_sugar": to_float_or_none(self.sugar_var.get()),
            "cholesterol": to_float_or_none(self.chol_var.get()),
            "hba1c": to_float_or_none(self.hba1c_var.get()),
            "eag": to_float_or_none(self.eag_var.get()),
        }

        analysis_lines = analyze_values(values)

        analysis_text = "Detailed Report Analysis:\n"
        for l in analysis_lines:
            analysis_text += f"• {l}\n"

        lang_key = self.controller.current_language.get()
        lang_code = LANG_OPTIONS.get(lang_key, "en")

        if lang_code == "en":
            translated = analysis_text
        else:
            translated = translate_text(analysis_text, lang_code)

        self.out_text.delete("1.0", tk.END)
        self.out_text.insert(tk.END, translated)

        self.controller.last_full_text = translated
        self.controller.last_values = values
        self.controller.last_diet_chart = ""  # diet not generated yet

    def listen_analysis(self):
        if not self.controller.last_full_text.strip():
            language = self.controller.current_language.get()
            msg = get_msg(language, "analyze_first")
            messagebox.showwarning("Warning", msg)
            return

        lang_key = self.controller.current_language.get()
        lang_code = LANG_OPTIONS.get(lang_key, "en")
        # For Hinglish, still use English voice
        voice_lang = "hi" if lang_code == "hi" else "en"

        patient = {
            "name": self.pt_name_var.get().strip() or self.controller.logged_in_name.get(),
            "age": self.pt_age_var.get().strip(),
            "gender": self.pt_gender_var.get().strip(),
            "condition": self.pt_condition_var.get().strip(),
        }
        values = self.controller.last_values or {
            "hemoglobin": None,
            "fasting_sugar": None,
            "cholesterol": None,
            "hba1c": None,
            "eag": None,
        }

        record_id, self.controller.history = make_new_history_record(
            self.controller.history,
            patient,
            values,
            lang_code,
            self.controller.last_full_text,
        )

        try:
            audio_path = generate_voice(self.controller.last_full_text, voice_lang, record_id)
        except Exception:
            language = self.controller.current_language.get()
            msg = get_msg(language, "voice_error")
            messagebox.showerror("Error", msg)
            return

        try:
            playsound(audio_path)
        except Exception:
            language = self.controller.current_language.get()
            msg = get_msg(language, "voice_play_error")
            messagebox.showerror("Error", msg)

    def go_to_diet_with_plan(self):
        if not self.controller.last_values:
            language = self.controller.current_language.get()
            msg = get_msg(language, "diet_first")
            messagebox.showwarning("Warning", msg)
            return

        english_diet = build_diet_chart(self.controller.last_values)

        lang_key = self.controller.current_language.get()
        lang_code = LANG_OPTIONS.get(lang_key, "en")

        if lang_code == "en":
            translated_diet = english_diet
        else:
            translated_diet = translate_text(english_diet, lang_code)

        self.controller.last_diet_chart = translated_diet

        patient = {
            "name": self.pt_name_var.get().strip() or self.controller.logged_in_name.get(),
            "age": self.pt_age_var.get().strip(),
            "gender": self.pt_gender_var.get().strip(),
            "condition": self.pt_condition_var.get().strip(),
        }
        values = self.controller.last_values

        _, self.controller.history = make_new_history_record(
            self.controller.history,
            patient,
            values,
            lang_code,
            self.controller.last_diet_chart,
        )

        self.controller.show_frame("DietPage")


# ---------------- HISTORY PAGE ----------------

class HistoryPage(tk.Frame):
    def __init__(self, parent, controller: SmartHealthApp):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        top = tk.Frame(self, bg="#ffffff")
        top.pack(fill="x", pady=5)

        tk.Button(
            top,
            text="← Back",
            bg="#eeeeee",
            command=lambda: controller.show_frame("HomePage"),
        ).pack(side="left", padx=5)

        tk.Label(
            top,
            text="Report History",
            font=("Segoe UI", 16, "bold"),
            bg="#ffffff",
        ).pack(side="left", padx=10)

        self.text = tk.Text(self, font=("Segoe UI", 10))
        self.text.pack(fill="both", expand=True, padx=10, pady=5)

        tk.Button(
            self,
            text="Refresh History",
            bg="#1f3c88",
            fg="white",
            command=self.refresh,
        ).pack(pady=(0, 5))

        self.refresh()

    def refresh(self):
        history = self.controller.history
        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)

        if not history:
            language = self.controller.current_language.get()
            msg = get_msg(language, "history_empty")
            self.text.insert(tk.END, msg + "\n")
        else:
            for r in history:
                patient = r.get("patient", {})
                vals = r.get("values", {})

                self.text.insert(tk.END, f"Entry #{r['id']}  ({r['time']})\n")
                self.text.insert(
                    tk.END,
                    f"  Patient: {patient.get('name', 'Unknown')} | Age: {patient.get('age', '')} | "
                    f"Gender: {patient.get('gender', '')}\n",
                )
                if patient.get("condition"):
                    self.text.insert(
                        tk.END, f"  Condition/Note: {patient.get('condition')}\n"
                    )
                self.text.insert(
                    tk.END,
                    f"  Hb: {vals.get('hemoglobin')} g/dL,  Fasting Sugar: {vals.get('fasting_sugar')} mg/dL,  "
                    f"Cholesterol: {vals.get('cholesterol')} mg/dL,  "
                    f"HbA1c: {vals.get('hba1c')} %,  eAG: {vals.get('eag')} mg/dL\n\n",
                )

        self.text.config(state="disabled")


# ---------------- DIET PAGE ----------------

class DietPage(tk.Frame):
    def __init__(self, parent, controller: SmartHealthApp):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        top = tk.Frame(self, bg="#ffffff")
        top.pack(fill="x", pady=5)

        tk.Button(
            top,
            text="← Back",
            bg="#eeeeee",
            command=lambda: controller.show_frame("HomePage"),
        ).pack(side="left", padx=5)

        tk.Label(
            top,
            text="Diet & Lifestyle Plan",
            font=("Segoe UI", 16, "bold"),
            bg="#ffffff",
        ).pack(side="left", padx=10)

        info = tk.Label(
            self,
            text="Diet plan is generated from the latest analyzed report (use 'Get Diet Plan' on the Report page).",
            bg="#ffffff",
            font=("Segoe UI", 9, "italic"),
        )
        info.pack(anchor="w", padx=10)

        self.text = tk.Text(self, font=("Segoe UI", 10))
        self.text.pack(fill="both", expand=True, padx=10, pady=5)

        tk.Button(
            self,
            text="Refresh Diet Plan",
            bg="#1f3c88",
            fg="white",
            command=self.refresh,
        ).pack(pady=(0, 5))

        self.refresh()

    def refresh(self):
        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)

        chart = self.controller.last_diet_chart

        if not chart.strip():
            language = self.controller.current_language.get()
            msg = get_msg(language, "diet_not_generated")
            self.text.insert(tk.END, msg)
        else:
            self.text.insert(tk.END, chart)

        self.text.config(state="disabled")


# -------------- RUN --------------

if __name__ == "__main__":
    app = SmartHealthApp()
    app.mainloop()
