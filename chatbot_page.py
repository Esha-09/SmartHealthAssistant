# chatbot_page.py
# -------------------------------------------------------
# SIMPLE LOCAL MEDICAL CHATBOT (no API needed)
# Connected to report analysis + diet system
# -------------------------------------------------------

import tkinter as tk
from tkinter import scrolledtext
from language_handler import get_msg


class ChatBotPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="white")
        self.controller = controller

        tk.Button(
            self, text="← Back", bg="#eeeeee",
            command=lambda: controller.show_frame("HomePage")
        ).pack(anchor="w", padx=5, pady=5)

        tk.Label(
            self, text="Smart Health Chat Assistant",
            font=("Segoe UI", 16, "bold"), bg="white"
        ).pack(pady=(0, 10))

        # CHAT WINDOW
        self.chat_window = scrolledtext.ScrolledText(
            self, wrap=tk.WORD, width=80, height=20,
            font=("Segoe UI", 10)
        )
        self.chat_window.pack(padx=10)
        self.chat_window.config(state="disabled")

        # USER INPUT
        bottom = tk.Frame(self, bg="white")
        bottom.pack(pady=8)

        self.user_input = tk.Entry(bottom, width=60, font=("Segoe UI", 11))
        self.user_input.grid(row=0, column=0, padx=5)

        tk.Button(
            bottom, text="Send", bg="#1f3c88", fg="white",
            command=self.send_message
        ).grid(row=0, column=1)

        # welcome message
        self.bot_say("Hello! I am your health assistant. How can I help you today?")

    # append in chat window
    def bot_say(self, text):
        self.chat_window.config(state="normal")
        self.chat_window.insert(tk.END, f"Bot: {text}\n")
        self.chat_window.config(state="disabled")
        self.chat_window.see(tk.END)

    def user_say(self, text):
        self.chat_window.config(state="normal")
        self.chat_window.insert(tk.END, f"You: {text}\n")
        self.chat_window.config(state="disabled")
        self.chat_window.see(tk.END)

    # main chatbot logic
    def generate_reply(self, user_text):
        user_text = user_text.lower()

        # core: connect to last report
        last_analysis = self.controller.last_full_text
        last_diet = self.controller.last_diet_chart
        vals = self.controller.last_values

        # no report yet
        if any(word in user_text for word in ["report", "analysis", "my health"]):
            if not last_analysis:
                lang = self.controller.current_language.get()
                return get_msg(lang, "analyze_first")
            return f"Here is your latest analysis:\n\n{last_analysis}"

        # diet
        if any(word in user_text for word in ["diet", "food", "eat"]):
            if not last_diet:
                lang = self.controller.current_language.get()
                return get_msg(lang, "diet_first")
            return f"Your diet plan is ready:\n\n{last_diet}"

        # symptom style
        if any(x in user_text for x in ["weak", "tired", "fatigue"]):
            return "Feeling tired often relates to low haemoglobin or high sugar. Check your report for guidance."

        if "hello" in user_text or "hi" in user_text:
            return "Hello! How can I support your health today?"

        if "thank" in user_text:
            return "You're welcome! Always here for your health 💙"

        # fallback
        return "I am here to help with health, diet, reports & questions. Try typing: 'explain my report' or 'show diet'."

    def send_message(self):
        text = self.user_input.get().strip()
        if not text:
            return

        self.user_say(text)
        self.user_input.delete(0, tk.END)

        reply = self.generate_reply(text)
        self.bot_say(reply)
