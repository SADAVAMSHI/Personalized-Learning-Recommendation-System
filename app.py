from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import pickle
import sqlite3

app = Flask(__name__)
app.secret_key = "plrs_secret_key"

model = pickle.load(open("model.pkl", "rb"))
encoders = pickle.load(open("encoders.pkl", "rb"))


def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def get_learning_roadmap(level, interest):
    roadmaps = {
        "Beginner": {
            "AI/ML": ["Python Basics", "Statistics Basics", "NumPy", "Pandas", "Basic Machine Learning"],
            "Web Development": ["HTML", "CSS", "JavaScript Basics", "Git", "Responsive Design"],
            "Cybersecurity": ["Networking Basics", "Linux Basics", "Security Fundamentals", "Python Basics"],
            "Data Science": ["Python", "Excel", "Statistics", "SQL Basics", "Data Visualization"],
            "Cloud Computing": ["Linux Basics", "Networking Basics", "Cloud Fundamentals", "AWS Basics"],
            "App Development": ["Java/Kotlin Basics", "UI Design Basics", "Android Studio", "Firebase Basics"]
        },
        "Intermediate": {
            "AI/ML": ["Pandas", "Scikit-learn", "Model Training", "Data Preprocessing", "ML Projects"],
            "Web Development": ["React", "Node.js", "Express.js", "MongoDB/MySQL", "API Development"],
            "Cybersecurity": ["Wireshark", "Ethical Hacking Basics", "Vulnerability Testing", "Web Security"],
            "Data Science": ["SQL Advanced", "Power BI/Tableau", "Machine Learning", "EDA Projects"],
            "Cloud Computing": ["AWS Services", "Docker", "CI/CD Basics", "Cloud Deployment"],
            "App Development": ["Flutter", "Firebase", "API Integration", "App Deployment"]
        },
        "Advanced": {
            "AI/ML": ["Deep Learning", "TensorFlow", "Computer Vision", "NLP", "LLMs"],
            "Web Development": ["System Design", "Docker", "Cloud Deployment", "Authentication", "Advanced Backend"],
            "Cybersecurity": ["Penetration Testing", "Advanced Linux", "SOC Tools", "Security Auditing"],
            "Data Science": ["Big Data", "Model Deployment", "MLOps", "Advanced Analytics"],
            "Cloud Computing": ["Kubernetes", "DevOps", "Serverless", "Cloud Security"],
            "App Development": ["Advanced Flutter", "App Architecture", "Performance Optimization", "Play Store Deployment"]
        }
    }

    return roadmaps.get(level, {}).get(interest, ["Keep improving your technical skills."])


@app.route("/")
def home():
    session.clear()
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()

        existing_user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            conn.close()
            return "Email already registered. Please login."

        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email, password)
        ).fetchone()

        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["name"]
            return redirect(url_for("dashboard"))

        return "Invalid email or password."

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    history = conn.execute(
        """
        SELECT * FROM recommendations
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 10
        """,
        (session["user_id"],)
    ).fetchall()

    total = conn.execute(
        """
        SELECT COUNT(*) AS count FROM recommendations
        WHERE user_id = ?
        """,
        (session["user_id"],)
    ).fetchone()["count"]

    latest = conn.execute(
        """
        SELECT * FROM recommendations
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        history=history,
        total_recommendations=total,
        latest_level=latest["learning_level"] if latest else "Not generated yet",
        latest_interest=latest["interest"] if latest else "Not selected yet"
    )


@app.route("/recommend")
def recommend():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("form.html", username=session["username"])


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        return redirect(url_for("login"))

    dsa = int(request.form.get("dsa"))
    dbms = int(request.form.get("dbms"))
    os_mark = int(request.form.get("os"))
    cn = int(request.form.get("cn"))
    ml = int(request.form.get("ml"))

    skill_level = request.form.get("skill_level")
    interest = request.form.get("interest")
    goal = request.form.get("goal")

    skill_encoded = encoders["skill_encoder"].transform([skill_level])[0]
    interest_encoded = encoders["interest_encoder"].transform([interest])[0]
    goal_encoded = encoders["goal_encoder"].transform([goal])[0]

    input_data = pd.DataFrame([[
        dsa, dbms, os_mark, cn, ml,
        skill_encoded, interest_encoded, goal_encoded
    ]], columns=[
        "DSA", "DBMS", "OS", "CN", "ML",
        "Skill_Level", "Interest", "Goal"
    ])

    prediction_num = model.predict(input_data)[0]
    prediction = encoders["level_encoder"].inverse_transform([prediction_num])[0]

    marks_dict = {
        "dsa": dsa,
        "dbms": dbms,
        "os": os_mark,
        "cn": cn,
        "ml": ml
    }

    subject_names = {
        "dsa": "Data Structures and Algorithms",
        "dbms": "Database Management Systems",
        "os": "Operating Systems",
        "cn": "Computer Networks",
        "ml": "Machine Learning"
    }

    strong = []
    weak = []

    for key, value in marks_dict.items():
        if value >= 75:
            strong.append(subject_names[key])
        elif value < 60:
            weak.append(subject_names[key])

    roadmap = get_learning_roadmap(prediction, interest)
    roadmap_text = ", ".join(roadmap)

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO recommendations
        (user_id, learning_level, interest, goal, dsa, dbms, os_mark, cn, ml, roadmap)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session["user_id"],
            prediction,
            interest,
            goal,
            dsa,
            dbms,
            os_mark,
            cn,
            ml,
            roadmap_text
        )
    )

    conn.commit()
    conn.close()

    return render_template(
        "form.html",
        username=session["username"],
        prediction=prediction,
        marks=marks_dict,
        strong=strong,
        weak=weak,
        roadmap=roadmap,
        interest=interest
    )


if __name__ == "__main__":
    app.run(debug=True)