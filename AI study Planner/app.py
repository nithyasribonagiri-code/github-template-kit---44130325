
import streamlit as st
import pandas as pd
import plotly.express as px

from scheduler import generate_schedule
from ai_engine import get_ai_response
from database import (
    add_subject,
    get_subjects,
    save_tasks,
    get_tasks
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Study Planner",
    page_icon="🎓",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

if "subjects" not in st.session_state:
    st.session_state.subjects = get_subjects()

if "tasks" not in st.session_state:
    st.session_state.tasks = get_tasks()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🎓 AI Study Planner")

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Home",
        "My Subjects",
        "Study Timetable",
        "AI Study Assistant",
        "Progress Tracker"
    ]
)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if menu == "Home":

    st.title("🎓 AI-Based Smart Study Planner")

    st.write(
        "Welcome! Organize your studies, generate smart "
        "timetables, and improve your academic performance "
        "with AI assistance."
    )

    total_subjects = len(st.session_state.subjects)
    total_tasks = len(st.session_state.tasks)

    completed_tasks = sum(
        1 for task in st.session_state.tasks
        if task.get("Completed", False)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Subjects", total_subjects)
    col2.metric("Study Tasks", total_tasks)
    col3.metric("Completed Tasks", completed_tasks)

    st.subheader("Features")

    st.markdown("""
    - 📚 Manage your academic subjects.
    - 📅 Generate an intelligent study timetable.
    - 🤖 Ask academic questions using the AI assistant.
    - 📊 Monitor your study progress.
    - 💾 Save your subjects and tasks using SQLite.
    """)


# --------------------------------------------------
# MY SUBJECTS PAGE
# --------------------------------------------------

elif menu == "My Subjects":

    st.title("📚 My Subjects")

    st.write("Add your subjects and their examination details.")

    with st.form("subject_form"):

        name = st.text_input("Subject Name")

        difficulty = st.selectbox(
            "Subject Difficulty",
            ["Easy", "Medium", "Hard"]
        )

        exam_date = st.date_input("Examination Date")

        submitted = st.form_submit_button("Add Subject")

        if submitted:

            if name.strip():

                success = add_subject(
                    name.strip(),
                    difficulty,
                    exam_date
                )

                if success:

                    st.session_state.subjects = get_subjects()

                    st.success("Subject added successfully!")

                else:

                    st.warning("This subject already exists.")

            else:

                st.warning("Please enter a subject name.")

    st.subheader("Your Subjects")

    if st.session_state.subjects:

        subject_df = pd.DataFrame(
            st.session_state.subjects
        )

        st.dataframe(
            subject_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No subjects added yet. Add your first subject above.")


# --------------------------------------------------
# STUDY TIMETABLE PAGE
# --------------------------------------------------

elif menu == "Study Timetable":

    st.title("📅 Smart Study Timetable")

    st.write(
        "Generate a timetable based on subject difficulty "
        "and examination dates."
    )

    hours = st.number_input(
        "How many hours can you study daily?",
        min_value=1,
        max_value=12,
        value=4,
        step=1
    )

    if st.button("Generate Timetable"):

        if st.session_state.subjects:

            schedule = generate_schedule(
                st.session_state.subjects,
                int(hours)
            )

            st.session_state.tasks = schedule

            save_tasks(schedule)

            st.success("Your timetable has been generated and saved!")

        else:

            st.warning("Please add subjects before generating a timetable.")

    if st.session_state.tasks:

        st.subheader("Your Daily Study Plan")

        timetable_df = pd.DataFrame(
            st.session_state.tasks
        )

        st.dataframe(
            timetable_df,
            use_container_width=True,
            hide_index=True
        )

        # Display subject allocation chart when available
        if "Subject" in timetable_df.columns:

            chart_data = timetable_df["Subject"].value_counts().reset_index()
            chart_data.columns = ["Subject", "Study Hours"]

            fig = px.bar(
                chart_data,
                x="Subject",
                y="Study Hours",
                title="Study Hours Allocated Per Subject",
                color="Subject"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info("Generate a timetable to see your study plan.")


# --------------------------------------------------
# AI STUDY ASSISTANT PAGE
# --------------------------------------------------

elif menu == "AI Study Assistant":

    st.title("🤖 AI Study Assistant")

    st.write(
        "Ask academic questions and receive AI-powered explanations."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask your academic question...")

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                answer = get_ai_response(
                    st.session_state.chat_history
                )

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()


# --------------------------------------------------
# PROGRESS TRACKER PAGE
# --------------------------------------------------

elif menu == "Progress Tracker":

    st.title("📊 Study Progress Tracker")

    if st.session_state.tasks:

        st.write("Mark the study tasks you have completed.")

        for index, task in enumerate(st.session_state.tasks):

            task_label = (
                f"{task['Subject']} - {task['Activity']}"
            )

            st.checkbox(
                task_label,
                value=task.get("Completed", False),
                key=f"task_completed_{index}"
            )

        if st.button("Save Progress"):

            for index, task in enumerate(st.session_state.tasks):

                task["Completed"] = st.session_state.get(
                    f"task_completed_{index}",
                    task.get("Completed", False)
                )

            save_tasks(st.session_state.tasks)

            st.success("Your progress has been saved!")

            st.rerun()

        completed = sum(
            1 for task in st.session_state.tasks
            if task.get("Completed", False)
        )

        total = len(st.session_state.tasks)

        pending = total - completed

        progress = completed / total if total else 0

        st.subheader("Your Progress")

        st.progress(progress)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tasks", total)
        col2.metric("Completed", completed)
        col3.metric("Pending", pending)

        chart_data = pd.DataFrame({
            "Status": ["Completed", "Pending"],
            "Tasks": [completed, pending]
        })

        fig = px.pie(
            chart_data,
            names="Status",
            values="Tasks",
            title="Study Completion Overview"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No study tasks available. Generate your timetable first."
        )
