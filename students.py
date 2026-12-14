import json
from src.db.database import get_connection

def list_students(search="", outcome="", db_path=None):
    sql = "SELECT student_id, display_name, outcome FROM students WHERE 1=1"
    params = []
    if search:
        sql += " AND (student_id LIKE ? OR display_name LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]
    if outcome and outcome != "All":
        sql += " AND outcome = ?"
        params.append(outcome)
    sql += " ORDER BY student_id"
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

def get_student(student_id, db_path=None):
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT student_id, display_name, outcome, data_json FROM students WHERE student_id=?",
            (student_id,)).fetchone()
    if row is None:
        return None
    result = dict(row)
    result["data"] = json.loads(result.pop("data_json"))
    return result

def dashboard_summary(db_path=None):
    with get_connection(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        rows = conn.execute("SELECT outcome, COUNT(*) AS count FROM students GROUP BY outcome").fetchall()
    return {"total_students": total, "outcomes": {r["outcome"]: r["count"] for r in rows}}
