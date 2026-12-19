import json
from validation import validate

def prepare(db):
    db.execute("CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")

def save(db, data):
    validate(data)
    with db:
        prepare(db)
        return db.execute("INSERT INTO runs(payload) VALUES (?)", (json.dumps(data),)).lastrowid

def read_all(db):
    prepare(db)
    return [dict(id=i, **json.loads(payload)) for i, payload in
            db.execute("SELECT id, payload FROM runs ORDER BY id")]
