from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "edubot_dev_secret_2024")
app.config['SESSION_PERMANENT'] = False

# -------------------------------
# 🎓 COLLEGE DATA
# -------------------------------
college_names = {
    "asm": "ASM College, Pune",
    "mit": "MIT College of Engineering, Pune",
    "symbiosis": "Symbiosis International University, Pune",
    "fergusson": "Fergusson College, Pune"
}

college_info = {
    "asm": {
        "hostel": "Hostel available for girls only. Fees: ₹60,000/year including meals.",
        "website": "https://www.asmgroup.edu.in"
    },
    "mit": {
        "hostel": "Separate hostels for boys and girls. Fees: ₹90,000/year including meals.",
        "website": "https://www.mitpune.com"
    },
    "symbiosis": {
        "hostel": "On-campus hostel available for all students. Fees: ₹1,20,000/year including meals.",
        "website": "https://www.siu.edu.in"
    },
    "fergusson": {
        "hostel": "Hostel available for girls only. Fees: ₹40,000/year including meals.",
        "website": "https://www.fergusson.edu"
    }
}

colleges = {
    "asm": {
        "BBA": {
            "fees": "₹70,000/year",
            "eligibility": "12th pass (any stream)",
            "duration": "3 years"
        },
        "BCA": {
            "fees": "₹80,000/year",
            "eligibility": "12th with Mathematics",
            "duration": "3 years"
        },
        "BSc": {
            "fees": "₹75,000/year",
            "eligibility": "12th Science",
            "duration": "3 years"
        },
        "BCom": {
            "fees": "₹30,000/year",
            "eligibility": "12th pass (any stream)",
            "duration": "3 years"
        },
        "MSc": {
            "fees": "₹60,000/year",
            "eligibility": "Relevant graduation degree",
            "duration": "2 years"
        }
    },

    "mit": {
        "BTech (Computer Engineering)": {
            "fees": "₹2,00,000/year",
            "eligibility": "12th Science with PCM + MHT-CET/JEE",
            "duration": "4 years"
        },
        "BTech (Mechanical)": {
            "fees": "₹1,80,000/year",
            "eligibility": "12th Science with PCM + MHT-CET/JEE",
            "duration": "4 years"
        },
        "BTech (Electronics)": {
            "fees": "₹1,90,000/year",
            "eligibility": "12th Science with PCM + MHT-CET/JEE",
            "duration": "4 years"
        },
        "MBA": {
            "fees": "₹3,00,000/year",
            "eligibility": "Any graduation + CAT/MAT/CMAT",
            "duration": "2 years"
        }
    },

    "symbiosis": {
        "BTech (Computer Science)": {
            "fees": "₹3,00,000/year",
            "eligibility": "12th Science with PCM",
            "duration": "4 years"
        },
        "BBA": {
            "fees": "₹2,00,000/year",
            "eligibility": "12th pass (any stream)",
            "duration": "3 years"
        },
        "MBA": {
            "fees": "₹5,00,000/year",
            "eligibility": "Any graduation + SNAP score",
            "duration": "2 years"
        },
        "BSc (Data Science)": {
            "fees": "₹1,50,000/year",
            "eligibility": "12th Science with Mathematics",
            "duration": "3 years"
        }
    },

    "fergusson": {
        "BA": {
            "fees": "₹10,000/year",
            "eligibility": "12th pass (any stream)",
            "duration": "3 years"
        },
        "BSc": {
            "fees": "₹30,000/year",
            "eligibility": "12th Science",
            "duration": "3 years"
        },
        "MA": {
            "fees": "₹20,000/year",
            "eligibility": "Relevant graduation degree",
            "duration": "2 years"
        },
        "MSc": {
            "fees": "₹40,000/year",
            "eligibility": "Relevant graduation degree",
            "duration": "2 years"
        },
        "BVoc": {
            "fees": "₹50,000/year",
            "eligibility": "12th pass (any stream)",
            "duration": "3 years"
        }
    }
}

