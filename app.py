import requests
import pandas as pd
import streamlit as st

API_URL = "http://127.0.0.1:8000"
st.set_page_config(page_title="Student Success Support", page_icon="🎓", layout="wide")

def api_get(path, token, params=None):
    response = requests.get(API_URL + path, headers={"Authorization": f"Bearer {token}"},
                            params=params, timeout=10)
    response.raise_for_status()
    return response.json()

if "token" not in st.session_state:
    st.title("AI Student Success and Dropout-Risk Support System")
    st.subheader("Sign in")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        try:
            response = requests.post(API_URL + "/auth/login",
                json={"username": username, "password": password}, timeout=10)
            if response.status_code == 200:
                data = response.json()
                st.session_state.token, st.session_state.role = data["access_token"], data["role"]
                st.session_state.username = data["username"]
                st.rerun()
            else:
                st.error("Invalid username or password.")
        except requests.RequestException:
            st.error("Could not connect. Start the FastAPI server first.")
    st.stop()

with st.sidebar:
    st.write("Signed in: **" + st.session_state.username + "**")
    st.write("Role: **" + st.session_state.role + "**")
    if st.button("Log out"):
        for key in ("token", "role", "username", "selected_student"):
            st.session_state.pop(key, None)
        st.rerun()

st.title("Student Success Dashboard")
st.caption("Descriptive dataset view only. No model predictions are generated in v0.1.0.")
try:
    summary = api_get("/dashboard/summary", st.session_state.token)
    left, right = st.columns(2)
    left.metric("Total student records", summary["total_students"])
    right.metric("Outcome categories", len(summary["outcomes"]))
    if summary["outcomes"]:
        chart = pd.DataFrame([{"Outcome": k, "Students": v}
                              for k, v in summary["outcomes"].items()]).set_index("Outcome")
        st.subheader("Student outcome distribution")
        st.bar_chart(chart)
        st.caption("Counts use the dataset's existing Target labels, not model predictions.")

    st.divider()
    st.subheader("Student records")
    search = st.text_input("Search by synthetic student ID or name")
    options = ["All"] + list(summary["outcomes"].keys())
    outcome = st.selectbox("Filter by outcome", options)
    records = api_get("/students", st.session_state.token,
        {"search": search, "outcome": "" if outcome == "All" else outcome})["items"]
    st.write(f"{len(records)} record(s) found")
    if records:
        st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
        student_id = st.selectbox("Select student profile", [r["student_id"] for r in records])
        if st.button("View profile"):
            st.session_state.selected_student = student_id
        if st.session_state.get("selected_student"):
            p = api_get("/students/" + st.session_state.selected_student, st.session_state.token)
            st.subheader("Student profile: " + p["student_id"])
            st.write("**Display name:** " + p["display_name"])
            st.write("**Dataset outcome:** " + p["outcome"])
            st.caption("Synthetic identity generated for demonstration.")
            with st.expander("Imported dataset attributes"):
                st.json(p["data"])
    else:
        st.info("No records match the current search/filter.")
    if st.session_state.role == "Administrator":
        with st.expander("Administrator tools"):
            st.success(api_get("/admin/status", st.session_state.token)["message"])
except requests.HTTPError as exc:
    if exc.response is not None and exc.response.status_code == 401:
        st.error("Session invalid or expired. Log out and sign in again.")
    else:
        st.error(f"API request failed: {exc}")
except requests.RequestException:
    st.error("Could not connect to the API. Make sure FastAPI is running.")
