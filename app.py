"""Manage pending tasks from a simple terminal menu."""

import csv
from pathlib import Path


TODO_FILE = Path("todos.csv")
todos = []


def add_one_task(title):
    """Append a nonblank title and return whether a task was added."""
    title = title.strip()
    if not title:
        return False
    todos.append(title)
    return True


def print_list():
    """Display tasks in order using one-based positions."""
    if not todos:
        print("No pending tasks.")
        return
    for position, title in enumerate(todos, start=1):
        print(f"{position}. {title}")


def delete_task(number_to_delete):
    """Remove the task at a one-based position, if it exists."""
    if not 1 <= number_to_delete <= len(todos):
        return None
    return todos.pop(number_to_delete - 1)


def save_todos():
    """Write one task title per CSV row."""
    with TODO_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        for title in todos:
            writer.writerow([title])


def load_todos():
    """Replace the active list with the contents of the saved CSV."""
    with TODO_FILE.open(newline="", encoding="utf-8") as file:
        loaded_todos = []
        for row in csv.reader(file, strict=True):
            title = row[0].strip() if len(row) == 1 else ""
            if not title:
                raise ValueError("Expected one nonblank task title per CSV row.")
            loaded_todos.append(title)
    todos[:] = loaded_todos


def main():
    """Run the interactive menu until the user chooses to exit."""
    while True:
        print("\n1. Add task\n2. List tasks\n3. Delete task")
        print("4. Save tasks\n5. Load tasks\n6. Exit")
        try:
            choice = input("Choose an option: ").strip()
            if choice == "1":
                if add_one_task(input("Task title: ")):
                    print("Task added.")
                else:
                    print("Enter a task title.")
            elif choice == "2":
                print_list()
            elif choice == "3":
                print_list()
                if todos:
                    try:
                        position = int(input("Task position to delete: "))
                    except ValueError:
                        print("Enter a whole-number task position.")
                        continue
                    deleted_title = delete_task(position)
                    if deleted_title is None:
                        print("That task position does not exist.")
                    else:
                        print(f"Deleted: {deleted_title}")
            elif choice == "4":
                try:
                    save_todos()
                except OSError as error:
                    print(f"Could not save tasks: {error}")
                else:
                    print("Saved tasks to todos.csv.")
            elif choice == "5":
                try:
                    load_todos()
                except FileNotFoundError:
                    print("No saved tasks found. Save tasks to create todos.csv.")
                except (OSError, ValueError, csv.Error) as error:
                    print(f"Could not load tasks: {error}")
                else:
                    print("Loaded tasks from todos.csv.")
            elif choice == "6":
                return
            else:
                print("Choose a number from 1 to 6.")
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()
