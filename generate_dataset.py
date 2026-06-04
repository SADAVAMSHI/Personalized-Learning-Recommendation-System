import pandas as pd
import random

interests = [
    "AI/ML",
    "Web Development",
    "Cybersecurity",
    "Data Science",
    "Cloud Computing",
    "App Development"
]

goals = [
    "Placement",
    "Projects",
    "Freelancing",
    "Learning"
]

skill_levels = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

data = []

for _ in range(500):

    skill_level = random.choice(skill_levels)
    interest = random.choice(interests)
    goal = random.choice(goals)

    if skill_level == "Beginner":
        marks = [random.randint(35, 60) for _ in range(5)]
        learning_level = "Beginner"

    elif skill_level == "Intermediate":
        marks = [random.randint(55, 80) for _ in range(5)]
        learning_level = "Intermediate"

    else:
        marks = [random.randint(75, 100) for _ in range(5)]
        learning_level = "Advanced"

    row = {
        "DSA": marks[0],
        "DBMS": marks[1],
        "OS": marks[2],
        "CN": marks[3],
        "ML": marks[4],
        "Skill_Level": skill_level,
        "Interest": interest,
        "Goal": goal,
        "Learning_Level": learning_level
    }

    data.append(row)

df = pd.DataFrame(data)

df.to_csv("student_performance.csv", index=False)

print("student_performance.csv generated successfully")
print("Total records:", len(df))