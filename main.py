from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from src.db.database import initialize_database, get_connection
from src.services.auth import verify_password, create_access_token
from src.services.students import list_students, get_student, dashboard_summary
from src.api.dependencies import require_roles

app = FastAPI(title="AI Student Success Support System API", version="0.1.0")

@app.on_event("startup")
def startup():
    initialize_database()

class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}

@app.post("/auth/login")
def login(request: LoginRequest):
    with get_connection() as conn:
        user = conn.execute(
            "SELECT username,password_hash,role,is_active FROM users WHERE username=?",
            (request.username,)).fetchone()
    if user is None or not user["is_active"] or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return {"access_token": create_access_token(user["username"], user["role"]),
            "token_type": "bearer", "role": user["role"], "username": user["username"]}

@app.get("/dashboard/summary")
def summary(user=Depends(require_roles("Administrator", "Advisor"))):
    return dashboard_summary()

@app.get("/students")
def students(search: str = Query("", max_length=100), outcome: str = Query("", max_length=80),
             user=Depends(require_roles("Administrator", "Advisor"))):
    return {"items": list_students(search, outcome)}

@app.get("/students/{student_id}")
def profile(student_id: str, user=Depends(require_roles("Administrator", "Advisor"))):
    student = get_student(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.get("/admin/status")
def admin_status(user=Depends(require_roles("Administrator"))):
    return {"message": "Administrator access confirmed", "role": user["role"]}