# -------------------------------
# ✅ CREATE DATABASE
# -------------------------------
def init_db():
    with sqlite3.connect("users.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            password TEXT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            college TEXT,
            user_msg TEXT,
            bot_msg TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
init_db()

# Force create chat_history table if it doesn't exist
with sqlite3.connect("users.db") as conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT,
        college TEXT,
        user_msg TEXT,
        bot_msg TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
# -------------------------------
# 🏠 HOME PAGE
# -------------------------------
@app.route("/")
def home():
    if "user" in session:
        return redirect("/edubot")
    return render_template("index.html")

# -------------------------------
# 🔐 SIGNUP
# -------------------------------
@app.route("/signup", methods=["POST"])
def signup():
    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]

    if len(password) < 6:
        return redirect("/?error=Password+must+be+at+least+6+characters")

    if password != confirm_password:
        return redirect("/?error=Passwords+do+not+match")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    if cursor.fetchone():
        conn.close()
        return redirect("/?error=Email+already+registered")

    hashed_password = generate_password_hash(password)

    cursor.execute(
        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
        (name, email, hashed_password)
    )

    conn.commit()
    conn.close()

    return redirect("/edubot")

# -------------------------------
# 🔐 LOGIN
# -------------------------------
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):
        session["user"] = user[1]
        return redirect("/edubot")
    else:
        return redirect("/?error=Invalid+Email+or+Password")

# -------------------------------
# 🤖 EDUBOT PAGE
# -------------------------------
@app.route("/edubot")
def edubot():
    if "user" not in session:
        return redirect("/")
    college = session.get("college", "asm")
    return render_template(
        "edubot.html",
        chat=session.get("chat", []),
        college=college,
        courses=list(colleges.get(college, {}).keys()),
        info=college_info.get(college, {})
    )
# -------------------------------
# 🏫 SET COLLEGE
# -------------------------------
@app.route("/set_college", methods=["POST"])
def set_college():
    session["college"] = request.form["college"]
    session["chat"] = []
    return redirect("/edubot")

