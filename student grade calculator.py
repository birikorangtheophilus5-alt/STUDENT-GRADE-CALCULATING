"""
Student Grade / GPA Calculator
- Add subject, credit hours, grade
- Auto-calculates GPA (4.0 scale)
- Saves data to a JSON file so it persists even after closing/reopening
"""

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "grades_data.json"

GRADE_POINTS = {
    "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0,
    "F": 0.0
}

class GPACalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Student GPA Calculator")
        self.root.geometry("520x480")

        self.courses = self.load_data()

        self.build_ui()
        self.refresh_table()

    # ---------- Persistence ----------
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.courses, f, indent=2)

    # ---------- UI ----------
    def build_ui(self):
        frame = ttk.Frame(self.root, padding=15)
        frame.pack(fill="both", expand=True)

        # Input fields
        ttk.Label(frame, text="Subject:").grid(row=0, column=0, sticky="w")
        self.subject_entry = ttk.Entry(frame, width=20)
        self.subject_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Credit Hours:").grid(row=1, column=0, sticky="w")
        self.credit_entry = ttk.Entry(frame, width=20)
        self.credit_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Grade:").grid(row=2, column=0, sticky="w")
        self.grade_combo = ttk.Combobox(
            frame, values=list(GRADE_POINTS.keys()), width=17, state="readonly"
        )
        self.grade_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Add Subject", command=self.add_course).grid(
            row=3, column=0, columnspan=2, pady=10
        )

        # Table
        columns = ("subject", "credits", "grade", "points")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        for col, label in zip(columns, ["Subject", "Credit Hrs", "Grade", "Grade Pts"]):
            self.tree.heading(col, text=label)
            self.tree.column(col, width=110, anchor="center")
        self.tree.grid(row=4, column=0, columnspan=2, pady=10)

        ttk.Button(frame, text="Delete Selected", command=self.delete_course).grid(
            row=5, column=0, columnspan=2, pady=5
        )

        self.gpa_label = ttk.Label(
            frame, text="GPA: 0.00", font=("Segoe UI", 14, "bold")
        )
        self.gpa_label.grid(row=6, column=0, columnspan=2, pady=15)

    # ---------- Logic ----------
    def add_course(self):
        subject = self.subject_entry.get().strip()
        credits_str = self.credit_entry.get().strip()
        grade = self.grade_combo.get().strip()

        if not subject or not credits_str or not grade:
            messagebox.showerror("Missing Info", "Please fill in all fields.")
            return

        try:
            credits = float(credits_str)
            if credits <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Credit hours must be a positive number.")
            return

        self.courses.append({"subject": subject, "credits": credits, "grade": grade})
        self.save_data()
        self.refresh_table()

        self.subject_entry.delete(0, tk.END)
        self.credit_entry.delete(0, tk.END)
        self.grade_combo.set("")

    def delete_course(self):
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        del self.courses[index]
        self.save_data()
        self.refresh_table()

    def calculate_gpa(self):
        total_points = 0.0
        total_credits = 0.0
        for c in self.courses:
            points = GRADE_POINTS.get(c["grade"], 0.0)
            total_points += points * c["credits"]
            total_credits += c["credits"]
        return total_points / total_credits if total_credits > 0 else 0.0

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for c in self.courses:
            points = GRADE_POINTS.get(c["grade"], 0.0)
            self.tree.insert(
                "", "end",
                values=(c["subject"], c["credits"], c["grade"], f"{points:.1f}")
            )
        gpa = self.calculate_gpa()
        self.gpa_label.config(text=f"GPA: {gpa:.2f}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GPACalculator(root)
    root.mainloop()

