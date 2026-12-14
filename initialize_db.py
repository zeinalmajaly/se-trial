from src.db.database import initialize_database, get_connection
from src.services.auth import hash_password

def seed_demo_users():
    with get_connection() as conn:
        for username, password, role in [
            ("admin", "Admin@123", "Administrator"),
            ("advisor", "Advisor@123", "Advisor")
        ]:
            conn.execute(
                "INSERT OR IGNORE INTO users(username,password_hash,role) VALUES (?,?,?)",
                (username, hash_password(password), role))

if __name__ == "__main__":
    initialize_database()
    seed_demo_users()
    print("Database initialized; demo users ensured.")
