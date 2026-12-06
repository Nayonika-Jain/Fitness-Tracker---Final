"""SQLite data model for FitTrack."""
import sqlite3


EXERCISES = [
    ("Bench Press", "Chest"),
    ("Incline Dumbbell Press", "Chest"),
    ("Chest Fly", "Chest"),
    ("Deadlift", "Back"),
    ("Lat Pulldown", "Back"),
    ("Seated Row", "Back"),
    ("Squat", "Legs"),
    ("Leg Press", "Legs"),
    ("Leg Curl", "Legs"),
    ("Shoulder Press", "Shoulders"),
    ("Lateral Raise", "Shoulders"),
    ("Bicep Curl", "Arms"),
    ("Tricep Extension", "Arms"),
]


class Database:
    def __init__(self, filename="fittrack.db"):
        self.conn = sqlite3.connect(filename)
        # SQLite requires this setting to enforce foreign key constraints.
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.setup()

    def setup(self):
        cursor = self.conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS exercises (
            exercise_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            muscle_group TEXT NOT NULL
        )""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS workouts (
            workout_id INTEGER PRIMARY KEY,
            exercise_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            sets INTEGER NOT NULL,
            reps INTEGER NOT NULL,
            weight REAL NOT NULL,
            FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
        )""")
        cursor.execute("SELECT COUNT(*) FROM exercises")
        if cursor.fetchone()[0] == 0:
            for exercise in EXERCISES:
                cursor.execute(
                    "INSERT INTO exercises (name, muscle_group) VALUES (?, ?)",
                    exercise
                )
        self.conn.commit()

    def get_exercises(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT exercise_id, name, muscle_group FROM exercises "
                       "ORDER BY muscle_group, name")
        return cursor.fetchall()

    def get_workouts(self):
        cursor = self.conn.cursor() # this shows newer dates first( if two workouts share date show higher workout id first)
        cursor.execute("""SELECT w.workout_id, w.date, e.name, w.sets,
                                 w.reps, w.weight
                          FROM workouts w JOIN exercises e
                          ON w.exercise_id = e.exercise_id
                          ORDER BY w.date DESC, w.workout_id DESC""")
        return cursor.fetchall()

    def get_workout(self, workout_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT exercise_id, date, sets, reps, weight
                          FROM workouts WHERE workout_id = ?""",
                       (workout_id,))
        return cursor.fetchone()

    def add_workout(self, exercise_id, date, sets, reps, weight):
        cursor = self.conn.cursor()
        cursor.execute("""INSERT INTO workouts
                          (exercise_id, date, sets, reps, weight)
                          VALUES (?, ?, ?, ?, ?)""",
                       (exercise_id, date, sets, reps, weight))
        self.conn.commit()

    def update_workout(self, workout_id, exercise_id, date, sets, reps, weight):
        cursor = self.conn.cursor()
        cursor.execute("""UPDATE workouts SET exercise_id = ?, date = ?,
                          sets = ?, reps = ?, weight = ? WHERE workout_id = ?""",
                       (exercise_id, date, sets, reps, weight, workout_id))
        self.conn.commit()

    def delete_workout(self, workout_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM workouts WHERE workout_id = ?", (workout_id,))
        self.conn.commit()

    def get_progress(self, exercise_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT date, weight FROM workouts
                          WHERE exercise_id = ? ORDER BY date, workout_id""",
                       (exercise_id,))
        return cursor.fetchall()

    def get_exercise_stats(self, exercise_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT COUNT(*), MAX(weight), AVG(weight)
                          FROM workouts WHERE exercise_id = ?""",
                       (exercise_id,))
        return cursor.fetchone()

    def close(self):
        self.conn.close()
