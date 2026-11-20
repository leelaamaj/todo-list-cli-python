# Todo List CLI with Python

Manage pending tasks from your terminal. Requires Python 3 and uses only the standard library.

```sh
python3 app.py
```

1. Choose **Add task** and enter a title. Repeat to add more tasks.
2. Choose **List tasks** to see the active tasks and their positions.
3. Choose **Delete task** and enter the current position. The remaining tasks are automatically renumbered.
4. Choose **Save tasks** to write the current list to `todos.csv` in your working directory.
5. Choose **Load tasks** to replace the active list with the saved list. In a new session, run the app from the same directory to load that file.
6. Choose **Exit** when done. Save before exiting if you want to keep your changes.

Run the checks with `python3 test.py`. They use temporary directories and leave your saved tasks alone.
