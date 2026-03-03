import tkinter as tk
import json
import os

TODO_FILE = "todo_data.json"


class TodoPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        tk.Button(
            self,
            text="← Back",
            command=lambda: controller.show_frame("HomePage"),
        ).pack(anchor="w", padx=10, pady=5)

        tk.Label(
            self,
            text="📝 To-Do - Make Your Daily Plan",
            font=("Segoe UI", 16, "bold"),
            bg="#ffffff",
        ).pack(pady=10)

        self.entry = tk.Entry(self, width=40, font=("Segoe UI", 10))
        self.entry.pack(pady=5)

        tk.Button(
            self,
            text="Add Task",
            bg="#1f3c88",
            fg="white",
            command=self.add_task,
        ).pack(pady=5)

        self.tasks_frame = tk.Frame(self, bg="#ffffff")
        self.tasks_frame.pack(pady=10)

        self.summary_label = tk.Label(
            self,
            text="",
            bg="#ffffff",
            font=("Segoe UI", 10, "italic"),
        )
        self.summary_label.pack(pady=10)

        self.tasks = []
        self.load_tasks()
        self.refresh_tasks()

    def add_task(self):
        text = self.entry.get().strip()
        if text:
            self.tasks.append({"text": text, "done": False})
            self.entry.delete(0, tk.END)
            self.save_tasks()
            self.refresh_tasks()

    def toggle_task(self, index):
        self.tasks[index]["done"] = not self.tasks[index]["done"]
        self.save_tasks()
        self.refresh_tasks()

    def delete_task(self, index):
        self.tasks.pop(index)
        self.save_tasks()
        self.refresh_tasks()

    def refresh_tasks(self):
        for widget in self.tasks_frame.winfo_children():
            widget.destroy()

        completed = 0

        for i, task in enumerate(self.tasks):
            var = tk.BooleanVar(value=task["done"])

            cb = tk.Checkbutton(
                self.tasks_frame,
                text=task["text"],
                variable=var,
                bg="#ffffff",
                command=lambda i=i: self.toggle_task(i),
            )
            cb.pack(anchor="w")

            if task["done"]:
                completed += 1

            tk.Button(
                self.tasks_frame,
                text="Delete",
                command=lambda i=i: self.delete_task(i),
            ).pack(anchor="e", pady=2)

        total = len(self.tasks)
        missed = total - completed

        self.summary_label.config(
            text=f"Completed: {completed} | Missed: {missed}"
        )

    def save_tasks(self):
        with open(TODO_FILE, "w") as f:
            json.dump(self.tasks, f)

    def load_tasks(self):
        if os.path.exists(TODO_FILE):
            with open(TODO_FILE, "r") as f:
                self.tasks = json.load(f)