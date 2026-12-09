# Nayonika:  References used to understand the automated testing and how to test the database without affecting the actual user behaviour.

#https://docs.python.org/3/library/unittest.html
# https://docs.python.org/3/library/sqlite3.html
# https://realpython.com/python-unittest/#organizing-your-tests-with-the-testcase-class
# https://python-basics-tutorial.readthedocs.io/en/latest/test/libs/unittest.html#example-testing-an-sqlite-database
# https://docs.python.org/3/library/tempfile.html

import unittest
from database import Database as DB
from views import validate_workout # imports the function from views used to validate workout details

class TestFitTrack(unittest.TestCase): # the testing class will contain all the database test cases

        def setUp(self): # runs BEOFRE every individual test
            self.database = DB(":memory:") # creates a temporary database so the actual workout data is not affected

            # some exercise details here to be used in multiple test cases
            self.exercises = self.database.get_exercises()
            self.first_exercise = self.exercises[0]
            self.second_exercise = self.exercises[1]

                
            self.exercise_id = self.first_exercise[0]
            self.third_exercise = self.exercises[2] # habiba - deadlift, the first back exercise

        # EMPTY DATABASE
        def test_empty_database(self):  # checks whether a newly created database has no workout records
            workouts = self.database.get_workouts()  # retrieves all the workouts from the temporary database
            self.assertEqual(len(workouts), 0)  # checks whether the number of workouts is = 0 

        # CRUD FUNCTIONALITY
        # CREATE
        def test_add_workout(self): # checks if a workout can be added
            exercise_id = self.database.get_exercises()[0][0] # get ID of the first exercise
            self.database.add_workout(exercise_id, "2026-12-07", 3, 10, 50) # add a sample workout
            workouts = self.database.get_workouts()
            self.assertEqual(len(workouts), 1) # check if the workout was added

        # READ
        def test_get_workout(self): # check if the saved workout details are alright
            exercise_id = self.database.get_exercises()[0][0]

            self.database.add_workout(exercise_id, "2026-12-07", 3, 10, 50)
            workout_id = self.database.get_workouts()[0][0] # get the ID of the workout that was just added
            workout = self.database.get_workout(workout_id)
            self.assertEqual(workout, (exercise_id, "2026-12-07", 3, 10, 50)) # compare the saved data with the entered data

        # UPDATE
        def test_edit_workout(self): # check if the changes made to a workout were saved
            exercise_id = self.database.get_exercises()[0][0]

            self.database.add_workout(exercise_id, "2026-12-07", 3, 10, 50)
            workout_id = self.database.get_workouts()[0][0]
            self.database.update_workout(workout_id, exercise_id, "2026-12-08", 4, 12, 60) #aedit the original workout details

            workout = self.database.get_workout(workout_id)
            self.assertEqual(workout, (exercise_id, "2026-12-08", 4, 12, 60)) # check if the new details get saved
            
            self.assertEqual(len(self.database.get_workouts()), 1) # makes sure editing does not add another workout instead chnaged the one already present

        # DELETE
        def test_delete_workout(self): # check if a workout can be deleted nicely
            exercise_id = self.database.get_exercises()[0][0]

            self.database.add_workout(exercise_id, "2026-12-07", 3, 10, 50)

            workout_id = self.database.get_workouts()[0][0]
            self.database.delete_workout(workout_id)
            workouts = self.database.get_workouts()
            self.assertEqual(len(workouts), 0) # check if the workout was removed WIHTOUT problem
            self.assertIsNone(self.database.get_workout(workout_id)) # make sure the deleted workout no longer exists   l      


        # DASHBOARD SUMMARY
        # Check each workout calculation separately to make sure the information provided to the front end is correct

        def test_total_entries(self): # check the total number of workout entries
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 50)
            self.database.add_workout(self.exercise_id, "2026-12-08", 4, 12, 60)

            entries, days, volume = self.database.get_summary()

            self.assertEqual(entries, 2)

        def test_training_days(self): # check if multiple workouts on the same day are counted as one training day
            
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 50)
            self.database.add_workout(self.second_exercise[0], "2026-12-07", 4, 12, 60)
            self.database.add_workout(self.exercise_id, "2026-12-08", 3, 10, 70)

            entries, days, volume = self.database.get_summary()

            self.assertEqual(days, 2) # three workout entries but only two training days


        def test_total_volume(self): # check if the training volume is calculated correctly
            
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 50)
            
            self.database.add_workout(self.exercise_id, "2026-12-08", 4, 12, 60)
            entries, days, volume = self.database.get_summary()

            expected_volume = (3 * 10 * 50) + (4 * 12 * 60) # number of sets multiplied by reps and weight
            self.assertEqual(volume, expected_volume)

        
        # habiba - testing history filters :] 


        def testFilters(self): # check that exercise, group and combined filters return the right rows

            self.database.add_workout(self.first_exercise[0], "2026-12-07", 3, 10, 50) # bicep curl (arms)
            self.database.add_workout(self.third_exercise[0], "2026-12-08", 2, 8, 100) # deadlift 9back)


            by_exercise = self.database.get_workouts(exercise_name="Bicep Curl") # only bicep curl rows
            self.assertEqual(len(by_exercise), 1) # one match
            self.assertEqual(by_exercise[0][2], "Bicep Curl") # the name column matches


            by_group = self.database.get_workouts(muscle_group="Arms") # only arms rows
            self.assertEqual(len(by_group), 1) # one match
            self.assertEqual(by_group[0][2], "Bicep Curl") # the name column matches

            both = self.database.get_workouts(exercise_name="Deadlift", muscle_group="Arms") # impossible combo
            self.assertEqual(len(both), 0) # no row can match both filters

            no_match = self.database.get_workouts(muscle_group="Legs") # nothing logged for arms
            self.assertEqual(len(no_match), 0) # empty list, not an error





        def testFiltersLeaveDataUntouched(self): # check that running a filter does not delete anything

            self.database.add_workout(self.first_exercise[0], "2026-12-07", 3, 10, 50) # one workout to start

            self.database.get_workouts(muscle_group="Back") # filter matches nothing, ignore the result

            self.assertEqual(len(self.database.get_workouts()), 1) # the workout needs to still exist 
        

        # WORKOUT PROGRESS AND STATISTICS
        # check the data used by the progress window, including the personal record, average weight and chronological order.
        # weights should not always increase 

        def test_personal_record(self): # check if the highest weight is returned

            self.database.add_workout(self.exercise_id, "2026-12-06", 3, 10, 50)
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 70)
            self.database.add_workout(self.exercise_id, "2026-12-08", 3, 10, 60)

            count, best_weight, average = self.database.get_exercise_stats(self.exercise_id)
            self.assertEqual(best_weight, 70)


        def test_average_weight(self): # check if the average weight is correct
            
            self.database.add_workout(self.exercise_id, "2026-12-06", 3, 10, 50)
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 70)
            
            self.database.add_workout(self.exercise_id, "2026-12-08", 3, 10, 60)

            count, best_weight, average = self.database.get_exercise_stats(self.exercise_id)

            expected_average = (50 + 70 + 60) / 3

            self.assertEqual(average, expected_average)


        def test_progress_order(self): # check if workout progress is arranged according to date

            # Adding the workouts in a different order to check if they are sorted correctly
            self.database.add_workout(self.exercise_id, "2026-12-08", 3, 10, 60)
            self.database.add_workout(self.exercise_id, "2026-12-06", 3, 10, 50)
            self.database.add_workout(self.exercise_id, "2026-12-07", 3, 10, 70)

            progress = self.database.get_progress(self.exercise_id)


            expected_progress = [ ("2026-12-06", 50), ("2026-12-07", 70),  ("2026-12-08", 60)]

            self.assertEqual(progress, expected_progress)

        def test_empty_progress(self): # check what happens when no progress has been recorded
            
            progress = self.database.get_progress(self.exercise_id)

            self.assertEqual(len(progress), 0)

        # INPUT VALIDATION
        # heck all kinds of valid and invalid inputs to check that incorrect workout details aren't saved to prevent invalid records
        # assertRaises checks whether the expected error is raised

        def test_invalid_date(self): # check if an invalid date is rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-02-30", "3", "10", "50")

        def test_invalid_sets(self): # check if zero sets are rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-12-07", "0", "10", "50")

        def test_invalid_reps(self): # check if negative reps are rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-12-07", "3", "-5", "50")

        def test_invalid_weight(self): # check if negative weight is rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-12-07", "3", "10", "-50")

        def test_empty_input(self): # check if an empty field is rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-12-07", "", "10", "50")



        def test_text_input(self): # check if text entered instead of a number is rejected
            with self.assertRaises(ValueError):

                validate_workout("2026-12-07", "three", "10", "50")



        def test_valid_workout(self): # check if a valid workout details are accepted
            workout = validate_workout("2026-12-07", "3", "10", "50")

            self.assertEqual(workout, ("2026-12-07", 3, 10, 50.0)) # check the values after converting them to the required data types


        def tearDown(self):  # runs AFTER every individual test
            self.database.close()  # closes the temporary database connection


if __name__ == "__main__":
    unittest.main()  #
