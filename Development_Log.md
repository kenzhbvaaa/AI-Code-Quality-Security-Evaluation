# Development log | 19 December 2026

Tool: Codex (GPT-6). The selected approaches for future comparison are code generation and code review. The work below used code generation and AI-assisted documentation. Individual implementation, verification and correction times were not measured. No timing estimates are presented as measurements.

| Task | Context and success condition | Decision and verification | Issues and corrections |
|---|---|---|---|
| Specify a run and development cases | Assignment PDF and Week 1 checklist. Two cases per category | Created example.json and six expected outcomes in test_runs.py | No defects observed in the test definitions |
| Build the prototype | Save valid data, reject invalid data and preserve it across restarts | CLI, validation and SQLite. Six tests passed. Separate add and list processes returned the same record | Console displayed Cyrillic incorrectly. UTF-8 JSON verification confirmed the stored data |
| Document criteria | User requested eight criteria after implementation | Documented AC1–AC8 with checks and expected outcomes | These AI-assisted criteria were written after development. Practice evaluation examples are excluded from Git |
| Add the desktop client | English monochrome interface with no terminal required. Retain the existing storage and CLI | Tkinter form, sample data, selectable history and Windows executable. Exercised sample loading, saving, reading details and rejecting an invalid count at two window sizes | The response initially required scrolling on the default window. Compact metadata made the sample response visible. Statistics remain deferred |
