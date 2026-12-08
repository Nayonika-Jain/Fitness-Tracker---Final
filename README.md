# CCT211-FIT-TRACK
Course: CCT211H5 – Fundamentals of User Interface Programming
Project 2 - Persistent Form
Contributors- Tegnoor kaur,
              Nayonika jain,
              Habiba Elhawary

FitTrack is a desktop strength-training tracker built for CCT211. It lets you
log exercises, review past workouts and see how your lifting chnages over time.

# Features 
- Add,edit and delete workouts
- Record the date, exercise, sets, reps per set and weight in pounds.
- View Total workout entries, training days and traning volume on the dashboard.
- Filter workout history by exercise or muscle group. Use reset to show all entries.
- Track your workout progress, select exercise to see your logged weights, a chart of your lifts and your personal record with the date and weight you set it.

Training days count each date once, even if you log several exercises that day.
Training volume is the sum of sets × reps per set × weight across all entries.
The dashboard shows all-time totals even when the history table is filtered.

# Installation 

Make sure Python 3 with Tkinter is installed. Open a terminal in the FitTrack
folder and run:

```bash
python -m pip install matplotlib tkcalendar
python main.py
```

If your computer uses `python3`, use it in both commands.

Alternatively, after downloading and unzipping this repository, you can run `main.py` in the code editor of your choice (such as Visual Studio Code, Pycharm, etc.)

# How to use 
1. Click Log Workout, choose a muscle group and exercise, and enter your workout.
   Use `YYYY-MM-DD` for the date.
2. To change or remove an entry, select its row and click Edit Selected or
   Delete Selected**.
3. Choose an exercise or muscle group and click Apply to filter the table.
   Click Reset to see all entries again.
4. Click View Progress to check an exercise's weight history and personal
   record. Click Weekly Frequency to see the number of entries per week.

FitTrack creates `fittrack.db` automatically if it doesn't exist. The database stores your workout entries locally so they are available after restarting the app.


