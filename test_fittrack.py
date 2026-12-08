# Nayonika:  References used to understand the automated testing and how to test the database without affecting the actual user behaviour.

#https://docs.python.org/3/library/unittest.html
# https://docs.python.org/3/library/sqlite3.html
# https://docs.python.org/3/library/tempfile.html

import unittest
from database import Database as DB

class TestFitTrack(unittest.TestCase): # the testing class will contain all the database test cases

        def setUp(self): # runs BEOFRE every individual test
            self.database = DB(":memory:") # creates a temporary database so the actual workout data is not affected

        def test_empty_database(self):  # checks whether a newly created database has no workout records
            workouts = self.database.get_workouts()  # retrieves all the workouts from the temporary database
            self.assertEqual(len(workouts), 0)  # checks whether the number of workouts is = 0 

        

        def tearDown(self):  # runs AFTER every individual test
            self.database.close()  # closes the temporary database connection


if __name__ == "__main__":
    unittest.main()  #