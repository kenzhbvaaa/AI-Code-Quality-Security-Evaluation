# Week 1 acceptance criteria

These criteria were drafted with AI after the prototype was created. They document the intended behavior. The assignment asks students to define their own criteria before AI assistance.

Start each check with a fresh database. Use example.json as the baseline. An invalid record must leave the row count unchanged.

| ID | Requirement | Check | Expected result |
|---|---|---|---|
| AC1 | Store a run | Save the example and inspect it | All eight fields match |
| AC2 | List all runs | Save three runs and open the journal | All three are visible, newest first in the GUI and oldest first in the CLI |
| AC3 | Assign a unique ID | Save the same input twice | Two distinct IDs are assigned automatically |
| AC4 | Require complete entries | Remove each JSON field in turn. Try blank model, prompt and response strings separately | Each invalid input is rejected |
| AC5 | Validate test counts | With 10 total tests try 0, 5, 10, −2 and 15 passes | Only the first three are accepted |
| AC6 | Validate elapsed time | Try 0, 12.5, −5 and the text “fast” as seconds | Only finite nonnegative numbers are accepted |
| AC7 | Restrict context | Try A, B and C through the CLI | A and B are accepted, C is rejected. The GUI only offers A and B |
| AC8 | Preserve data | Close the app after saving and reopen it in the same folder | The ID and every field are unchanged |
