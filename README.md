# RunLog | Week 1

RunLog records AI coding experiments offline. Keeping the exact prompt, response, configuration and results together makes it easier to reproduce a run. The research question is whether extra project context improves the correctness of generated code.

## Windows desktop
Extract the complete archive into a writable folder. Double-click RunLog.exe. Select **Load example**, then **Save run**. Select a row under **Saved runs** to read it. The example is fictional. No model is called and no submitted code is executed. Use separate folders for practice and actual research.

The desktop app keeps runs.sqlite beside the executable. Close the app before copying this database. Entries are stored locally without encryption. Keep secrets and private evaluation cases out of the journal.

## Source and command line
Use Python 3.11 with Tkinter and SQLite. From the directory containing gui.py, run any of these commands.

```text
python gui.py
python main.py add example.json
python main.py list
python -m unittest -v
```

The GUI launched from source uses the source folder. The CLI uses the current folder unless given a file path, e.g. `python main.py --db demo.sqlite list`. Each add prints a new ID. The list command returns an array in ascending ID order. The GUI shows the newest entry first. Invalid data produces an error without inserting a row.

## Components and data
The desktop form (gui.py) and CLI (main.py) both call storage.save(db, data). The storage module calls validation.validate(data) before inserting a JSON record into SQLite. The read_all(db) function returns a list of records with integer IDs.

| JSON field | Input |
|---|---|
| context | A for minimal context or B for extended context |
| model, prompt, response | Nonblank strings identifying the model, full request and reply |
| temperature, seconds | Finite nonnegative numbers for model temperature and elapsed seconds |
| passed, total | Whole numbers with total above zero and passed between zero and total |

Use exactly the eight fields in example.json. The desktop form accepts a decimal comma or point. JSON numbers use a point.

## Checks
See [Acceptance criteria](Acceptance_Criteria.md) and [Development log](Development_Log.md). The six development tests start with a fresh database and use example.json as their baseline.

| Type | Input | Expected result |
|---|---|---|
| Typical | Unchanged example | ID 1 and identical fields |
| Typical | A with 5 passes, then B with 4 | A/5 followed by B/4 |
| Boundary | 0 of 6 in 0 seconds | Accepted with 0 passes |
| Boundary | 6 of 6 | Accepted with 6 passes |
| Invalid | 7 of 6 | ValueError and no row |
| Invalid | Whitespace prompt | ValueError and no row |

## Version history and packaging
The supplied RunLog.bundle contains the original history, including earlier Russian drafts. To restore it, run `git clone RunLog.bundle RunLog` from the Project directory. The adjacent Commit-ID.txt identifies this snapshot. The Windows binary was built with PyInstaller 6.22.3. To rebuild from source with that package installed, run the following in the source folder.

```text
python -m PyInstaller --onefile --windowed --name RunLog --icon icon.ico --add-data "mark.png:." --add-data "example.json:." gui.py
```

## Week 2
The planned compare(rows) function will calculate statistics and confidence intervals by context. This feature is intentionally deferred. Both independent sessions should start from the same agreed revision. Keep the evaluation cases outside any AI-accessible workspace.
