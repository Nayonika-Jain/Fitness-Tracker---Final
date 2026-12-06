"""FitTrack main application and workout history."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database import Database
from views import WorkoutWindow, ProgressWindow


class Application(tk.Tk):
    def __init__(self, database):
        super().__init__()
        self.database = database
        self.title("FitTrack - Workout History")
        self.geometry("800x460")
        self.protocol("WM_DELETE_WINDOW", self.close) # closes the database when the user click the window close buttons
        self.build_widgets()
        self.refresh_workout_history()


    def build_widgets(self):
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="FitTrack", font=("Arial", 24, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Log strength training and review your progress.").pack(anchor="w")
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill="x", pady=14)
        for text, command in [("Log Workout", self.add), ("Edit Selected", self.edit),
                              ("Delete Selected", self.delete), ("View Progress", self.progress)]:
            ttk.Button(toolbar, text=text, command=command).pack(side="left", padx=(0, 6))
        table = ttk.Frame(frame)
        table.pack(fill="both", expand=True)
        columns = ("Date", "Exercise", "Sets", "Reps", "Weight (lbs)")
        self.tree = ttk.Treeview(table, columns=columns, show="headings",
                                 selectmode="browse")
        for column, width in zip(columns, (120, 210, 65, 65, 100)):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width, minwidth=55, anchor="center")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.status = ttk.Label(frame, text="")
        self.status.pack(anchor="w", pady=(10, 0))

    def refresh_workout_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        records = self.database.get_workouts()
        for record in records: # use the database workout ID as the row ID so edit 
                               #and delete can find the right entry 
            self.tree.insert("", "end", iid=str(record[0]), values=record[1:])
        self.status.config(text=f"{len(records)} workout entries" if records else
                           "No entries yet. Select Log Workout to begin.")

    def get_selected_workout_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select a workout", "Select a workout in the history first.",
                                   parent=self)
            return None
        return int(selected[0])
#pass the history refresh method so the form can call it after a complete save
    def add(self):
        WorkoutWindow(self, self.database, self.refresh_workout_history)

    def edit(self):
        workout_id = self.get_selected_workout_id()
        if workout_id is not None:
            WorkoutWindow(self, self.database, self.refresh_workout_history, workout_id)

    def delete(self):
        workout_id = self.get_selected_workout_id()
        if workout_id is None:
            return
        if messagebox.askyesno("Delete workout", "Delete the selected workout?", parent=self):
            try:
                self.database.delete_workout(workout_id)
                self.refresh_workout_history()
            except sqlite3.Error as error:
                messagebox.showerror("Cannot delete workout", str(error), parent=self)

    def progress(self):
        ProgressWindow(self, self.database)

    def close(self):
        self.database.close()
        self.destroy()


if __name__ == "__main__":
    database = Database("fittrack.db")
    Application(database).mainloop()
