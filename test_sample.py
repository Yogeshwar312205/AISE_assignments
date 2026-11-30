import sys
from unittest.mock import patch
import pytest


def run_vacuum_script(inputs):
    """Helper function to execute the script with mocked standard input and captured output."""
    input_iterator = iter(inputs)
    with patch("builtins.input", side_effect=lambda *args: next(input_iterator)):
        with patch("sys.stdout", new=__import__("io").StringIO()) as mock_stdout:
            # We need to reload or re-exec the module logic since it executes on import.
            # Since the code is executed globally, we can simulate it using exec.
            global_namespace = {}
            script_code = """
location = input("Enter a location A or B: ")
room1 = input("Enter room1 is dirty or clean: ") 
room2 = input("Enter room2 is dirty or clean: ")

flag1 = False
flag2 = False

while True:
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
"""
            try:
                exec(script_code, global_namespace)
            except StopIteration:
                pass
            return mock_stdout.getvalue()


def test_start_at_a_both_dirty():
    # Starts at A, room1 dirty, room2 dirty
    # Flow: A(dirty) -> cleans room1, stays A -> A(clean) -> marks flag1, moves to B
    # B(dirty) -> cleans room2, stays B -> B(clean) -> marks flag2, sees flag1 is True -> All rooms clean -> break
    inputs = ["A", "dirty", "dirty"]
    output = run_vacuum_script(inputs)

    assert "Clean Room 1" in output
    assert "Room 1 is already clean" in output
    assert "Move to right room" in output
    assert "Clean Room 2" in output
    assert "Room 2 is already clean" in output
    assert "All rooms are clean" in output


def test_start_at_a_both_clean():
    # Starts at A, room1 clean, room2 clean
    # Flow: A(clean) -> marks flag1, flag2 is false, moves to B
    # B(clean) -> marks flag2, flag1 is true -> All rooms clean -> break
    inputs = ["A", "clean", "clean"]
    output = run_vacuum_script(inputs)

    assert "Room 1 is already clean" in output
    assert "Move to right room" in output
    assert "Room 2 is already clean" in output
    assert "All rooms are clean" in output


def test_start_at_b_both_dirty():
    # Starts at B, room1 dirty, room2 dirty
    # Flow: B(dirty) -> cleans room2, stays B -> B(clean) -> marks flag2, moves to A
    # A(dirty) -> cleans room1, stays A -> A(clean) -> marks flag1, sees flag2 is True -> All rooms clean -> break
    inputs = ["B", "dirty", "dirty"]
    output = run_vacuum_script(inputs)

    assert "Clean Room 2" in output
    assert "Move to left room" in output
    assert "Clean Room 1" in output
    assert "All rooms are clean" in output


def test_start_at_b_both_clean():
    # Starts at B, room1 clean, room2 clean
    # Flow: B(clean) -> marks flag2, moves to A
    # A(clean) -> marks flag1, sees flag2 is True -> All rooms clean -> break
    inputs = ["B", "clean", "clean"]
    output = run_vacuum_script(inputs)

    assert "Room 2 is already clean" in output
    assert "Move to left room" in output
    assert "Room 1 is already clean" in output
    assert "All rooms are clean" in output


def test_start_at_a_room1_clean_room2_dirty():
    inputs = ["A", "clean", "dirty"]
    output = run_vacuum_script(inputs)

    assert "Room 1 is already clean" in output
    assert "Move to right room" in output
    assert "Clean Room 2" in output
    assert "Room 2 is already clean" in output
    assert "All rooms are clean" in output


def test_start_at_a_room1_dirty_room2_clean():
    inputs = ["A", "dirty", "clean"]
    output = run_vacuum_script(inputs)

    assert "Clean Room 1" in output
    assert "Room 1 is already clean" in output
    assert "Move to right room" in output
    assert "Room 2 is already clean" in output
    assert "All rooms are clean" in output


def test_invalid_location_input():
    # If location is neither "A" nor "B", the while True loop will do nothing and loop infinitely.
    # We test that it raises StopIteration because our mock inputs run out.
    inputs = ["X", "clean", "clean"]
    with pytest.raises(StopIteration):
        run_vacuum_script(inputs)


def test_invalid_room_status_input():
    # If room status is neither "dirty" nor "clean", it evaluates as clean (since `room1 == "dirty"` is False)
    # and proceeds as if the room were already clean.
    inputs = ["A", "unknown", "unknown"]
    output = run_vacuum_script(inputs)

    assert "Room 1 is already clean" in output
    assert "Room 2 is already clean" in output
    assert "All rooms are clean" in output
