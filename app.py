from flask import send_file
from reportlab.pdfgen import canvas
import io
from flask import Flask, render_template, request, redirect
import sqlite3
from risk_engine import calculate_risk
from recommendation_engine import get_recommendations
from ai_engine import ask_ai, detect_phishing, check_url
from url_engine import scan_url,heuristic_check
from news_engine import get_cyber_news 
import os
from werkzeug.utils import secure_filename
app = Flask(__name__)
UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        with sqlite3.connect("cyber.db") as conn:

            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM users WHERE email=? AND password=?",
                (email, password)
            )

            user = cursor.fetchone()

        if user:
            return redirect("/dashboard")
        else:
            return "Invalid Email or Password"

    return render_template("login.html")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        try:

         with sqlite3.connect("cyber.db") as conn:

                cursor = conn.cursor()

                cursor.execute(
                    "INSERT INTO users(fullname,email,password) VALUES(?,?,?)",
                    (fullname, email, password)
                )

                conn.commit()

         return redirect("/")

        except sqlite3.IntegrityError:

            return "Email already exists!"

    return render_template("register.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    with sqlite3.connect("cyber.db") as conn:

        cursor = conn.cursor()

        cursor.execute("""
        SELECT
            age,
            job,
            hours,
            activity,
            public_wifi,
            password_reuse,
            mfa,
            phishing_emails
        FROM profiles
        ORDER BY id DESC
        LIMIT 1
        """)

        profile = cursor.fetchone()

    if profile:

        age, job, hours, activity, public_wifi, password_reuse, mfa, phishing_emails = profile

        risk_score = calculate_risk(age, job, hours, activity)

        recommendations = get_recommendations(
            public_wifi,
            password_reuse,
            mfa,
            phishing_emails
        )

        with sqlite3.connect("cyber.db") as conn:

            cursor = conn.cursor()

            cursor.execute("""
            SELECT risk_score, created_at
            FROM history
            ORDER BY id DESC
            LIMIT 5
            """)

            history = cursor.fetchall()

    else:

        risk_score = 0
        recommendations = []
        history = []

    news = get_cyber_news()

    return render_template(
    "dashboard.html",
    risk_score=risk_score,
    recommendations=recommendations,
    history=history,
    news=news
)
@app.route("/chat_history")
def chat_history():

    with sqlite3.connect("cyber.db") as conn:

        cursor = conn.cursor()

        cursor.execute("""
        SELECT question, answer, created_at
        FROM ai_chat_history
        ORDER BY id DESC
        """)

        chats = cursor.fetchall()

    return render_template(
        "chat_history.html",
        chats=chats
    )

# ---------------- PROFILE ----------------
@app.route("/profile", methods=["GET", "POST"])
def profile():

    if request.method == "POST":

        # Profile Photo Upload
        photo = request.files["photo"]

        filename = secure_filename(photo.filename)

        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        # User Details
        age = request.form["age"]
        job = request.form["job"]
        hours = request.form["hours"]
        activity = request.form["activity"]

        public_wifi = request.form["public_wifi"]
        password_reuse = request.form["password_reuse"]
        mfa = request.form["mfa"]
        phishing_emails = request.form["phishing_emails"]
        device = request.form["device"]

        with sqlite3.connect("cyber.db") as conn:

            cursor = conn.cursor()

            # SAVE PROFILE
            cursor.execute("""
            INSERT INTO profiles(
                user_email,
                age,
                job,
                hours,
                activity,
                public_wifi,
                password_reuse,
                mfa,
                phishing_emails,
                device
            )
            VALUES(?,?,?,?,?,?,?,?,?,?)
            """,
            (
                "demo@gmail.com",
                age,
                job,
                hours,
                activity,
                public_wifi,
                password_reuse,
                mfa,
                phishing_emails,
                device
            ))

            # AI Risk Score
            risk_score = calculate_risk(age, job, hours, activity)

            # SAVE HISTORY
            cursor.execute("""
            INSERT INTO history(
                user_email,
                age,
                job,
                hours,
                activity,
                risk_score
            )
            VALUES(?,?,?,?,?,?)
            """,
            (
                "demo@gmail.com",
                age,
                job,
                hours,
                activity,
                risk_score
            ))

            conn.commit()

        print("AI Risk Score:", risk_score)

        return redirect("/dashboard")

    return render_template("profile.html")

    
    # ---------------- DECISION SIMULATOR ----------------

@app.route("/decision", methods=["GET", "POST"])
def decision():

    result = ""

    if request.method == "POST":

        choice = request.form["decision"]

        if choice == "public_wifi":
            result = """🔴 High Risk

Using public Wi-Fi may expose your passwords and personal data.
Use a trusted VPN and avoid logging into banking websites."""

        elif choice == "unknown_link":
            result = """🔴 High Risk

Unknown links may lead to phishing websites or malware.
Always verify the sender before clicking."""

        elif choice == "reuse_password":
            result = """🟠 Medium Risk

Reusing passwords increases the impact of a data breach.
Use unique passwords with a password manager."""

        elif choice == "disable_mfa":
            result = """🔴 High Risk

Without Multi-Factor Authentication, your account is easier to compromise."""

        elif choice == "download_file":
            result = """🔴 High Risk

Unknown files may contain malware or ransomware.
Download only from trusted sources."""

    return render_template("decision.html", result=result)
@app.route("/download_report")
def download_report():

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("AI Cyber Twin Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 800, "AI Cyber Twin Report")

    with sqlite3.connect("cyber.db") as conn:

        cursor = conn.cursor()

        cursor.execute("""
        SELECT age, job, hours, activity
        FROM profiles
        ORDER BY id DESC
        LIMIT 1
        """)

        profile = cursor.fetchone()

    if profile:

        age, job, hours, activity = profile

        risk_score = calculate_risk(age, job, hours, activity)

        pdf.setFont("Helvetica", 12)

        pdf.drawString(50, 740, f"Age : {age}")
        pdf.drawString(50, 720, f"Job : {job}")
        pdf.drawString(50, 700, f"Internet Hours : {hours}")
        pdf.drawString(50, 680, f"Activity : {activity}")
        pdf.drawString(50, 650, f"Cyber Risk Score : {risk_score}")

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="AI_Cyber_Report.pdf",
        mimetype="application/pdf"
    )
    # ---------------- AI CYBER COACH ----------------

@app.route("/ai_coach", methods=["GET", "POST"])
def ai_coach():

    answer = ""

    if request.method == "POST":

        question = request.form["question"]

        # Get AI response
        answer = ask_ai(question)

        # Save chat history
        with sqlite3.connect("cyber.db") as conn:

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO ai_chat_history(question, answer)
                VALUES(?, ?)
            """, (question, answer))

            conn.commit()

    return render_template(
        "ai_coach.html",
        answer=answer
    )
@app.route("/password_checker", methods=["GET", "POST"])
def password_checker():

    strength = ""

    if request.method == "POST":

        password = request.form["password"]

        score = 0

        if len(password) >= 8:
            score += 1

        if any(c.isupper() for c in password):
            score += 1

        if any(c.islower() for c in password):
            score += 1

        if any(c.isdigit() for c in password):
            score += 1

        if any(c in "!@#$%^&*()" for c in password):
            score += 1

        if score <= 2:
            strength = "🔴 Weak Password"

        elif score == 3 or score == 4:
            strength = "🟠 Medium Password"

        else:
            strength = "🟢 Strong Password"

    return render_template(
        "password_checker.html",
        strength=strength
    )
@app.route("/phishing_detector", methods=["GET", "POST"])
def detect_phishing(email_text):

    prompt = f"""
You are a Cyber Security Expert.

Analyze this email.

Email:
{email_text}

Tell:
1. Risk Level
2. Is it phishing?
3. Why?
4. What should the user do?
"""

    response = model.generate_content(prompt)

    return response.text
@app.route("/url_checker", methods=["GET", "POST"])
def url_checker():

    result = ""
    ai_result = ""

    if request.method == "POST":

        url = request.form["url"]

        score, reasons = heuristic_check(url)

        # VirusTotal Result
        vt = scan_url(url)

        if vt:

            result = f"""
🟢 Harmless : {vt['harmless']}

🟠 Suspicious : {vt['suspicious']}

🔴 Malicious : {vt['malicious']}
"""

        else:

            result = "Unable to fetch VirusTotal result."

        # Rule Analysis
        if score >= 3:
            result += "\n\n⚠ Rule Analysis : Suspicious URL"

        elif score >= 1:
            result += "\n\n🟠 Rule Analysis : Be Careful"

        else:
            result += "\n\n🟢 Rule Analysis : Looks Safe"

        if reasons:

            result += "\n\nReasons:\n"

            for r in reasons:
                result += f"- {r}\n"

        # Gemini AI Explanation
        ai_result = check_url(url)

    return render_template(
        "url_checker.html",
        result=result,
        ai_result=ai_result
    )
@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    score = None

    if request.method == "POST":

        score = 0

        if request.form["q1"] == "b":
            score += 1

        if request.form["q2"] == "a":
            score += 1

        if request.form["q3"] == "c":
            score += 1

        if request.form["q4"] == "b":
            score += 1

        if request.form["q5"] == "a":
            score += 1

    return render_template(
        "quiz.html",
        score=score
    )
@app.route("/certificate")
def certificate():

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("Cyber Security Certificate")

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(300, 760, "Certificate of Completion")

    pdf.setFont("Helvetica", 16)
    pdf.drawCentredString(
        300,
        710,
        "This certifies that"
    )

    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawCentredString(
        300,
        670,
        "AI Cyber Twin User"
    )

    pdf.setFont("Helvetica", 16)
    pdf.drawCentredString(
        300,
        620,
        "has successfully completed the"
    )

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawCentredString(
        300,
        590,
        "Cyber Security Awareness Quiz"
    )

    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(
        300,
        520,
        "Generated by AI Cyber Twin"
    )

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Cyber_Certificate.pdf",
        mimetype="application/pdf"
    )    
# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True)