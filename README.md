# AI Student Success and Dropout-Risk Support System
## v0.1.0 – Application Foundation

This increment provides UCI CSV import, synthetic student identities, SQLite persistence, Administrator/Advisor login, student search/filter/profile pages, descriptive dashboard charts, and tests.

**No ML predictions are generated in v0.1.0.** The dashboard charts describe the imported dataset's existing outcome labels.

### Install
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### Dataset
Download the CSV from https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success and place it at `data/uci_student_data.csv`. Do not commit the raw CSV.

### Initialize and import
```bash
python -m src.scripts.initialize_db
python -m src.scripts.load_dataset --file data/uci_student_data.csv
```

### Run
Terminal 1:
```bash
uvicorn src.api.main:app --reload
```
Terminal 2:
```bash
streamlit run src/dashboard/app.py
```
API docs: http://127.0.0.1:8000/docs

### Demo credentials
| Role | Username | Password |
|---|---|---|
| Administrator | admin | Admin@123 |
| Advisor | advisor | Advisor@123 |

Change the demo passwords and `APP_SECRET` before any deployment. Passwords are stored as salted PBKDF2 hashes.

### Tests
```bash
pytest -q
```

### Roles
- Advisor: dashboard, student list/search/filter, student profiles.
- Administrator: all Advisor read permissions plus the administrator-only status endpoint.
- Account administration, audit log, exports, reports, predictions, explanations and follow-up workflow are later increments.

### Project structure
`src/api` FastAPI routes/auth; `src/dashboard` Streamlit UI; `src/db` SQLite; `src/scripts` initialization/import; `src/services` authentication/student queries; `tests` automated tests.

Synthetic IDs/names (e.g. STU-00001 / Student 00001) are generated for demonstration and are not real student identities.
