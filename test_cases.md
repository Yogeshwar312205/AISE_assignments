To test the provided code effectively using Python's `unittest` framework, the interactive `input()` calls and main loop logic are encapsulated into a testable function `vacuum_cleaner_agent(location, room1, room2)`. 

Printed outputs are captured and verified using `unittest.mock.patch('sys.stdout')`.

### Complete Executable Unit Test Code

```python
from io import StringIO
import sys
import unittest
from unittest.mock import patch


def vacuum_cleaner_agent(location, room1, room2, max_iterations=10):
    """Encapsulated version of the original source code for testing.

    Includes a max_iterations guard to prevent infinite loops during invalid
    input testing.
    """
    flag1 = False
    flag2 = False
    iterations = 0

    while True:
        # Safeguard against infinite loops for invalid inputs
        iterations += 1
        if iterations > max_iterations:
            print("Terminated: Max iterations reached (invalid state loop)")
            break

        if location == "A":
            if room1 == "dirty":
                print("Clean Room 1")
                room1 = "clean"
            else:
                print("Room 1 is already clean")
                flag1 = True

                if flag2:
                    print("All rooms are clean")
                    break

                print("Move to right room")
                location = "B"

        elif location == "B":
            if room2 == "dirty":
                print("Clean Room 2")
                room2 = "clean"
            else:
                print("Room 2 is already clean")
                flag2 = True

                if flag1:
                    print("All rooms are clean")
                    break

                print("Move to left room")
                location = "A"


class TestVacuumCleanerAgent(unittest.TestCase):

    # ==========================================
    # 2. NORMAL CASES
    # ==========================================

    @patch("sys.stdout", new_callable=StringIO)
    def test_start_A_both_dirty(self, mock_stdout):
        vacuum_cleaner_agent("A", "dirty", "dirty")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Clean Room 1",
            "Room 1 is already clean",
            "Move to right room",
            "Clean Room 2",
            "Room 2 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_start_B_both_dirty(self, mock_stdout):
        vacuum_cleaner_agent("B", "dirty", "dirty")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Clean Room 2",
            "Room 2 is already clean",
            "Move to left room",
            "Clean Room 1",
            "Room 1 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_start_A_room1_dirty_room2_clean(self, mock_stdout):
        vacuum_cleaner_agent("A", "dirty", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Clean Room 1",
            "Room 1 is already clean",
            "Move to right room",
            "Room 2 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_start_B_room1_dirty_room2_clean(self, mock_stdout):
        vacuum_cleaner_agent("B", "dirty", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Room 2 is already clean",
            "Move to left room",
            "Clean Room 1",
            "Room 1 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    # ==========================================
    # 3. EDGE CASES
    # ==========================================

    @patch("sys.stdout", new_callable=StringIO)
    def test_both_rooms_already_clean_start_A(self, mock_stdout):
        vacuum_cleaner_agent("A", "clean", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Room 1 is already clean",
            "Move to right room",
            "Room 2 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_both_rooms_already_clean_start_B(self, mock_stdout):
        vacuum_cleaner_agent("B", "clean", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Room 2 is already clean",
            "Move to left room",
            "Room 1 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)

    # ==========================================
    # 4. INVALID INPUT CASES
    # ==========================================

    @patch("sys.stdout", new_callable=StringIO)
    def test_invalid_location(self, mock_stdout):
        """Invalid locations like 'C' fail to match 'A' or 'B' and loop

        indefinitely.
        """
        vacuum_cleaner_agent("C", "clean", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        self.assertIn(
            "Terminated: Max iterations reached (invalid state loop)", output
        )

    @patch("sys.stdout", new_callable=StringIO)
    def test_case_sensitive_room_status(self, mock_stdout):
        """The source code checks strictly for 'dirty'.

        Uppercase 'DIRTY' will be treated as 'clean' by the else statement.
        """
        vacuum_cleaner_agent("A", "DIRTY", "clean")
        output = mock_stdout.getvalue().strip().split("\n")

        # "DIRTY" goes to the `else` block (treated as clean)
        self.assertIn("Room 1 is already clean", output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_empty_string_inputs(self, mock_stdout):
        """Empty inputs for room status are also treated as 'clean'."""
        vacuum_cleaner_agent("A", "", "")
        output = mock_stdout.getvalue().strip().split("\n")

        expected_output = [
            "Room 1 is already clean",
            "Move to right room",
            "Room 2 is already clean",
            "All rooms are clean",
        ]
        self.assertEqual(output, expected_output)


if __name__ == "__main__":
    unittest.main()
```

---

### How to Run the Tests
1. Save the code into a file named `test_vacuum.py`.
2. Execute the script from your terminal:
   ```bash
   python test_vacuum.py
   ```