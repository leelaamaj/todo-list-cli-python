"""Check the rubric's task operations and the interactive CLI."""

import csv
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import app


class TodoTests(unittest.TestCase):
    def setUp(self):
        app.todos.clear()
        self.addCleanup(app.todos.clear)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.csv_path = self.directory / "todos.csv"
        file_patch = patch.object(app, "TODO_FILE", self.csv_path)
        file_patch.start()
        self.addCleanup(file_patch.stop)

    def test_add_appends_in_order(self):
        self.assertTrue(app.add_one_task("Call carrier"))
        self.assertTrue(app.add_one_task("Check inventory"))
        self.assertFalse(app.add_one_task("   "))
        self.assertEqual(app.todos, ["Call carrier", "Check inventory"])

    def test_list_displays_one_based_positions(self):
        app.todos.extend(["Call carrier", "Check inventory"])
        output = StringIO()
        with redirect_stdout(output):
            app.print_list()
        self.assertEqual(output.getvalue(), "1. Call carrier\n2. Check inventory\n")

    def test_delete_removes_only_selected_position(self):
        app.todos.extend(["Call carrier", "Check inventory", "Call carrier"])
        self.assertIsNone(app.delete_task(0))
        self.assertIsNone(app.delete_task(4))
        self.assertEqual(app.delete_task(2), "Check inventory")
        self.assertEqual(app.todos, ["Call carrier", "Call carrier"])

    def test_delete_from_empty_list(self):
        self.assertIsNone(app.delete_task(1))
        self.assertEqual(app.todos, [])

    def test_save_writes_valid_csv(self):
        app.todos.extend(['Check bay 2, gate "A"', "Llamar a José"])
        app.save_todos()
        with self.csv_path.open(newline="", encoding="utf-8") as file:
            self.assertEqual(list(csv.reader(file)), [[title] for title in app.todos])

    def test_load_replaces_the_active_list(self):
        self.csv_path.write_text('  Dispatch  \n"Check bay 2, gate ""A"""\n', encoding="utf-8")
        app.todos.append("Old task")
        app.load_todos()
        self.assertEqual(app.todos, ["Dispatch", 'Check bay 2, gate "A"'])
        self.csv_path.write_text("", encoding="utf-8")
        app.load_todos()
        self.assertEqual(app.todos, [])

    def test_invalid_csv_does_not_replace_active_tasks(self):
        app.todos.append("Call carrier")
        for bad_row in ("unexpected,extra field\n", "\n", "   \n"):
            with self.subTest(bad_row=bad_row):
                self.csv_path.write_text(f"Dispatch\n{bad_row}", encoding="utf-8")
                with self.assertRaises(ValueError):
                    app.load_todos()
                self.assertEqual(app.todos, ["Call carrier"])

    def test_csv_round_trip_preserves_embedded_newline(self):
        title = "Call carrier\nConfirm dispatch time"
        app.add_one_task(title)
        app.save_todos()
        app.todos.clear()
        app.load_todos()
        self.assertEqual(app.todos, [title])

    def run_cli(self, commands):
        return subprocess.run(
            [sys.executable, str(Path(app.__file__).resolve())],
            cwd=self.directory,
            input=commands,
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        ).stdout

    def test_cli_across_two_runs(self):
        first_run = self.run_cli(
            '5\n1\nCall carrier\n1\nCheck inventory\n1\nGate "A", bay 2\n'
            '2\n3\nabc\n3\n0\n3\n2\n2\n4\n6\n'
        )
        self.assertIn("No saved tasks found.", first_run)
        self.assertEqual(first_run.count("Task added."), 3)
        self.assertIn('1. Call carrier\n2. Check inventory\n3. Gate "A", bay 2', first_run)
        self.assertIn("Enter a whole-number task position.", first_run)
        self.assertIn("That task position does not exist.", first_run)
        self.assertIn("Deleted: Check inventory", first_run)
        self.assertIn('1. Call carrier\n2. Gate "A", bay 2', first_run)
        self.assertIn("Saved tasks to todos.csv.", first_run)

        second_run = self.run_cli("2\n5\n2\n6\n")
        self.assertIn("No pending tasks.", second_run)
        self.assertIn("Loaded tasks from todos.csv.", second_run)
        self.assertIn('1. Call carrier\n2. Gate "A", bay 2', second_run)

    def test_cli_handles_empty_list_and_title(self):
        output = self.run_cli("3\n1\n\n2\n6\n")
        self.assertEqual(output.count("No pending tasks."), 2)
        self.assertIn("Enter a task title.", output)
        self.assertNotIn("Task position to delete:", output)
        self.assertNotIn("Task added.", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
