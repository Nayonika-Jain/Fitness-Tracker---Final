"""Tkinter form and progress windows."""
import tkinter as tk
from tkinter import ttk, messagebox
import re
import sqlite3

# Used tkcalendar to let users select workout dates instead of typing
# https://tkcalendar.readthedocs.io/en/stable/Calender.html
from tkcalendar import Calendar

from datetime import datetime # load datetime so we can turn date text into real dates for the week graph
from matplotlib.figure import Figure # habiba - a blank drawig figure we can plot graphs on
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # this is what will let a matplotlib figure live inside a tkinter window :]

# Colour palette used throughout the FitTrack interface
navy = "#101A36"
blue = "#243B65"
background = "#F5F7FA"
white = "#FFFFFF"
light_blue = "#E2E8F0"
row_blue = "#F1F5F9"
grey = "#64748B"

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

    # Nayonika: While testing the form with invalid inputs, I noticed that the general error messages made it confusing to identify which field needs to be corrected.
    # Improved the existing input validation by checking for empty fields, validating sets, reps and weight separately.
    # Added detailed error messages so users know exactly which field needs to be corrected
    # This prevents invalid workout data from being saved to the database. 

    # Check for empty fields before converting the input into numbers
    if not sets_text.strip():
        raise ValueError("Please enter the number of sets.")

    if not reps_text.strip():
        raise ValueError("Please enter the number of reps.")

    if not weight_text.strip():
        raise ValueError("Please enter the weight.")

    # Validate each field separately so that the user knows what to correct if something need to be fixed
    try:
        sets = int(sets_text)

    except ValueError:
        raise ValueError("Sets must be a whole number.")


    if not 1 <= sets <= 100:
        raise ValueError("Sets must be between 1 and 100.")


    try:
        reps = int(reps_text)

    except ValueError:
        raise ValueError("Reps must be a whole number.")


    if not 1 <= reps <= 1000:
        raise ValueError("Reps must be between 1 and 1000.")

    # Weight might contain decimal values, unlike sets and reps
    try:
        weight = float(weight_text)
    except ValueError:
        raise ValueError("Weight must be a valid number.")

    if not 0 <= weight <= 2000:
        raise ValueError("Weight must be between 0 and 2000 lbs.")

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
        self.configure(bg=background) # Matched the popup background with the main dashboard

        # Set today's date as the default for new workout entries
        self.date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))


        self.group_var = tk.StringVar()
        self.exercise_var = tk.StringVar()
        self.sets_var = tk.StringVar()
        self.reps_var = tk.StringVar()
        self.weight_var = tk.StringVar()

        # Macthed the form colour to the background and spacing of the dashboard
        form = tk.Frame(self, bg=background, padx=18, pady=18)
        form.pack(fill="both", expand=True)

        # Matched heading colour and font with the dashboard
        heading = tk.Label(form, text=self.title(), font=("Arial", 18, "bold"), bg=background, fg=navy)

        heading.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        
        fields = [("Workout date", self.date_var),
                  ("Muscle group", self.group_var),
                  ("Exercise", self.exercise_var), ("Sets", self.sets_var),
                  ("Reps per set", self.reps_var), ("Weight (lbs)", self.weight_var)]
        
        groups = []
        for exercise in self.exercises:
            if exercise[2] not in groups:
                groups.append(exercise[2])

        for row, (label, variable) in enumerate(fields, start=1):
            # Consistent colour and font for labels
            field_label = tk.Label(form, text=label, font=("Arial", 12), bg=background, fg=navy)
            field_label.grid(row=row, column=0, sticky="w", padx=(0, 12), pady=6)

            # Added a dropdown calendar to make date selection easier
            # Also prevent incorrectly formatted dates
            if label == "Workout date":
                # Match the date selector with the other dropdown fields
                widget = ttk.Combobox(form, textvariable=self.date_var, font=("Arial", 12), state="readonly", width=25)

                # Open the calendar instead of the regular dropdown list
                widget.bind("<Button-1>", self.show_calendar)

            elif label == "Muscle group":
                widget = ttk.Combobox(form, textvariable=variable, font=("Arial", 12), 
                                      values=groups, state="readonly", width=25)
                widget.bind("<<ComboboxSelected>>", self.change_group)
            
            elif label == "Exercise":
                widget = ttk.Combobox(form, textvariable=variable, font=("Arial", 12), 
                                      state="readonly", width=25)
                self.exercise_box = widget
            
            else:
                # https://tkdocs.com/shipman/entry.html
                widget = tk.Entry(form, textvariable=variable, width=28, font=("Arial", 12), bg=white, fg=navy, insertbackground=navy)
            
            widget.grid(row=row, column=1, sticky="ew", pady=6)

        # Used a smaller grey font for additional instructions.
        note = tk.Label(form,
                        text="Use one weight and rep count for all sets in an entry.",
                        font=("Arial", 11), bg=background, fg=grey, wraplength=330)

        note.grid(row=7, column=0, columnspan=2, sticky="w", pady=(8, 12))

        # Matched the Cancel/ Save buttons to the rest of the dashboard.
        save_button = ttk.Button(form, text="Save", command=self.save, width=16)
        save_button.grid(row=8, column=0, sticky="ew", padx=(0, 8), ipady=5)

        cancel_button = ttk.Button(form, text='Cancel', command= self.destroy, width=16)
        cancel_button.grid(row=8, column=1, sticky="ew", ipady=5)


        self.group_var.set(groups[0])
        self.change_group()
        if workout_id is not None:
            self.load_workout()

        if self.winfo_exists():
            self.focus_set()

    # Override the default dropdown event to open our calendar instead
    # https://tkdocs.com/tutorial/concepts.html#events      
    def show_calendar(self, event):
        self.open_calendar()
        return "break" # prevents the default dropdown list from opening

    # Used a separate Toplevel window because DateEntry caused rendering issues on mac
    def open_calendar(self):
        # Create a separate window for selecting the workout date 
        calendar_window = tk.Toplevel(self)
        calendar_window.title("Select Workout Date")
        calendar_window.configure(bg=background)
        calendar_window.resizable(False, False)
        calendar_window.transient(self)

        # Display the currently selected date when the calendar opens
        current_date = datetime.strptime(self.date_var.get(), "%Y-%m-%d")

        calendar = Calendar(calendar_window, selectmode="day",
                    year=current_date.year, month=current_date.month, day=current_date.day,
                    date_pattern="yyyy-mm-dd",
                    font=("Arial", 13),
                    background=navy,
                    foreground=white,
                    normalbackground=navy,
                    normalforeground=white,
                    weekendbackground=navy,
                    weekendforeground=white,
                    headersbackground=navy,
                    headersforeground=white,
                    othermonthbackground=navy,
                    othermonthforeground="#A0AEC0",
                    othermonthwebackground=navy,
                    othermonthweforeground="#A0AEC0",
                    selectbackground=blue,
                    selectforeground=white,
                    borderwidth=0, showweeknumbers=False)

        calendar.pack(padx=20, pady=20)

        # Update the workout date and close the calendar
        def select_date():
            self.date_var.set(calendar.get_date())
            calendar_window.destroy()

        select_button = ttk.Button(calendar_window, text="Select Date", command=select_date)
        select_button.pack(pady=(0, 15))

        calendar_window.focus_set()
        calendar_window.grab_set()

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

        # Display the previously saved workout date in the calendar when editing
        self.date_var.set(workout_date)

        self.sets_var.set(str(sets))
        self.reps_var.set(str(reps))
        self.weight_var.set(str(weight))

    def save(self):
        try:
            selected_date = self.date_var.get()

            values = validate_workout(selected_date, self.sets_var.get(), self.reps_var.get(), self.weight_var.get())
            
            exercise_id = None
            for exercise in self.exercises:
                if exercise[1] == self.exercise_var.get():
                    exercise_id = exercise[0] # nayonika can u test both save paths?
            if exercise_id is None:
                raise ValueError("Select an exercise.") # a missing ID emans this is a new entry
                                                #exisitg ID tells us which entry to update 
            if self.workout_id is None:
                self.database.add_workout(exercise_id, values[0], values[1],
                                          values[2], values[3])
            else:
                self.database.update_workout(self.workout_id, exercise_id,
                                             values[0], values[1], values[2], values[3])
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Cannot save workout", str(error), parent=self) # we keep the form open so uswer can fix the entry and try again
            return
        self.on_save()
        self.destroy()


