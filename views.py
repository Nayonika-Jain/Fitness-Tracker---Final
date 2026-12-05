"""Tkinter form and progress windows."""
import tkinter as tk
from tkinter import ttk, messagebox
import re
import sqlite3


def validate_workout(date_text, sets_text, reps_text, weight_text):
    """Convert form input to valid database values or raise ValueError."""
    date_text = date_text.strip()
    if not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", date_text):
        raise ValueError("Enter the date as YYYY-MM-DD.")

    # Check that the day exists in the given month.
    year = int(date_text[0:4])
    month = int(date_text[5:7])
    day = int(date_text[8:10])
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        days[1] = 29
    if year == 0 or month < 1 or month > 12:
        raise ValueError("Enter a valid date.")
    if day < 1 or day > days[month - 1]:
        raise ValueError("Enter a valid date.")

    try:
        sets = int(sets_text)
        reps = int(reps_text)
        weight = float(weight_text)
    except ValueError:
        raise ValueError("Sets and reps must be whole numbers; weight must be a number.")
    if not 1 <= sets <= 100 or not 1 <= reps <= 1000:
        raise ValueError("Enter 1-100 sets and 1-1000 reps.")
    if not 0 <= weight <= 2000:
        raise ValueError("Enter a weight between 0 and 2000 lbs.")
    return date_text, sets, reps, weight


class WorkoutWindow(tk.Toplevel):
    def __init__(self, parent, database, on_save, workout_id=None):
        super().__init__(parent)
        self.database = database
        self.on_save = on_save
        self.workout_id = workout_id
        self.exercises = database.get_exercises()
        self.title("Log Workout" if workout_id is None else "Edit Workout")
        self.resizable(False, False)

        self.date_var = tk.StringVar()
        self.group_var = tk.StringVar()
        self.exercise_var = tk.StringVar()
        self.sets_var = tk.StringVar()
        self.reps_var = tk.StringVar()
        self.weight_var = tk.StringVar()

        form = ttk.Frame(self, padding=20)
        form.pack(fill="both", expand=True)
        ttk.Label(form, text=self.title(), font=("Arial", 18, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))
        fields = [("Date (YYYY-MM-DD)", self.date_var),
                  ("Muscle group", self.group_var),
                  ("Exercise", self.exercise_var), ("Sets", self.sets_var),
                  ("Reps per set", self.reps_var), ("Weight (lbs)", self.weight_var)]
        groups = []
        for exercise in self.exercises:
            if exercise[2] not in groups:
                groups.append(exercise[2])
        for row, (label, variable) in enumerate(fields, start=1):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w",
                                            padx=(0, 12), pady=6)
            if label == "Muscle group":
                widget = ttk.Combobox(form, textvariable=variable,
                                      values=groups, state="readonly", width=25)
                widget.bind("<<ComboboxSelected>>", self.change_group)
            elif label == "Exercise":
                widget = ttk.Combobox(form, textvariable=variable,
                                      state="readonly", width=25)
                self.exercise_box = widget
            else:
                widget = ttk.Entry(form, textvariable=variable, width=28)
            widget.grid(row=row, column=1, sticky="ew", pady=6)
        ttk.Label(form, text="Use one weight and rep count for all sets in an entry.",
                  wraplength=330).grid(row=7, column=0, columnspan=2,
                                       sticky="w", pady=(8, 12))
        ttk.Button(form, text="Save", command=self.save).grid(
            row=8, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(form, text="Cancel", command=self.destroy).grid(
            row=8, column=1, sticky="ew")
        self.group_var.set(groups[0])
        self.change_group()
        if workout_id is not None:
            self.load_workout()
        if self.winfo_exists():
            self.focus_set()
            self.grab_set()

    def change_group(self, event=None):
        names = []
        for exercise in self.exercises:
            if exercise[2] == self.group_var.get():
                names.append(exercise[1])
        self.exercise_box.config(values=names)
        self.exercise_var.set(names[0] if names else "")

    def load_workout(self):
        record = self.database.get_workout(self.workout_id)
        if record is None:
            messagebox.showerror("Error", "Workout no longer exists.", parent=self)
            self.destroy()
            return
        exercise_id, workout_date, sets, reps, weight = record
        for exercise in self.exercises:
            if exercise[0] == exercise_id:
                self.group_var.set(exercise[2])
                self.change_group()
                self.exercise_var.set(exercise[1])
        self.date_var.set(workout_date)
        self.sets_var.set(str(sets))
        self.reps_var.set(str(reps))
        self.weight_var.set(str(weight))

    def save(self):
        try:
            values = validate_workout(self.date_var.get(), self.sets_var.get(),
                                      self.reps_var.get(), self.weight_var.get())
            exercise_id = None
            for exercise in self.exercises:
                if exercise[1] == self.exercise_var.get():
                    exercise_id = exercise[0]
            if exercise_id is None:
                raise ValueError("Select an exercise.")
            if self.workout_id is None:
                self.database.add_workout(exercise_id, values[0], values[1],
                                          values[2], values[3])
            else:
                self.database.update_workout(self.workout_id, exercise_id,
                                             values[0], values[1], values[2], values[3])
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Cannot save workout", str(error), parent=self)
            return
        self.on_save()
        self.destroy()


class ProgressWindow(tk.Toplevel):
    def __init__(self, parent, database):
        super().__init__(parent)
        self.database = database
        self.exercises = database.get_exercises()
        self.title("Exercise Progress")
        self.geometry("600x430")
        self.exercise_var = tk.StringVar(value=self.exercises[0][1])
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Exercise Progress", font=("Arial", 18, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Select exercise").pack(anchor="w", pady=(12, 4))
        box = ttk.Combobox(frame, textvariable=self.exercise_var, state="readonly",
                           values=[exercise[1] for exercise in self.exercises])
        box.pack(fill="x")
        box.bind("<<ComboboxSelected>>", self.refresh)
        self.summary = ttk.Label(frame, text="")
        self.summary.pack(anchor="w", pady=12)
        ttk.Label(frame, text="Weight history (oldest to newest)").pack(anchor="w")
        table = ttk.Frame(frame)
        table.pack(fill="both", expand=True, pady=8)
        self.tree = ttk.Treeview(table, columns=("Date", "Weight"),
                                 show="headings", selectmode="browse")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Weight", text="Weight (lbs)")
        self.tree.column("Date", width=150)
        self.tree.column("Weight", width=150)
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        ttk.Button(frame, text="Close", command=self.destroy).pack(anchor="e")
        self.refresh()
        self.focus_set()
        self.grab_set()

    def refresh(self, event=None):
        exercise_id = None
        for exercise in self.exercises:
            if exercise[1] == self.exercise_var.get():
                exercise_id = exercise[0]
        count, highest, average = self.database.get_stats(exercise_id)
        for item in self.tree.get_children():
            self.tree.delete(item)
        if count == 0:
            self.summary.config(text="No workouts logged for this exercise.")
            return
        self.summary.config(text=f"Entries: {count}   |   Best: {highest:g} lbs   |   "
                                 f"Average: {average:.1f} lbs")
        for row in self.database.get_progress(exercise_id):
            self.tree.insert("", "end", values=row)
