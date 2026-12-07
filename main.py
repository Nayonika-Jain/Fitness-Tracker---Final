"""FitTrack main application and workout history."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database import Database
from views import WorkoutWindow, ProgressWindow, WorkoutFrequencyWindow

# Colour palette used throughout the FitTrack interface
navy = "#101A36"
blue = "#243B65"
background = "#F5F7FA"
white = "#FFFFFF"
light_blue = "#E2E8F0"
row_blue = "#F1F5F9"
grey = "#64748B"


class Application(tk.Tk):
    def __init__(self, database):
        super().__init__()
        self.database = database
        self.title("FitTrack - Workout History")
        self.geometry("1000x600") # Increased the window size
        self.minsize(800, 480) # Prevent the window from becoming too small when resized
        self.configure(bg=background)

        # Closes the database when the user closes the application window
        self.protocol("WM_DELETE_WINDOW", self.close)

        self.build_widgets()
        self.refresh_workout_history()

    def build_widgets(self):

        # Made a navy blue header to separate the application title from the rest of the dashboard
        header = tk.Frame(self, bg=navy, padx=20, pady=20)
        header.pack(fill="x")

        heading = tk.Label(header, text="FitTrack", font=("Arial", 28, "bold"), bg=navy, fg=white)
        heading.pack(anchor="w")

        subtitle = tk.Label(header, text="Your personal strength training tracker", font=("Arial", 12), bg=navy, fg=light_blue)
        subtitle.pack(anchor="w", pady=(5, 0))

        # Made a lighter frame for the main dashboard content for constrast
        frame = tk.Frame(self, bg=background, padx=18, pady=18)
        frame.pack(fill="both", expand=True)

        #shows the workout totals above the toolbar
        self.dashboard_summary = tk.Label(
            frame, bg=background, fg=navy, font=("Arial" , 12)
        )
        self.dashboard_summary.pack(anchor="w")

        # Grouped the main action buttons into a separate frame for the toolbar
        toolbar = tk.Frame(frame, bg=background)
        toolbar.pack(fill="x", pady=14)

        # Created buttons with consistent widths and spacing
        for text, command in [("Log Workout", self.add), ("Edit Selected", self.edit), ("Delete Selected", self.delete), ("View Progress", self.progress),("Weekly Frequency", self.frequency)]:

            button = ttk.Button(toolbar, text=text, command=command, width=16)
            button.pack(side="left", padx=(0, 8), ipady=5)

        # Added a separate heading for the workout history section
        history_heading = tk.Label(frame, text="Workout History", font=("Arial", 18, "bold"),bg=background, fg=navy)
        history_heading.pack(anchor="w", pady=(8, 8))

        # this is to group the exercise and muscle group filters above the workout history.
        filters = tk.Frame(frame, bg=background)
        filters.pack(fill="x", pady=(0, 10))

        exercises = self.database.get_exercises()
        exercise_names = sorted(name for _, name, _ in exercises)
        muscle_groups = sorted({group for _, _, group in exercises})

        self.exercise_filter = tk.StringVar(value="All exercises")
        self.group_filter = tk.StringVar(value="All muscle groups")

        ttk.Combobox(
            filters,
            textvariable=self.exercise_filter,
            values=["All exercises"] + exercise_names,
            state="readonly",
        ).pack(side="left", padx=(0, 8))

        ttk.Combobox(
            filters,
            textvariable=self.group_filter,
            values=["All muscle groups"] + muscle_groups,
            state="readonly",
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            filters, text="Apply", command=self.refresh_workout_history
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            filters, text="Reset", command=self.reset_filters
        ).pack(side="left")

        table = tk.Frame(frame)
        table.pack(fill="both", expand=True)

        # Increased the table row height and font size for readability.
        # https://docs.python.org/3/library/tkinter.ttk.html#tkinter.ttk.Style

        style = ttk.Style()
                # Use the FitTrack navy palette for all ttk buttons.
        style.theme_use("clam")
        style.configure(
            "TButton",
            background=navy,
            foreground=white,
            font=("Arial", 12),
            padding=(12, 6),
        )
        style.map(
            "TButton",
            background=[("pressed", navy), ("active", blue)],
        )

        style.configure("Treeview", font=("Arial", 12), rowheight=32, background=white, foreground=navy, fieldbackground=white)
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"), background=light_blue, foreground=navy)
        style.configure("TLabel", font=("Arial", 12))

        # Highlighted the selected workout using the blue accent colour.
        style.map("Treeview", background=[("selected", blue)],
                foreground=[("selected", white)])

        columns = ("Date", "Exercise", "Sets", "Reps", "Weight (lbs)")

        self.tree = ttk.Treeview(table, columns=columns, show="headings", selectmode="browse")

        # Alternating row colours 
        # https://docs.python.org/3/library/tkinter.ttk.html#tkinter.ttk.Treeview.tag_configure

        # Alternating row colours with dark text for readability.
        self.tree.tag_configure("even", background=white, foreground=navy)
        self.tree.tag_configure("odd", background=row_blue, foreground=navy)
        
        for column, width in zip(columns, (120, 210, 65, 65, 100)):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width, minwidth=55, anchor="center")

        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # Status label matched to subtitle
        self.status = tk.Label(frame, text="", font=("Arial", 12), bg=background, fg=grey)
        self.status.pack(anchor="w", pady=(10, 0))

    def reset_filters(self):
        self.exercise_filter.set("All exercises")
        self.group_filter.set("All muscle groups")
        self.refresh_workout_history()

    def refresh_workout_history(self):
        exercise_name = self.exercise_filter.get()
        muscle_group = self.group_filter.get()

        # None tells the database to skip that filter.
        if exercise_name == "All exercises":
            exercise_name = None
        if muscle_group == "All muscle groups":
           muscle_group = None

        records = self.database.get_workouts(exercise_name, muscle_group)

        for item in self.tree.get_children():
                self.tree.delete(item)

        # Used enumerate and Treeview tags to alternate the row colors
        for index, record in enumerate(records):
            if index % 2 == 0:
                tag = "even"
            else:
                tag = "odd"

            # Uses the database workout ID as the row ID so edit and delete can find the correct entry
            self.tree.insert("", "end", iid=str(record[0]), values=record[1:], tags=(tag,))
        # updates the dashboard totals whenever the workout history refreshes
        entries, days, volume = self.database.get_summary()
        self.dashboard_summary.config(
            text=f"Entries: {entries}   |   Training days: {days}   |   "
                 f"Volume: {volume or 0:,.1f} lbs" # Habiba - added 'or 0' to account for if theres no entries yet
        )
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

    def frequency(self):
        # Open the weekly chart using the same workout database.
        WorkoutFrequencyWindow(self, self.database)

    def close(self):
        self.database.close()
        self.destroy()


if __name__ == "__main__":
    database = Database("fittrack.db")
    Application(database).mainloop()
