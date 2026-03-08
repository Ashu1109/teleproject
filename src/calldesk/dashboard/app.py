from __future__ import annotations

import streamlit as st

from calldesk.config import load_config
from calldesk.db.connection import create_connection
from calldesk.db.schema import initialize_db


def get_db_connection():
    """Get or create a database connection stored in session state."""
    if "db_conn" not in st.session_state:
        config = load_config()
        conn = create_connection(config.database_url)
        initialize_db(conn)
        st.session_state.db_conn = conn
    return st.session_state.db_conn


def main() -> None:
    st.set_page_config(
        page_title="CallDesk Admin",
        page_icon="phone",
        layout="wide",
    )

    st.title("CallDesk Admin Dashboard")

    # Sidebar navigation
    page = st.sidebar.radio(
        "Navigation",
        ["Overview", "Recordings", "Tasks", "Roster", "Logs", "Settings"],
    )

    conn = get_db_connection()

    if page == "Overview":
        _render_overview(conn)
    elif page == "Recordings":
        _render_recordings(conn)
    elif page == "Tasks":
        _render_tasks(conn)
    elif page == "Roster":
        _render_roster(conn)
    elif page == "Logs":
        _render_logs(conn)
    elif page == "Settings":
        _render_settings()


def _render_overview(conn):
    from calldesk.db.repositories.job_repo import JobRepository
    from calldesk.db.repositories.task_repo import TaskRepository

    job_repo = JobRepository(conn)
    task_repo = TaskRepository(conn)

    col1, col2, col3 = st.columns(3)

    status_counts = job_repo.count_by_status()
    total_jobs = sum(status_counts.values())
    completed = status_counts.get("completed", 0)
    failed = status_counts.get("failed", 0)

    col1.metric("Total Recordings", total_jobs)
    col2.metric("Completed", completed)
    col3.metric("Failed", failed)

    st.subheader("Recent Recordings")
    recent = job_repo.find_recent(limit=10)
    if recent:
        data = [
            {
                "Job ID": job.job_id[:8],
                "Sender": job.sender_name,
                "Status": job.status.value,
                "Created": job.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for job in recent
        ]
        st.table(data)
    else:
        st.info("No recordings processed yet.")


def _render_recordings(conn):
    from calldesk.db.repositories.job_repo import JobRepository
    from calldesk.db.repositories.task_repo import TaskRepository

    job_repo = JobRepository(conn)
    task_repo = TaskRepository(conn)

    st.subheader("All Recordings")
    jobs = job_repo.find_all()

    if not jobs:
        st.info("No recordings found.")
        return

    for job in jobs:
        with st.expander(
            f"{job.created_at.strftime('%Y-%m-%d %H:%M')} | {job.sender_name} | {job.status.value}"
        ):
            st.text(f"Job ID: {job.job_id}")
            st.text(f"Status: {job.status.value}")
            if job.transcript:
                st.subheader("Transcript")
                st.text_area("", job.transcript, height=200, key=f"transcript_{job.job_id}")
            if job.error_message:
                st.error(f"Error: {job.error_message}")

            tasks = task_repo.find_by_job_id(job.job_id)
            if tasks:
                st.subheader(f"Tasks ({len(tasks)})")
                for task in tasks:
                    st.markdown(
                        f"- **[{task.priority.value}]** {task.title} "
                        f"(Assigned: {task.assignee_name})"
                    )


def _render_tasks(conn):
    from calldesk.db.repositories.task_repo import TaskRepository

    task_repo = TaskRepository(conn)
    st.subheader("All Tasks")

    tasks = task_repo.find_all()
    if not tasks:
        st.info("No tasks found.")
        return

    # Filter options
    priorities = sorted({t.priority.value for t in tasks})
    selected_priority = st.selectbox("Filter by priority", ["All"] + priorities)

    filtered = tasks
    if selected_priority != "All":
        filtered = tuple(t for t in tasks if t.priority.value == selected_priority)

    data = [
        {
            "Title": task.title,
            "Assignee": task.assignee_name,
            "Priority": task.priority.value,
            "Category": task.category.value,
            "Deadline": task.deadline or "-",
        }
        for task in filtered
    ]
    st.table(data)


def _render_roster(conn):
    import uuid

    from calldesk.db.repositories.employee_repo import EmployeeRepository
    from calldesk.models.employee import Employee

    repo = EmployeeRepository(conn)
    st.subheader("Employee Roster")

    employees = repo.find_all()

    # Add employee form
    with st.expander("Add Employee"):
        name = st.text_input("Full Name")
        username = st.text_input("Telegram Username (without @)")
        role = st.text_input("Role / Department")
        aliases = st.text_input("Aliases (comma-separated)")

        if st.button("Add Employee"):
            if not name:
                st.error("Name is required.")
            else:
                alias_tuple = tuple(
                    a.strip() for a in aliases.split(",") if a.strip()
                ) if aliases else ()
                employee = Employee(
                    employee_id=str(uuid.uuid4()),
                    full_name=name,
                    telegram_username=username,
                    role=role,
                    aliases=alias_tuple,
                )
                repo.create(employee)
                st.success(f"Added: {name}")
                st.rerun()

    # Display roster
    if employees:
        for emp in employees:
            col1, col2, col3 = st.columns([3, 2, 1])
            col1.write(f"**{emp.full_name}** (@{emp.telegram_username or 'N/A'})")
            col2.write(emp.role or "No role")
            if col3.button("Remove", key=f"remove_{emp.employee_id}"):
                repo.delete(emp.employee_id)
                st.rerun()
    else:
        st.info("No employees registered.")


def _render_logs(conn):
    from calldesk.db.repositories.log_repo import LogRepository

    log_repo = LogRepository(conn)
    st.subheader("Event Logs")

    level_filter = st.selectbox("Filter by level", ["All", "INFO", "WARNING", "ERROR"])

    if level_filter == "All":
        logs = log_repo.find_recent(limit=100)
    else:
        logs = log_repo.find_by_level(level_filter, limit=100)

    if logs:
        data = [
            {
                "Time": log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "Level": log.level,
                "Source": log.source,
                "Message": log.message,
            }
            for log in logs
        ]
        st.table(data)
    else:
        st.info("No logs found.")


def _render_settings():
    st.subheader("Settings")
    st.info(
        "API keys and configuration are managed via environment variables (.env file). "
        "Restart the bot after making changes."
    )

    st.markdown("""
    **Required environment variables:**
    - `TELEGRAM_BOT_TOKEN` — Telegram bot token from BotFather
    - `OPENROUTER_API_KEY` — OpenRouter API key
    - `DATABASE_URL` — PostgreSQL connection string
    - `WHISPER_MODEL` — STT model (default: openai/whisper-large-v3)
    - `TASK_EXTRACTION_MODEL` — Task extraction model (default: anthropic/claude-sonnet-4)
    """)


if __name__ == "__main__":
    main()