class ProgressWindow(tk.Toplevel):
    def __init__(self, parent, database):
        super().__init__(parent)
        self.database = database
        self.exercises = database.get_exercises()
        self.title("Exercise Progress")
        self.geometry("600x700") # habiba - made the window taller to fit the new graphing section
        self.configure(bg=background)
        self.exercise_var = tk.StringVar(value=self.exercises[0][1])
        frame = tk.Frame(self, bg=background, padx=18, pady=18)
        frame.pack(fill="both", expand=True)

        # consistent heading colours and font sizes
        heading = tk.Label(frame, text="Exercise Progress", font=("Arial", 18, "bold"), bg=background, fg=navy)
        heading.pack(anchor="w")

        exercise_label = tk.Label(frame, text="Select exercise", font=("Arial", 12), bg=background, fg=navy)
        exercise_label.pack(anchor="w", pady=(12, 4))

        # Collected exercise names to be displayed in the dropdown
        exercise_names = []

        for exercise in self.exercises:
            exercise_names.append(exercise[1])

        box = ttk.Combobox(frame, textvariable=self.exercise_var, state="readonly", values=exercise_names, font=("Arial", 12))
        box.pack(fill="x")
        box.bind("<<ComboboxSelected>>", self.refresh_workout_history)

        # Matched the summary and history heading with the dashboard
        self.summary = tk.Label(frame, text="", font=("Arial", 12), bg=background, fg=navy)
        self.summary.pack(anchor="w", pady=12)

        history_label = tk.Label(frame, text="Weight history (oldest to newest)", font=("Arial", 12, "bold"), bg=background, fg=navy)
        history_label.pack(anchor="w")

        table = tk.Frame(frame, bg=white)
        table.pack(fill="x", pady=8)
        
        # Set the table height to limited  to leave more space for the progress graph
        self.tree = ttk.Treeview(table, columns=("Date", "Weight"), show="headings", selectmode="browse", height=4)
        
        # Added the alternating row colours like the main workout table
        self.tree.tag_configure("even", background=white, foreground=navy)
        self.tree.tag_configure("odd", background=row_blue, foreground=navy)

        self.tree.heading("Date", text="Date")
        self.tree.heading("Weight", text="Weight (lbs)")
        self.tree.column("Date", width=150)
        self.tree.column("Weight", width=150)
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)   
        
        self.pr_label = tk.Label(frame, text="", font=("Arial", 12, "bold"), bg=background, fg=navy)
        # habiba - add a label to show the personal record for the selected exercise
        
        self.pr_label.pack(anchor="w"
                           ) # habiba - position the personal record label below the table
        self.figure = Figure(figsize=(5.2, 2.5), dpi=100)# habiba - blank figure measure in inches # Nayonika: changed dimensions
        self.ax= self.figure.add_subplot(111) # habiba - thh plotting area within the figure, where the graph lines get drawn
        self.chart = FigureCanvasTkAgg(self.figure, master = frame) # wraps the figure so tkinter can display it
        self.chart.get_tk_widget().pack(fill = "x", pady = (0, 8)) # showb the figure inside the window

        # Matched the Close button with the other application buttons
        close_button = ttk.Button(frame, text="Close", command=self.destroy, width=16)
        close_button.pack(anchor="e", ipady=5, pady=(10, 0))
        
        self.refresh_workout_history()
        self.focus_set()
        self.grab_set()

    def refresh_workout_history(self, event=None):
        exercise_id = None
        for exercise in self.exercises:
            if exercise[1] == self.exercise_var.get():
                exercise_id = exercise[0]
        count, highest, average = self.database.get_exercise_stats(exercise_id)
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = self.database.get_progress(exercise_id) # habiba - get this exercises date and weifht once so the graph can reuse it

        if count == 0:
            self.summary.config(text="No workouts logged for this exercise.")

            # Nayonika - Clear the previous graph when there are no workout records
            self.pr_label.config(text="")
            self.ax.clear()
            self.ax.set_title("No workout data available")
            self.chart.draw()
            return
        
        self.summary.config(text=f"Entries: {count}   |   Best: {highest:g} lbs   |   "
                                 f"Average: {average:.1f} lbs")

        # Alternated row colours
        for index, row in enumerate(rows):
            if index % 2 == 0:
                tag = "even"
            else:
                tag = "odd"

            self.tree.insert("", "end", values=row, tags=(tag,))


        # using matplotlib for the graphing section of this program ^^
        best_weight = rows[0][1] # habiba - start comparing from the first entry, the loop replaces this if any lift is heavier
        best_date = rows[0][0] # keep its date for now, updated whenever a new best is found
        for row in rows: # loop over each history entry to find the "true" record
            if row[1] < best_weight: # check whether this entry beats the current best - changed the less-than/more-than to reflect the PB as the lowest weight (it was fine before why didn't it stay??)
                best_weight = row[1] # if so? cool! this one becomes the new best
                best_date = row[0] # this date becomes the date of the record
        self.pr_label.config(text = 'Personal Record: ' + str(best_weight)+"lbs on " + best_date) # showing the heaviest lift and when it happened
        self.ax.clear() # wipe yhr previous graph so the new onw ia a clean slate
        pairs = [] # an empty list to hold every entry as a weight/date pair
        for row in rows: # looping over each entry
            pairs.append((row[1], row[0])) # saving the weight first, then the date, so its organized by weight
        pairs.sort() # sorting by lowest to highest weight
        weights = [] # the list of weights in their (now sorted!) order
        for pair in pairs: # looping over the sorted order
            weights.append(pair[0]) # get each weight
        if len(pairs) == 1: # only one workout, so a line is impossible
            self.ax.plot([0],[weights[0]], marker = "o", color = "red") # plotting a single red dot, my fav (and objectively the coolest) colour /silly
            self.ax.set_xticks([0]) # hide extra empty numbers along the bottom
            self.ax.set_xlim(-1, 1) # give the one dot breathing room ^^
        else:
            self.ax.plot(range(len(weights)), weights, marker = "o", color = "red") # a single plot call draws the connected line and a dot on each workout, in weight order so the user sees their progression :]
            self.ax.annotate(f"Record: {best_weight} lbs", xy=(len(weights) - 1, weights[-1]), xytext=(-8, 8), textcoords="offset points", ha="right", color="red") # adjusted this so it shows lowest weight, in retrospect i should have NOOOOT worked on this while drowsy
            self.ax.set_xlabel("Data points from lowest to highest weight") # a label on the X axis
            self.ax.set_ylabel("Weight (in lbs)") # caption on the Y axis
            self.ax.set_xticklabels([]) # hiding the position numbers, since I'm organizing the axis by weight order (not dates)
            self.ax.figure.tight_layout() # this shrinks the padding so nothing gets cut off with how teeny the figure is
        self.chart.draw() # redrawing the figure on screen with the new graph

