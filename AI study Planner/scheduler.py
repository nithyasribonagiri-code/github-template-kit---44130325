
from datetime import date, datetime

DIFFICULTY_WEIGHTS = {
    "Easy": 1,
    "Medium": 2,
    "Hard": 3
}


def convert_to_date(exam_date):
    """Convert a date string or datetime into a date object."""

    if isinstance(exam_date, datetime):
        return exam_date.date()

    if isinstance(exam_date, date):
        return exam_date

    if isinstance(exam_date, str):
        return datetime.strptime(
            exam_date, "%Y-%m-%d"
        ).date()

    raise ValueError("Invalid exam date format.")


def calculate_priority(subject):

    difficulty = subject["difficulty"]
    exam_date = convert_to_date(subject["exam_date"])

    days_remaining = max(
        0,
        (exam_date - date.today()).days
    )

    difficulty_weight = DIFFICULTY_WEIGHTS.get(
        difficulty, 1
    )

    urgency_factor = 1 + (14 / (days_remaining + 7))

    priority = difficulty_weight * urgency_factor

    return round(priority, 2)


def generate_schedule(subjects, daily_hours):

    if not subjects:
        return []

    subject_data = []

    for subject in subjects:

        exam_date = convert_to_date(subject["exam_date"])
        priority = calculate_priority(subject)

        subject_data.append({
            "name": subject["name"],
            "difficulty": subject["difficulty"],
            "exam_date": exam_date,
            "priority": priority,
            "allocated": 0
        })

    schedule = []

    for hour in range(daily_hours):

        selected = max(
            subject_data,
            key=lambda s: (
                s["priority"] / (s["allocated"] + 1),
                s["priority"]
            )
        )

        selected["allocated"] += 1

        days_remaining = max(
            0,
            (selected["exam_date"] - date.today()).days
        )

        if days_remaining <= 3:
            activity = "Final revision and practice"

        elif selected["difficulty"] == "Hard":
            activity = "Concept learning and problem solving"

        elif selected["difficulty"] == "Medium":
            activity = "Concept study and practice"

        else:
            activity = "Revision and self-assessment"

        schedule.append({
            "Hour": f"Study Hour {hour + 1}",
            "Subject": selected["name"],
            "Difficulty": selected["difficulty"],
            "Days Until Exam": days_remaining,
            "Priority Score": selected["priority"],
            "Activity": activity,
            "Completed": False
        })

    return schedule