# -------------------------------
# 🧠 EDUBOT LOGIC
# -------------------------------
@app.route("/ask", methods=["POST"])
def ask():
    if "user" not in session:
        return redirect("/")

    question = request.form.get("question", "").strip()
    if not question:
        return redirect("/edubot")

    q = question.lower()
    college = session.get("college", "asm")
    college_data = colleges.get(college, {})
    college_full_name = college_names.get(college, college.upper())
    answer = None

    # 👋 GREETING
    if any(word in q for word in ["hi", "hello", "hey", "namaste", "hii", "helo"]):
        answer = f"👋 Hi {session['user']}! I'm EduBot 🤖\n\nYou can ask me:\n- Fees for a course\n- Eligibility for a course\n- Duration of a course\n- Hostel info\n- Official website\n- List of courses"

    # 🌐 WEBSITE
    elif any(word in q for word in ["website", "official", "link", "url", "site"]):
        info = college_info.get(college, {})
        answer = f"🌐 Official Website of {college_full_name}:\n{info.get('website', 'Not available.')}"

    # 🏠 HOSTEL
    elif any(word in q for word in ["hostel", "accommodation", "stay", "room", "boarding"]):
        info = college_info.get(college, {})
        answer = f"🏠 Hostel Info for {college_full_name}:\n\n{info.get('hostel', 'No hostel info available.')}"

    # 💰 FEES QUERY
    elif any(word in q for word in ["fee", "fees", "cost", "price", "charges", "tuition"]):
        matched = []
        for course, data in college_data.items():
            if course.lower() in q or any(word in q for word in course.lower().split()):
                matched.append(f"🎓 {course}: {data['fees']}")
        if matched:
            answer = f"💰 Fees at {college_full_name}:\n\n" + "\n".join(matched)
        else:
            lines = [f"🎓 {c}: {d['fees']}" for c, d in college_data.items()]
            answer = f"💰 All Course Fees at {college_full_name}:\n\n" + "\n".join(lines)

    # ⏱ DURATION QUERY
    elif any(word in q for word in ["duration", "years", "long", "how long", "year"]):
        matched = []
        for course, data in college_data.items():
            if course.lower() in q or any(word in q for word in course.lower().split()):
                matched.append(f"🎓 {course}: {data['duration']}")
        if matched:
            answer = f"⏱ Duration at {college_full_name}:\n\n" + "\n".join(matched)
        else:
            lines = [f"🎓 {c}: {d['duration']}" for c, d in college_data.items()]
            answer = f"⏱ All Course Durations at {college_full_name}:\n\n" + "\n".join(lines)

    # 📋 ELIGIBILITY QUERY
    elif any(word in q for word in ["eligibility", "eligible", "qualify", "qualification", "require", "requirement", "criteria"]):
        matched = []
        for course, data in college_data.items():
            if course.lower() in q or any(word in q for word in course.lower().split()):
                matched.append(f"🎓 {course}: {data['eligibility']}")
        if matched:
            answer = f"📋 Eligibility at {college_full_name}:\n\n" + "\n".join(matched)
        else:
            lines = [f"🎓 {c}: {d['eligibility']}" for c, d in college_data.items()]
            answer = f"📋 All Course Eligibility at {college_full_name}:\n\n" + "\n".join(lines)

    # 🎓 SHOW ALL COURSES
    elif any(word in q for word in ["course", "courses", "program", "programmes", "programs", "what courses", "list"]):
        course_list = list(college_data.keys())
        answer = f"🎓 Courses available at {college_full_name}:\n\n" + "\n".join(f"• {c}" for c in course_list)

    # 🎯 SPECIFIC COURSE CLICKED OR TYPED
    elif any(q == c.lower() for c in college_data):
        for c in college_data:
            if q == c.lower():
                data = college_data[c]
                answer = f"🎓 {c} at {college_full_name}\n\n💰 Fees: {data['fees']}\n📋 Eligibility: {data['eligibility']}\n⏱ Duration: {data['duration']}"
                break

    # 🔍 PARTIAL COURSE NAME MATCH
    else:
        for c in college_data:
            if c.lower() in q or any(word in c.lower() for word in q.split() if len(word) > 2):
                data = college_data[c]
                answer = f"🎓 {c} at {college_full_name}\n\n💰 Fees: {data['fees']}\n📋 Eligibility: {data['eligibility']}\n⏱ Duration: {data['duration']}"
                break

    # ❗ DEFAULT
    if not answer:
        answer = f"❗ I didn't understand that. You can ask me:\n\n• Fees for a course\n• Eligibility criteria\n• Course duration\n• Hostel info\n• Official website\n• List of courses"

    # 💬 SAVE CHAT
    chat = session.get("chat", [])
    chat.append({"user": question, "bot": answer})
    session["chat"] = chat
    session.modified = True

    # Save to database
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (user_name, college, user_msg, bot_msg) VALUES (?, ?, ?, ?)",
        (session["user"], college, question, answer)
    )
    conn.commit()
    conn.close()

    return render_template(
        "edubot.html",
        chat=session["chat"],
        college=college,
        courses=list(college_data.keys()),
        info=college_info.get(college, {})
    )
# -------------------------------
# 📊 COMPARE COLLEGES
# -------------------------------
@app.route("/compare")
def compare():
    if "user" not in session:
        return redirect("/")
    return render_template("compare.html", colleges=colleges, college_names=college_names)
# -------------------------------
# 👤 USER PROFILE
# -------------------------------
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/")
    
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name=?", (session["user"],))
    user = cursor.fetchone()
    conn.close()

    return render_template("profile.html", user=user)

# -------------------------------
# 💬 CHAT HISTORY
# -------------------------------
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT college, user_msg, bot_msg, timestamp FROM chat_history WHERE user_name=? ORDER BY timestamp DESC LIMIT 50",
        (session["user"],)
    )
    chats = cursor.fetchall()
    conn.close()

    return render_template("history.html", chats=chats)
# -------------------------------
# 🚪 LOGOUT
# -------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)