# habiba - adding a new class for the weekly frequency chart
# a popup window showing how many workouts were logged per week !!
class WorkoutFrequencyWindow(tk.Toplevel):
    def __init__(self, parent, database): # the setup method that takes the main window and the database
        super().__init__(parent) # this makes the popup window attached to the main window
        self.database = database # remembering the database so this window loads the workout data
        self.title("Weekly Workout Frequency") 
        self.geometry ("600x430") 
        frame = ttk.Frame(self, padding = 18) # making a container frame
        frame.pack(fill = "both", expand= True) # put the frame in and let it fill the window
        ttk.Label(frame, text = "Weekly Workout Frequency",
                  font=("Arial", 18, "bold")).pack(anchor="w") # heading formatting
        self.canvas = tk.Canvas(frame, width = 560, height = 300, bg = "White") # drawing area where the bars are gonna be shown
        self.canvas.pack(fill = "both", expand = True, pady= 10) # showing the draw area and let it t=ake whats left of the space
        ttk.Button(frame, text = "Close", command= self.destroy).pack(anchor = "e") # making a close button in the bottom right
        self.draw_bars() # runs the method that counts workouts per week and drawing the bars
        self.focus_set() # giving this window the keyboard focus
        self.grab_set() # blocking input to the big window until this one is off

    def draw_bars(self): # method that counts the workouts per week and draws a bar each week
        counts = {} # making an empty dictionairy that will map a week number to a workout count
        for record in self.database.get_workouts(): # go and loop over each workout
            day = datetime.strptime(record[1], "%Y-%m-%d").date() # using datetime module to turn the workout date text into a real date
            week = day.isocalendar()[1] # get which week of the year this date falls in as a number
            # habiba, shud we include the year here too? week 1 comes up every year
            if week not in counts:
                counts[week] = 0 # if we havent counted this week yet, start that week's count at index 0
            counts[week] = counts[week] + 1 # adding one workout to that weeks count
        self.canvas.delete("all") # clear the drawing area before drawing
        if len(counts) ==0 : # if there's no workouts at all:
            self.canvas.create_text(280, 150, text = "No Workouts logged yet. Go Get some reps in!") # showing a message instead of the bars, highkey have no idea how workouts work so feel free to change this message :]
            return
        weeks = sorted(counts) # get the week members sorted from earliest to latest
        biggest = max(counts.values()) # the largest weekly count which sets the tallest bar
        width=560
        height=300
        pad=40
        bar_width = (width - 2 * pad) / len(weeks) # divide the usable width evenly between the weeks
        for i in range(len(weeks)): 
            week = weeks[i] # looping over the positions of each week and get this weeks number
            bar_height = counts[week] * (height - 2 * pad) / biggest # scaling this weeks count so the biggest week reaches the top
            x1 = pad + i * bar_width + 5 # the left edge of this bar with a small gap
            y1 = height - pad - bar_height # the bottom edge of every bar sits on the baseline
            x2 = pad + (i+1) * bar_width - 5 # the right edge of this bar with a small gap
            y2 = height - pad # the bottom edge of each bar sits on the baseline
            self.canvas.create_rectangle(x1, y1, x2, y2, fill = "purple") # drawing the bar as a filled rectangle
            self.canvas.create_text((x1 + x2) / 2, y1-10, text=str(counts[week])) # writing the count number just above the bar
            self.canvas.create_text((x1+ x2) / 2, height - pad + 14, text= "Week " + str(week)) # writing the week number ubnder the bar
            self.canvas.create_line(pad, height - pad, width - pad, height - pad) # drawing a baseline along the bottom of the bars


