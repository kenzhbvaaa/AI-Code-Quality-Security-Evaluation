import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from storage import save, read_all

def main():
    parser = argparse.ArgumentParser(description="RunLog")
    parser.add_argument("--db", default="runs.sqlite")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("add").add_argument("file", type=Path)
    commands.add_parser("list")
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as db:
            if args.action == "add":
                data = json.loads(args.file.read_text(encoding="utf-8-sig"))
                print(f"ID = {save(db, data)}")
            else:
                print(json.dumps(read_all(db), ensure_ascii=False, indent=2))
    except (sqlite3.Error, ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")

if __name__ == "__main__":
    main()

