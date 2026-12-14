import argparse, json
import pandas as pd
from src.db.database import initialize_database, get_connection
from src.scripts.initialize_db import seed_demo_users

def import_dataset(csv_path, db_path=None):
    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    if df.empty:
        raise ValueError("The dataset is empty.")
    target = next((c for c in df.columns if c.strip().lower() in {"target", "outcome"}), None)
    if target is None:
        raise ValueError("Expected a 'Target' or 'outcome' column.")
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM students")
        for index, row in df.iterrows():
            number = index + 1
            record = {str(k): (None if pd.isna(v) else v.item() if hasattr(v, "item") else v)
                      for k, v in row.items()}
            conn.execute(
                "INSERT INTO students(student_id,display_name,outcome,data_json) VALUES (?,?,?,?)",
                (f"STU-{number:05d}", f"Student {number:05d}", str(row[target]).strip(),
                 json.dumps(record, ensure_ascii=False, default=str)))
    seed_demo_users()
    return len(df)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    print(f"Imported {import_dataset(args.file)} records.")
