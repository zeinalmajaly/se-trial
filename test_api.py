from fastapi.testclient import TestClient
from src.api.main import app
from src.db.database import get_connection
from src.services.auth import hash_password

def test_login_role_access_and_student_list(db_path, monkeypatch):
    import src.db.database as database
    monkeypatch.setattr(database, "DB_PATH", db_path)
    with get_connection(db_path) as conn:
        for username, role in [("admin_test", "Administrator"), ("advisor_test", "Advisor")]:
            conn.execute("INSERT OR IGNORE INTO users(username,password_hash,role) VALUES (?,?,?)",
                         (username, hash_password("Secret123"), role))
        conn.execute("INSERT OR IGNORE INTO students(student_id,display_name,outcome,data_json) VALUES (?,?,?,?)",
                     ("STU-00001", "Student 00001", "Graduate", '{"Age":20}'))
    client = TestClient(app)
    advisor = client.post("/auth/login", json={"username":"advisor_test","password":"Secret123"})
    assert advisor.status_code == 200
    advisor_headers = {"Authorization": "Bearer " + advisor.json()["access_token"]}
    assert client.get("/students", headers=advisor_headers).status_code == 200
    assert client.get("/admin/status", headers=advisor_headers).status_code == 403
    admin = client.post("/auth/login", json={"username":"admin_test","password":"Secret123"})
    admin_headers = {"Authorization": "Bearer " + admin.json()["access_token"]}
    assert client.get("/admin/status", headers=admin_headers).status_code == 200

def test_students_endpoint_requires_authentication():
    assert TestClient(app).get("/students").status_code == 401
