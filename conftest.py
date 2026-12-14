import pytest
from src.db.database import initialize_database, get_connection
from src.services.auth import hash_password

@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)
    with get_connection(path) as conn:
        conn.execute("INSERT INTO users(username,password_hash,role) VALUES (?,?,?)",
                     ("admin_test", hash_password("Secret123"), "Administrator"))
        conn.execute("INSERT INTO users(username,password_hash,role) VALUES (?,?,?)",
                     ("advisor_test", hash_password("Secret123"), "Advisor"))
        conn.execute("INSERT INTO students(student_id,display_name,outcome,data_json) VALUES (?,?,?,?)",
                     ("STU-00001", "Student 00001", "Graduate", '{"Age": 20}'))
        conn.execute("INSERT INTO students(student_id,display_name,outcome,data_json) VALUES (?,?,?,?)",
                     ("STU-00002", "Student 00002", "Dropout", '{"Age": 21}'))
    return path
