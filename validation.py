import math


def validate(data):
    fields = {"context", "model", "temperature", "prompt", "response", "passed", "total", "seconds"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("Use exactly the fields shown in example.json.")
    if data["context"] not in ("A", "B"):
        raise ValueError("Choose context A or B.")
    for key in ("model", "prompt", "response"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"Enter the {key}.")
    for key in ("passed", "total"):
        if type(data[key]) is not int:
            raise ValueError(f"{key.title()} must be a whole number.")
    if data["total"] < 1:
        raise ValueError("Total must be at least 1.")
    if not 0 <= data["passed"] <= data["total"]:
        raise ValueError("Passed must be between 0 and Total.")
    for key in ("seconds", "temperature"):
        value = data[key]
        if type(value) not in (int, float) or value < 0 or (type(value) is float and not math.isfinite(value)):
            raise ValueError(f"{key.title()} must be a finite number of 0 or more.")
