from src.services.students import list_students, get_student, dashboard_summary

def test_search_and_filter(db_path):
    assert len(list_students(search="STU-00001", db_path=db_path)) == 1
    assert len(list_students(outcome="Dropout", db_path=db_path)) == 1

def test_student_profile(db_path):
    student = get_student("STU-00001", db_path=db_path)
    assert student["display_name"] == "Student 00001"
    assert student["data"]["Age"] == 20

def test_dashboard_counts(db_path):
    result = dashboard_summary(db_path=db_path)
    assert result["total_students"] == 2
    assert result["outcomes"] == {"Dropout": 1, "Graduate": 1}
